#!/usr/bin/env python3
# Vendored from shared/pr_body_lint.py; edit that file, then run 'scripts/marketplace.py portable'.
r"""Pre-create linter for pull request titles and bodies.

Checks a staged pull request body (and optional title) for patterns the PR
contract bans before ``gh pr create`` or ``gh pr edit`` runs:

- ``ai-signature``: AI co-author trailers, tool/model footers (``Generated with``,
  ``Created with ...``), and pictographic emoji.
- ``brittle-count``: file, line, or test pass counts outside fences and
  ``<details>`` blocks (``855/855 tests``, ``648 files``, ``1694 passed``).
- ``commit-log``: ``## Commits`` / ``## Atomic Commits`` sections or list items
  opening with a commit SHA.
- ``bare-sha``: unlinked 7-40 character hex commit SHAs outside fences,
  ``<details>``, URLs, and template ``Baseline:`` lines.
- ``review-diary``: branch-internal review-round headings or agent-review
  narration.
- ``hard-wrap``: multi-line prose paragraphs wrapped mid-sentence.
- ``details-blank`` / ``summary-markdown``: broken GitHub ``<details>`` blocks.

Prints ``<line>\t<category>`` (``0`` for title hits). Exits 0 when clean,
1 on any hit, and 2 on usage or unreadable input.
"""

# ruff: noqa: PLR2004
import argparse
import re
import sys
from pathlib import Path
from typing import NamedTuple


class Finding(NamedTuple):
    """One lint hit against a PR title (line 0) or body (1-indexed line)."""

    line: int
    category: str


_FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
_CODE_SPAN = re.compile(r"`[^`]*`")
_MARKDOWN_LINK = re.compile(r"\[[^\]]*\]\([^)]+\)")
_URL = re.compile(r"https?://\S+")
_HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
_LIST = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s")
_SUMMARY_MD = re.compile(r"<summary>[^<]*(?:\*\*|`|\[[^\]]*\]\(|(?<!\w)_\w)")
_DETAILS_OPEN = re.compile(r"<details\b", re.IGNORECASE)
_DETAILS_CLOSE = re.compile(r"</details>", re.IGNORECASE)

_EMOJI = re.compile(r"[\U0001F300-\U0001FAFF]")
_AI_FOOTER = re.compile(
    r"(?i)(?:"
    r"^\s*co-authored-by:\s*.*\b(?:claude|anthropic|openai|codex|copilot|gemini|cursor|chatgpt)\b"
    r"|\b(?:generated|created|drafted|written)\s+(?:with|by)\s+"
    r"(?:\[?\s*)?(?:claude|opus|sonnet|haiku|codex|gpt(?:-\d)?|openai|gemini|cursor|copilot|ai)\b"
    r")"
)
_BRITTLE_COUNT = re.compile(
    r"(?i)(?:"
    r"\b\d+/\d+\s+(?:tests?|files?|specs?|checks?|suites?)\b"
    r"|\b\d[\d,]*\s+(?:tests?|specs?)\s+(?:pass(?:ed|ing)?|fail(?:ed|ing)?|skipped)\b"
    r"|\b\d[\d,]*\s+passed\b"
    r"|\b\d[\d,]*\s+(?:tracked\s+)?(?:files?\s+(?:changed|checked)|insertions?|deletions?|lines?\s+(?:changed|of\s+code))\b"
    r"|\(\s*\d[\d,]*\s+files?\s*\)"
    r")"
)
_COMMIT_LOG_HEADING = re.compile(
    r"^(?:atomic\s+)?commits?(?:\s+(?:history|log))?$",
    re.IGNORECASE,
)
_COMMIT_LOG_ITEM = re.compile(
    r"^\s*(?:[-*+]|\d+[.)])\s+(?:\*\*)?`?(?=[0-9a-f]{7,40}\b)(?=[0-9a-f]*[0-9])(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}`?(?:\*\*)?(?:\s|[,\u2014\u2013:-])"
)
_BARE_SHA = re.compile(
    r"(?<![\w/#.@-])`?(?=[0-9a-f]{7,40}\b)(?=[0-9a-f]*[0-9])(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}`?(?![\w/-])"
)
_BASELINE_LINE = re.compile(r"^\s*(?:[-*+]\s+)?(?:\*\*)?baseline\b", re.IGNORECASE)
_REVIEW_DIARY_HEADING = re.compile(
    r"^(?:adversarial\s+(?:reviews?|judge\s+review)|review\s+iterations?|agent\s+reviews?)\b",
    re.IGNORECASE,
)
_REVIEW_DIARY_LINE = re.compile(
    r"(?i)\b(?:adversarial|separate)\s+(?:claude\s+|codex\s+)?(?:review(?:er)?s?|judges?|agents?)\s+"
    r"(?:ran|reviewed|rejected|flagged)\b"
)


def _strip_links(line: str, *, drop_labels: bool = False) -> str:
    """Remove URLs and markdown links, optionally dropping link labels too."""
    if drop_labels:
        no_md = _MARKDOWN_LINK.sub("", line)
    else:
        no_md = _MARKDOWN_LINK.sub(lambda m: m.group(0).split("](", 1)[0][1:], line)
    return _URL.sub("", no_md)


