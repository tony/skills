# rebase

Rebase onto trunk with file-overlap reading, conflict resolution, and quality-check verification.

## Installation

From a shell, one command installs the plugin for Claude Code and
adds the marketplace first if it is missing:

```console
$ claude plugin install rebase --marketplace tony/skills
```

Inside a Claude Code session, add the marketplace:

```text
/plugin marketplace add tony/skills
```

Install the plugin:

```text
/plugin install rebase@skills
```

In Codex, add the marketplace:

```console
$ codex plugin marketplace add tony/skills
```

Install the plugin:

```console
$ codex plugin add rebase@skills
```

Claude Code uses a leading slash (`/rebase:…`). Codex omits it (`rebase:…`).

## Skills

`/rebase:rebase` in Claude Code, `rebase:rebase` in Codex: rebase the current
branch onto trunk, resolve conflicts, and run the checks your `AGENTS.md` / `CLAUDE.md`
defines. It runs when you ask for a rebase and never pushes.

`/rebase:modernize [<pr>] [--push]`: read what the base branch did since an
old pull request diverged, then end at `MODERNIZE` (rebase it as above),
`REWORK`, or `CLOSE`. It never closes, merges, or comments on the pull
request, and pushes only with `--push`. Needs `gh`.

## Prerequisites

- git 2.36 or newer.
- Python 3.14 or newer on a POSIX host, for the recovery helper.
- With an older `python3`, the skills look for Python 3.14 or newer on `PATH`
  or through uv, mise, asdf, or pyenv, and ask before uvx, uv, pipx, or mise
  downloads one.
- A remote carrying trunk; selection follows
  [the skill's inspection phase](skills/rebase/SKILL.md).

The helper keeps a backup branch and any saved edits, including their staging.
Conflicts remain available for a decision. Runtime depends on the commits
replayed and the project's quality checks, which run once after resolution.

## Credits

`/rebase:modernize` is adapted from
[`modernize`](https://github.com/t3dotgg/tstack/blob/b4260d8/skills/modernize/SKILL.md)
in Theo Browne's tstack (MIT).
