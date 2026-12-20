"""Run ``gh`` and ``git`` for the respond scripts.

Shared so every script reports a failed call the same way: a ``GhError`` whose
message is the tool's own stderr.
"""

# ruff: noqa: S603, INP001
import asyncio
import json
import subprocess
from contextlib import asynccontextmanager
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import AsyncGenerator, Callable, Sequence


class GhError(Exception):
    """``gh`` could not run or exited nonzero without usable output."""


def gh(*args: str, checks: bool = False) -> str:
    """Return ``gh`` stdout; raise ``GhError`` on failure.

    ``gh pr checks`` exits nonzero for failing or pending checks (exit 8 is
    pending, per ``gh pr checks --help``) while still printing them, so
    ``checks=True`` accepts any exit code that came with output.
    """
    try:
        done = subprocess.run(
            ["gh", *args],  # noqa: S607
            check=False,
            capture_output=True,
            text=True,
        )
    except OSError as exc:
        msg = f"gh: {exc}"
        raise GhError(msg) from exc
    if done.returncode == 0 or (checks and done.stdout.strip()):
        return done.stdout
    msg = done.stderr.strip() or f"gh exited {done.returncode}"
    raise GhError(msg)


class Pull(NamedTuple):
    """A pull request's head SHA, state, merge state, and base branch."""

    head: str
    state: str
    merge: str
    base: str


_REPO = "repos/{owner}/{repo}"
_PULL_JQ = "[.headRefOid, .state, .mergeStateStatus, .baseRefName] | @tsv"
_REST_PULL_JQ = (
    '[.head.sha, (if .merged then "MERGED" else .state | ascii_upcase end),'
    ' (.mergeable_state // "" | ascii_upcase), .base.ref] | @tsv'
)
# gh pr checks buckets, from the check-run and commit-status REST fields.
_REST_RUNS_JQ = (
    ".check_runs[] | {name, link: .html_url, bucket: ("
    'if .status != "completed" then "pending"'
    ' elif .conclusion == "success" then "pass"'
    ' elif .conclusion == "skipped" or .conclusion == "neutral" then "skipping"'
    ' elif .conclusion == "cancelled" then "cancel" else "fail" end)}'
)
_REST_STATUS_JQ = (
    ".statuses[] | {name: .context, link: .target_url, bucket: ("
    'if .state == "success" then "pass" elif .state == "pending" then "pending"'
    ' else "fail" end)}'
)


def rate_limited(exc: GhError) -> bool:
    """Whether ``gh`` failed on a spent rate limit, by its own message."""
    return "rate limit" in str(exc).lower()


def _number(pr: str) -> str:
    return pr.rstrip("/").rsplit("/", 1)[-1]


def pull(pr: str, run: Callable[..., str] = gh, *, rest: bool = False) -> Pull:
    """Return the pull request's state, through REST once GraphQL is rate-limited.

    ``gh pr view`` spends the GraphQL limit; ``gh api`` on the pulls endpoint
    spends the separate REST one.
    """
    try:
        if rest:
            raw = run("api", f"{_REPO}/pulls/{_number(pr)}", "--jq", _REST_PULL_JQ)
        else:
            raw = run("pr", "view", pr, "--json", "headRefOid,state,mergeStateStatus,baseRefName",
                      "--jq", _PULL_JQ)  # fmt: skip
    except GhError as exc:
        if rest or not rate_limited(exc):
            raise
        return pull(pr, run, rest=True)
    fields = raw.rstrip("\n").split("\t")
    if len(fields) != len(Pull._fields):
        msg = f"gh: unexpected pull request fields: {raw!r}"
        raise GhError(msg)
    return Pull(*fields)


def base_overlap(pr: str, found: Pull, run: Callable[..., str] = gh) -> list[str]:
    """Return the pull request's files that its base branch changed since they diverged."""
    moved = run("api", f"{_REPO}/compare/{found.head}...{found.base}", "--jq", ".files[].filename")
    mine = run("api", f"{_REPO}/pulls/{_number(pr)}/files", "--paginate", "--jq", ".[].filename")
    return sorted(set(moved.split()) & set(mine.split()))


def _rest_checks(pr: str, run: Callable[..., str]) -> list[dict[str, str]]:
    commit = f"{_REPO}/commits/{pull(pr, run, rest=True).head}"
    raw = run("api", f"{commit}/check-runs", "--paginate", "--jq", _REST_RUNS_JQ)
    raw += run("api", f"{commit}/status", "--jq", _REST_STATUS_JQ)
    return [json.loads(line) for line in raw.splitlines() if line.strip()]


def pr_checks(pr: str, fields: str, run: Callable[..., str] = gh) -> list[dict[str, str]]:
    """Return a pull request's checks; an empty list when its head has none.

    ``gh pr checks`` fails with no output when nothing is reported, so the
    ``statusCheckRollup`` field of ``gh pr view`` (listed in its ``--help``)
    decides between "no checks" and a real ``gh`` failure. A spent GraphQL
    rate limit reads the head's check runs and commit statuses through REST.
    """
    try:
        raw = run("pr", "checks", pr, "--json", fields, checks=True)
    except GhError as exc:
        if rate_limited(exc):
            return _rest_checks(pr, run)
        length = ".statusCheckRollup | length"
        rollup = run("pr", "view", pr, "--json", "statusCheckRollup", "--jq", length)
        if rollup.strip() != "0":
            raise
        return []
    if not raw.strip():
        return []
    checks = json.loads(raw)
    if not isinstance(checks, list):
        msg = "gh pr checks: expected a JSON list"
        raise GhError(msg)
    return [{str(k): str(v) for k, v in item.items()} for item in checks]


@asynccontextmanager
async def task_group() -> AsyncGenerator[asyncio.TaskGroup]:
    """Yield a ``TaskGroup`` that raises the first failure as itself, not an ``ExceptionGroup``."""
    try:
        async with asyncio.TaskGroup() as group:
            yield group
    except ExceptionGroup as failure:
        raise failure.exceptions[0] from None


async def gather[T](calls: Sequence[Callable[[], T]], limit: int = 4) -> list[T]:
    """Run blocking calls in threads, at most ``limit`` at once; results keep call order.

    The first failure is raised as itself (not an ``ExceptionGroup``) and
    cancels the calls not yet finished.
    """
    gate = asyncio.Semaphore(limit)

    async def one(call: Callable[[], T]) -> T:
        async with gate:
            return await asyncio.to_thread(call)

    async with task_group() as group:
        tasks = [group.create_task(one(call)) for call in calls]
    return [task.result() for task in tasks]