def _lint_line(
    no: int,
    line: str,
    next_line: str,
    *,
    details_depth: int,
    hits: list[Finding],
) -> tuple[bool, str]:
    """Lint one non-fenced, non-comment body line and report plain-prose status."""
    if "<summary>" in line and _SUMMARY_MD.search(line):
        hits.append(Finding(no, "summary-markdown"))
    if "</summary>" in line and next_line.strip():
        hits.append(Finding(no, "details-blank"))

    stripped = _CODE_SPAN.sub("", line)
    if _AI_FOOTER.search(line) or _EMOJI.search(stripped):
        hits.append(Finding(no, "ai-signature"))

    plain = (
        bool(stripped.strip())
        and not stripped.startswith((" ", "\t", ">", "|", "<"))
        and not _HEADING.match(stripped)
        and not _LIST.match(stripped)
    )

    hm = _HEADING.match(line)
    if hm:
        heading_text = hm.group(2).strip()
        if _COMMIT_LOG_HEADING.match(heading_text):
            hits.append(Finding(no, "commit-log"))
        if _REVIEW_DIARY_HEADING.match(heading_text):
            hits.append(Finding(no, "review-diary"))
        return plain, stripped

    if _COMMIT_LOG_ITEM.match(line):
        hits.append(Finding(no, "commit-log"))
        return plain, stripped

    if _REVIEW_DIARY_LINE.search(stripped):
        hits.append(Finding(no, "review-diary"))

    if details_depth == 0:
        if _BRITTLE_COUNT.search(_strip_links(line)):
            hits.append(Finding(no, "brittle-count"))
        sha_prose = _strip_links(line, drop_labels=True)
        if not _BASELINE_LINE.match(line) and _BARE_SHA.search(sha_prose):
            hits.append(Finding(no, "bare-sha"))

    return plain, stripped


def lint_pr(body: str, *, title: str = "") -> list[Finding]:
    r"""Return sorted lint findings for a pull request title and body.

    >>> lint_pr("## Summary\n\n- Fix the race in `Counter.record()`.\n")
    []
    >>> lint_pr("## Summary\n\n- Fix it.\n\nCreated with Claude Opus in Claude Code.\n")
    [Finding(line=5, category='ai-signature')]
    >>> lint_pr("## Summary\n\n- Pass 855/855 tests across (648 files).\n")
    [Finding(line=3, category='brittle-count')]
    >>> lint_pr("## Atomic Commits\n\n1. `50d7af5c7` fix it\n")
    [Finding(line=1, category='commit-log'), Finding(line=3, category='commit-log')]
    >>> lint_pr("<details>\n<summary>Log</summary>\nline\n</details>\n")
    [Finding(line=2, category='details-blank')]
    """
    hits: list[Finding] = []
    if title and (_AI_FOOTER.search(title) or _EMOJI.search(title)):
        hits.append(Finding(0, "ai-signature"))

    raw = body.splitlines()
    fence = ""
    details_depth = 0
    in_comment = False
    para: list[tuple[int, str]] = []

    def flush_para() -> None:
        if len(para) >= 2 and all(40 <= len(text) <= 100 for _, text in para[:-1]):
            hits.append(Finding(para[0][0], "hard-wrap"))
        para.clear()

    for idx, line in enumerate(raw):
        no = idx + 1
        fm = _FENCE.match(line)
        if fm:
            flush_para()
            mark = fm.group(1)
            if not fence:
                fence = mark
            elif mark[0] == fence[0] and len(mark) >= len(fence):
                fence = ""
            continue
        if fence:
            continue

        if in_comment:
            flush_para()
            in_comment = "-->" not in line
            continue
        if "<!--" in line:
            flush_para()
            in_comment = "-->" not in line.split("<!--", 1)[1]
            if line.lstrip().startswith("<!--"):
                continue

        if _DETAILS_OPEN.search(line):
            flush_para()
            details_depth += len(_DETAILS_OPEN.findall(line))
        if _DETAILS_CLOSE.search(line):
            flush_para()
            details_depth = max(0, details_depth - len(_DETAILS_CLOSE.findall(line)))

        next_line = raw[idx + 1] if idx + 1 < len(raw) else ""
        plain, stripped = _lint_line(
            no,
            line,
            next_line,
            details_depth=details_depth,
            hits=hits,
        )
        if plain:
            para.append((no, stripped))
        else:
            flush_para()

    flush_para()
    return sorted(set(hits))


class _CliArgs(NamedTuple):
    body: Path
    title: str
    title_file: Path | None


def _parse_args(argv: list[str]) -> _CliArgs:
    parser = argparse.ArgumentParser(
        prog="pr_body_lint.py",
        description="Lint a pull request title and body before gh pr create or gh pr edit.",
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--title", default="", help="PR title string to check.")
    group.add_argument("--title-file", type=Path, help="Path to a file containing the PR title.")
    parser.add_argument("body", type=Path, help="Path to the PR body markdown file.")
    raw = parser.parse_args(argv)
    body = raw.body if isinstance(raw.body, Path) else Path(str(raw.body))
    title = raw.title if isinstance(raw.title, str) else ""
    title_file = raw.title_file if isinstance(raw.title_file, Path) else None
    return _CliArgs(body=body, title=title, title_file=title_file)


def main(argv: list[str]) -> int:
    """Lint the PR body file and optional title; exit 0 clean, 1 on hits, 2 on error."""
    try:
        args = _parse_args(argv)
    except SystemExit as exc:
        return exc.code if isinstance(exc.code, int) else 2

    try:
        body = args.body.read_text(encoding="utf-8")
        title = (
            args.title_file.read_text(encoding="utf-8").strip()
            if args.title_file is not None
            else args.title
        )
    except OSError as exc:
        sys.stderr.write(f"pr_body_lint.py: {exc}\n")
        return 2

    hits = lint_pr(body, title=title)
    for hit in hits:
        sys.stdout.write(f"{hit.line}\t{hit.category}\n")
    return 1 if hits else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
