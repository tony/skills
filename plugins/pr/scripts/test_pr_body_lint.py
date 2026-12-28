"""Tests for pr_body_lint.py."""

# ruff: noqa: S101, INP001, D103
import doctest
import importlib.util
import io
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import pr_body_lint as linter
import pytest


def cli(*argv: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        status = linter.main(list(argv))
    return status, out.getvalue(), err.getvalue()


def test_doctests() -> None:
    # Copies of this vendored module share a basename, so pytest collects none.
    script = Path(__file__).with_name("pr_body_lint.py")
    spec = importlib.util.spec_from_file_location("pr_body_lint_doctests", script)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    result = doctest.testmod(module)
    assert result.attempted > 0
    assert result.failed == 0


def test_clean_pr_with_pinned_links_baseline_and_details_passes() -> None:
    body = """\
The counter dropped hits under concurrent requests. This branch guards increments with a lock.

## Summary

- Fix lost hits in `Counter.record()` under concurrent requests.
- Pin `libtmux/setup-tmux@96c8f0d575eae62d1c3419ef919b69ecc43f3cac` in CI.

### Failure before the fix

- Baseline: `448b92d`
- Pinned check: [Checks on f20115e89df6](https://github.com/o/r/commit/f20115e89df6/checks)

<details>
<summary>Benchmark table</summary>

1694 passed across 648 files at `c1c452d60`.

</details>

<!--
Multi-line comment that wraps at sixty characters
should not trigger a hard-wrap finding in prose.
-->
"""
    assert linter.lint_pr(body, title="metrics(fix[counter]) Guard concurrent hits") == []


@pytest.mark.parametrize(
    ("title", "body", "expected"),
    [
        (
            "Fix race 🚀",
            "## Summary\n\n- Guard hits.\n",
            [linter.Finding(0, "ai-signature")],
        ),
        (
            "",
            "## Summary\n\n- Guard hits.\n\nCreated with Claude Opus 5.6 in Claude Code.\n",
            [linter.Finding(5, "ai-signature")],
        ),
        (
            "",
            "## Summary\n\n- Guard hits.\n\nCo-Authored-By: Claude <noreply@anthropic.com>\n",
            [linter.Finding(5, "ai-signature")],
        ),
        (
            "",
            "## Test plan\n\n- [x] `pytest`: 1694 passed across (648 files).\n",
            [linter.Finding(3, "brittle-count")],
        ),
        (
            "",
            "## Test plan\n\n- [x] `@pkg/react` 61/61 files, 855/855 tests.\n",
            [linter.Finding(3, "brittle-count")],
        ),
        (
            "",
            "## Atomic Commits\n\n1. `50d7af5c7` — `fix(a) one`\n",
            [linter.Finding(1, "commit-log"), linter.Finding(3, "commit-log")],
        ),
        (
            "",
            "## Summary\n\nTwo commits targeting `master` (`c1c452d60`).\n",
            [linter.Finding(3, "bare-sha")],
        ),
        (
            "",
            "## Adversarial Reviews Applied\n\nFour separate Claude agents rejected the draft.\n",
            [linter.Finding(1, "review-diary"), linter.Finding(3, "review-diary")],
        ),
        (
            "",
            (
                "This paragraph is wrapped right around sixty characters so\n"
                "GitHub renders an unintended line break mid-sentence.\n"
            ),
            [linter.Finding(1, "hard-wrap")],
        ),
        (
            "",
            "<details>\n<summary>**Log**</summary>\nline\n</details>\n",
            [linter.Finding(2, "details-blank"), linter.Finding(2, "summary-markdown")],
        ),
    ],
)
def test_lint_catches_banned_patterns(
    title: str,
    body: str,
    expected: list[linter.Finding],
) -> None:
    assert linter.lint_pr(body, title=title) == expected


def test_code_spans_and_fences_suppress_prose_false_positives() -> None:
    body = """\
## Summary

- Render `💡` in the subset font.

```text
1694 passed across 648 files at c1c452d60
Created with Claude
```
"""
    assert linter.lint_pr(body) == []


def test_cli_reads_title_file_and_reports_exit_codes(tmp_path: Path) -> None:
    body = tmp_path / "body.md"
    title = tmp_path / "title.txt"
    body.write_text("## Summary\n\n- Guard concurrent hits.\n", encoding="utf-8")
    title.write_text("Fix race\n", encoding="utf-8")
    assert cli("--title-file", str(title), str(body)) == (0, "", "")

    title.write_text("Fix race 🚀\n", encoding="utf-8")
    status, out, err = cli("--title-file", str(title), str(body))
    assert (status, out, err) == (1, "0\tai-signature\n", "")

    exit_error = 2
    status, out, err = cli(str(tmp_path / "missing.md"))
    assert status == exit_error
    assert out == ""
    assert "missing.md" in err
