# Code and architecture review

Posture: `experimental` (repair asymmetric contracts, stale skill prose, or leaky boundaries at the owning module and regenerate portable exports in the same pull request).

A posture tells a reviewer how to treat a compatibility shim, meaning code kept only so an older caller keeps working. `experimental`: the public interface can still change between releases. Repair a wrong boundary at its owner and update callers in the same change. A shim is residue unless a named consumer needs it and its removal condition is recorded. `stable`: users depend on the released interface. A breaking change ships with a shim or a deprecation path, a changelog entry and migration notes. A shim stays until its removal condition is met. `private`: the repository has no outside consumers. Change every caller in the same pull request and keep no shim.

Review the complete change against `<base>`, including untracked files. Report all findings in one pass and do not edit files unless asked. Automated review tools read `REVIEW.md` from `<base>`, keep total Markdown links across `REVIEW.md` and `@`-included files at `64` or fewer, and skip symbolic links.

## 1. Ownership map

Trace every change to its owning directory before reading downstream copies or generated exports. Check sibling surfaces (Claude Code and Codex manifests, in-place plugin files and `.agents/skills/` portable copies, skill prose and bundled `scripts/`) that share the contract.

| Layer | Paths | Owns | Must not own |
| --- | --- | --- | --- |
| Shared references and stdlib helpers | `shared/`, `shared/vendor.yml` | Cross-plugin prose rules, Python fallback instructions, and Python 3.14 stdlib-only modules vendored into multiple plugins | Plugin-specific workflows, third-party imports, or Python 3.15-only syntax (`lazy import`) |
| Self-contained plugins | `plugins/<name>/{skills,references,scripts,templates,evals,.claude-plugin}/` | Host-agnostic skill workflows, deterministic Python 3.14 stdlib scripts, per-plugin evals, and `.claude-plugin/plugin.json` version bumps | Links leaving the plugin directory, hand-edited copies of `shared/` files, hardcoded ecosystem test commands in general-purpose skills, or `!` context expansion |
| Marketplace tooling and gates | `scripts/`, `.claude-plugin/marketplace.json` | Manifest validation (`marketplace.py lint`), version sync (`sync`), portable rendering (`portable`), commit linting (`commit_lint.py`), and Python 3.15 dev tooling | Hand-maintained duplicates inside `.agents/` or `plugins/*/.codex-plugin/`, or runtime imports from `scripts/` inside shipped plugins |
| Routing corpus and cross-plugin evals | `evals/cases/`, `evals/routing-*/` | Offline TF-IDF description routing (`skill_evals.py check`) and multi-plugin arbitration cases | Cached `evals/results/` artifacts committed to Git or trigger cases that pass when every plugin fires unconditionally |

### Changing the map

Automated reviewers load `REVIEW.md` from `<base>`, not from the pull request head. Do not `BLOCK` against `<base>:REVIEW.md`'s prior owner row when a pull request migrates a rule or helper cleanly to a single owner (for example promoting a repeated plugin helper into `shared/` and `shared/vendor.yml`), updates callers, plugin versions, generated portable outputs, tests, and `REVIEW.md` in the same diff, and states the old and new owner in the pull request description.

## 2. Adapters, generated outputs, and boundary leaks

- **Adapter versus duplicated rule**: `scripts/marketplace.py portable` and `sync --write` legitimately project `.claude-plugin/` and `shared/` sources into `.agents/` and `plugins/*/.codex-plugin/`. Block when a change edits generated files or vendored `plugins/*/references/` copies by hand instead of changing the authoritative source and regenerating, or restates [WRITING.md](.github/WRITING.md) and [PYTHON.md](.github/PYTHON.md) rules inside individual skills instead of linking the vendored reference.
- **Deterministic script versus skill prose**: Argument parsing, git plumbing, digest hashing, and process supervision belong in tested `plugins/<name>/scripts/*.py` modules (`#!/usr/bin/env python3`, Python 3.14 stdlib only, paired with `../../references/python.md`); judgment and output contracts belong in `SKILL.md` and `references/`.
- **Zero-import and floor leaks**: Reject `plugins/*/scripts/` or `shared/*.py` code that imports dev-group packages, uses Python 3.15-only syntax, drops executable bits on shebang scripts, weakens public types with unverified casts or `# type: ignore`, or swallows subprocess errors silently.

## 3. Regression bite and gate verification

1. **Baseline selection (for bug fixes and behavioral script or lint changes)**: Prove the regression test fails for the stated reason on `<base>` before the fix. When a follow-up commit fixes a defect introduced earlier in the same open pull request that did not exist on `<base>`, cite the pre-fix pull request commit (`<pre_fix_head>`) and prove the test fails there.
2. **Real owner execution**: Temporarily revert modified non-test production files and remove newly added production files while keeping test files intact; confirm the test fails inside the real script or linter function rather than a mock, then restore and run the repository gates in [AGENTS.md](AGENTS.md#quality-gates) (including the Python 3.14 floor check, `marketplace.py lint`, `sync --check`, `portable --check`, `versions`, and `skill_evals.py check`).
3. **Partial multi-step failure**: When a skill or script mutates git worktrees, manifests, or temporary snapshots across sequential steps, verify what state persists if step `N` fails and verify the halted-run output tells the caller how to recover.

## 4. Precedent, exceptions, and decision

- Existing trunk violations are migration debt, not precedent for new skills or scripts. Keep unrelated cleanup out of scoped pull requests.
- Upstream workarounds require a `.github/workarounds.toml` entry with a lockfile predicate (`<pypi|cargo|npm>:<pkg>>=<version>`, never a calendar date) or `issue_only = true` with `reason_no_lock` for external CLIs (`claude`, `codex`, `git`), plus the workaround `id` cited in source.
- Before blocking on placement, state the strongest case that the change is a valid portable projection, host compatibility adapter, or single-PR ownership transfer, and explain why that case fails.
- Emit `BLOCK` or `NO FINDINGS` (plus optional non-blocking `NOTE` items). Do not enforce finding count quotas or fixed severity slots. Every `BLOCK` must cite the file and violated rule or failing input, and **state a concrete command, test result, or source observation that would prove the finding wrong**.

## 5. Verdict

These rules decide which findings block.

- **Base run**: A finding that code misbehaves shows its check run on `<base>` and on the change, with one line of output from each.
- **Existing and separate**: Behavior `<base>` already has does not block. Report it as a `NOTE`, unless the change adds a promise the behavior breaks; then the broken promise is the finding.
- **Unverified**: A gate nobody ran is unverified. Name the command that would run it. It holds the merge until someone runs it, and it does not make the verdict `BLOCK`.
- **Behavior defects**: A behavior defect blocks when a caller can reach it in a supported environment, or when it breaks a promise in the pull request description, a docstring, help text or the changelog. Otherwise it is a `NOTE`.
- **Checks and claims**: A weakened check, a rule written in a second place and a behavior claimed as tested with no test that bites block whether or not a caller reaches them.
