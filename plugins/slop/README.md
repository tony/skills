# slop

Find AI slop, verbose noise, and brittle references in a branch's commits
or in the tracked files at HEAD, and fix them with reviewable patches.
Find the design smells models leave in generated interfaces, and propose
the plain version of each.

## Installation

From a shell, one command installs the plugin for Claude Code and
adds the marketplace first if it is missing:

```console
$ claude plugin install slop --marketplace tony/skills
```

Inside a Claude Code session, add the marketplace:

```text
/plugin marketplace add tony/skills
```

Install the plugin:

```text
/plugin install slop@skills
```

In Codex, add the marketplace:

```console
$ codex plugin marketplace add tony/skills
```

Install the plugin:

```console
$ codex plugin add slop@skills
```

Claude Code uses a leading slash (`/slop:…`). Codex omits it (`slop:…`).

## Skills

| Claude Code | Codex | Description |
|---|---|---|
| `/slop:deslop` | `slop:deslop` | Audit the branch's commits since trunk; resolve through fixup commits and autosquash. |
| `/slop:scan` | `slop:scan` | Audit tracked files at HEAD; land one atomic commit per finding after quality-gate checks. |
| `/slop:deslop-ui` | `slop:deslop-ui` | Audit UI markup, styles, and copy for LLM design smells; propose fixes, and apply them after plan approval. |

`/slop:deslop` and `/slop:scan` are invoked by name only. They share one
signature registry, one quality-gate discovery procedure, and one
tone-calibration step. `/slop:deslop-ui` also routes from a request such
as "this page looks like AI slop", because it edits nothing without
`--fix` and never commits.

## Choosing

Use `/slop:deslop` before opening a PR, when the slop sits in commits
you are about to ship. With `--apply-rebase` it rewrites history, requires
`--force-rewrite-pushed` for published commits, and refuses merge commits.

Use `/slop:scan` for slop already on trunk or in long-lived files. It
only adds commits, so it is safe on pushed and shared branches.

Use `/slop:deslop-ui` when a screen looks generated: monospace eyebrow
labels, pulsing badges on static state, default purple gradients, cards
nested in cards, emoji headings, copy that explains the stack, or
marketing verbs on a utility screen. It reads the project's brand tokens
and keeps an element that signals state or hierarchy, such as a pulse
that runs only while a sync is in flight.

## How it works

`/slop:deslop` and `/slop:scan` run the same detection pipeline: lock
the baseline at the trunk merge-base, discover the project's format,
lint, typecheck, and test commands from `AGENTS.md`, `CLAUDE.md`, and
`.github/CONTRIBUTING.md`, calibrate subjective signals against trunk
history, then run a regex pass and an optional semantic verifier. Both
write a numbered patch series under the git directory first. Nothing changes
until you pass an apply flag and confirm.

`/slop:deslop` writes `deslop/<ts>-<pid>/` under the git directory with a checkpointed
`apply.sh`. `--apply-patches` offers fixup commits on `HEAD`;
`--apply-rebase` also offers an autosquash, with a backup branch first
and quality gates inside the conflict loop.

`/slop:scan` writes `slop-scan/<ts>-<pid>/` under the git directory with `commits.json`.
`--apply` offers the per-finding loop: apply the patch, run gates and commit
hooks in a disposable worktree, then publish the approved file. A gate or
hook failure leaves the checkout untouched. Edit
`commits.json` first, then re-run with `--apply --from=<run-dir>` to commit
your wording.

## Arguments

Audit the branch since trunk:

```text
/slop:deslop
```

Offer fixup commits on `HEAD`:

```text
/slop:deslop --apply-patches
```

Offer autosquash, with tests in the conflict loop:

```text
/slop:deslop --apply-rebase --run-tests
```

Audit commit messages only, with the strict budget:

```text
/slop:deslop --message-only --budget=strict
```

Let `--apply-rebase` rewrite a branch that was already pushed:

```text
/slop:deslop --force-rewrite-pushed --apply-rebase
```

Audit the repo without applying anything:

```text
/slop:scan
```

Scope to a subdirectory:

```text
/slop:scan --paths='src/**'
```

Include the last 50 commits, as advisory findings:

```text
/slop:scan --with-history=50
```

Offer the per-finding commit loop:

```text
/slop:scan --apply
```

Commit a series you reviewed, keeping your edits to `commits.json`:

```text
/slop:scan --apply --from=<run-dir>
```

Stop on the first gate failure instead of skipping:

```text
/slop:scan --apply --on-fail=stop
```

Audit the UI files the branch changed:

```text
/slop:deslop-ui
```

Audit one component and apply the approved fixes:

```text
/slop:deslop-ui src/components/Dashboard.tsx --fix
```

## Project overrides

`.claude/slop.local.yml` in the repo root changes the registry for
`/slop:deslop` and `/slop:scan` with `replace:`, `append:`, and
`delete:` lists of signature ids. An id may appear under only one key.
The file is read as a YAML subset: top-level scalars and lists of flat
mappings, quoted or plain scalars, and single-line `[a, b]` lists.
Anchors, tags, nested mappings, and multi-line flow lists exit with an
error naming the line.

## Standalone detector

`scripts/slop_detect.py` runs without a model for CI or a pre-commit hook.
It prints one JSON object of findings from `messages` (commit messages),
`diff` (a unified diff on stdin), or `files` (tracked paths), and exits 2
on a malformed registry. For example, check the branch's commit messages:

```console
$ git log -z --format=%H%x1f%B origin/main..HEAD | python3 scripts/slop_detect.py messages \
    --registry references/signatures.yml
```

## Safety

- Audit first: without an apply flag, nothing changes.
- Tier A findings apply without a per-finding prompt once you pick an
  apply choice; Tier B needs your confirmation per finding; Tier C is
  advisory.
- A project whose `AGENTS.md`, `CLAUDE.md`, or `CONTRIBUTING.md` requires
  AI-assistance disclosure keeps attribution footers as a Tier B proposal.
- `/slop:deslop` creates a backup branch before touching history and
  never pushes.
- `/slop:scan` checks the live target before publication and preserves
  unrelated staged, unstaged, and untracked work. Gates and commit hooks
  run in isolation; a blocked publication retains a recovery branch.
- `/slop:deslop` and `/slop:scan` stage explicit paths only and never
  bypass hooks.
- `/slop:deslop-ui` edits files only under `--fix`, after you approve its
  plan, and leaves the edits uncommitted.

## Credits

`/slop:deslop-ui` adapts its smell catalog from birep's public-domain
gist [LLM UI Smells & How to Avoid Them](https://gist.github.com/birep/bb865b2799d3f86d55fde62d7911afbb).

## Prerequisites

- git
- rg (optional): `/slop:deslop-ui` runs its search signals with ripgrep,
  and reads the files in scope instead when it is missing
- python3 (3.14 or newer): runs the regex matcher and the `apply.sh` renderer
- With an older `python3`, the skills look for Python 3.14 or newer on `PATH`
  or through uv, mise, asdf, or pyenv, and ask before uvx, uv, pipx, or mise
  downloads one.
- Formatter, linter, type-checker: discovered at runtime from the
  project's conventions files.
