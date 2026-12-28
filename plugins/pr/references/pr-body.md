<!-- Vendored from shared/pr-body.md; edit that file, then run 'scripts/marketplace.py portable'. -->
# Pull request body contract

Apply to every pull request created or rewritten by a skill, whether through
`/pr:pr` or a plugin's `--pr` flag, alongside `prose-rules.md`.

`../scripts/pr_body_lint.py` resolves from this file's directory; write its
absolute path literally in each command.

## Framing and scannability

- Open non-trivial pull requests with a 1–2 sentence problem/outcome lead
  before any bullet list so a reader gets the point before scanning details.
- Keep bullets to 1–2 short sentences across every section (`Summary`,
  `Changes`, `Design decisions`, `Test plan`, and repository template
  prompts). Never stuff multi-sentence paragraphs or symbol piles into a
  single bullet.
- Collapse bulky evidence (file manifests, long logs, wide benchmark
  matrices) in `<details>` with a blank line after `</summary>` and plain
  text inside `<summary>`.
- Write each paragraph and bullet on one line (no hard-wrapping).

## Repository templates

When the repository has a pull request template (`.github/pull_request_template.md`,
`pull_request_template.md`, or `docs/pull_request_template.md`), keep its
sections and headings, strip leftover placeholder HTML comments and prompt
parentheticals when filling them, and use nested sub-bullets when one prompt
holds multiple failures or gates.

## What not to include

- Test, file, or line-changed counts (`855/855 tests`, `648 files`, `12 files changed`).
- Bare commit SHAs (except a template's evidentiary baseline field),
  file-level line numbers, or commit-by-commit sections (`## Commits`,
  `## Atomic Commits`).
- `Co-Authored-By`, `Generated with`, `Created with`, or other tool trailers
  or model footers, and decorative emoji.
- Per-file diff inventories and branch-internal narrative (intermediate
  attempts, reverted drafts, or internal review-round diaries).

## Check before creating

Write the title and body to scratch files with the file-writing tool (never
inline shell strings or heredocs), then scan them before `gh pr create` or
`gh pr edit`:

```console
$ python3 <absolute-pr_body_lint.py> \
    --title-file <dir>/title.txt \
    <dir>/body.md
```

Exit 1 prints `<line>\t<category>` (`0` for title hits). Fix every hit, or
collapse genuine benchmark/evidence output inside `<details>`, and rerun
until exit 0 before calling `gh pr create --body-file <dir>/body.md`.
