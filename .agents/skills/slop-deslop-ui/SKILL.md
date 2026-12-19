---
name: slop-deslop-ui
description: >-
  Use when a UI looks like AI slop: eyebrow labels, fake status badges,
  purple gradients, nested cards, emoji headings, or marketing copy.
allowed-tools: ["Bash", "Read", "Grep", "Glob", "Edit", "AskUserQuestion"]
metadata:
  argument-hint: "[<file-or-directory>...] [--fix]"
  source: "plugins/slop/skills/deslop-ui/SKILL.md"
---

# this skill

Audit interface code and copy for the smells in
`references/ui-smells.md`, and propose the plain version of each.

For slop in commit messages and diffs, use the `slop-deslop` skill; for slop in
tracked files generally, use the `slop-scan` skill.

## `$ARGUMENTS` contract

Non-flag tokens are files or directories to audit. `--fix` applies the
findings the user approves in the Orchestration Plan; without it the
run edits nothing. A request in the prompt to fix or apply counts as
`--fix`. The run never commits or pushes.

With no paths, audit markup the user pasted, if any: skip the git
commands, and reply with code instead of editing files. Otherwise audit
the UI files changed since trunk (Step 1). When none changed, ask which
screen or component to audit; without a question tool, stop with the
halted result under Output.

## Step 1: Resolve the scope

UI files are:

- Markup and component templates: `*.html`, `*.jsx`, `*.tsx`, `*.vue`,
  `*.svelte`, `*.astro`, `*.mdx`, `*.erb`, `*.php`, `*.twig`, `*.njk`,
  `*.hbs`, `*.heex`, `*.liquid`.
- Stylesheets: `*.css`, `*.scss`, `*.sass`, `*.less`.
- String catalogs that hold UI copy: locale JSON or YAML, `*.po`.

Skip vendored, generated, and ignored files. Outside a git repository,
skip the git commands in every step.

Find the trunk; when `origin/HEAD` is unset, try `origin/main`, then
`origin/master`:

```console
$ git symbolic-ref --short refs/remotes/origin/HEAD
```

```console
$ git merge-base HEAD <trunk>
```

Write the literal trunk and merge-base in each later command; shell
variables do not persist between Bash calls. With no paths, list files
changed since the merge-base, committed or not, then untracked files,
and keep the UI files that still exist:

```console
$ git diff --name-only <merge-base>
```

```console
$ git ls-files --others --exclude-standard
```

## Step 2: Read the product and its design language

Gather these before judging any element:

- What the product does and for whom, from the README, `AGENTS.md` or
  `CLAUDE.md`, and the page's route or title. A landing page, a staff
  tool, and a public app warrant different copy.
- The design tokens: the theme config (`tailwind.config.*`, CSS custom
  properties, a tokens file) and any brand guide. A color, font, or
  style defined there is the brand, so the palette and tasteful-AI
  smells do not apply to it.
- The brief: the user's request, the ticket and PR description when the
  branch has them, and the branch's commit messages. The leakage check
  compares copy against it.

```console
$ git log --format=%B "<merge-base>..HEAD"
```

## Step 3: Detect

1. Run the commands in `references/ui-smells.md` § Search signals
   over the scope.
2. Read each file in scope whole. Leakage, card nesting, slogan stacks,
   and button hints rarely match a pattern.
3. For each candidate, read the condition that renders it and the
   component that wraps it, then apply § The motivation test and the
   smell's keep guard.
4. A candidate that passes goes under Kept with the state or hierarchy
   it carries. Every other candidate is a finding, named by smell and
   `path:line`.

## Step 4: Propose changes

Write replacement copy per `references/prose-rules.md` and the
fix under § Performative copy. For each finding, write the change: a
diff for markup and styles, before and after for copy.

- Change only what the finding names. Keep layout, behavior, and
  accessibility attributes (`aria-*`, `alt`, `role`, focus styles).
- Remove a wrapper with its decoration only when the wrapper exists for
  that decoration alone.
- Never invent a product claim, feature, or number. When the plain
  version needs a fact the code does not hold, such as what the screen
  is for, ask, or leave the finding with the question.
- Before changing a copy string, search the repository for it with
  `rg -F`. Tests and snapshots that pin the string change in the same
  edit; list the other locales of the string as needing translation,
  and never machine-translate them.

Without `--fix`, print the report under Output and stop.

## Orchestration Plan

Reached only with `--fix`. Write the plan per
`references/prose-rules.md`.

Enter plan mode before the first edit. In Claude Code call `EnterPlanMode`; in
Cursor, Codex, or Gemini use `/plan` or `Shift+Tab`. Where plan mode is
unavailable, present the plan as text.

The plan contains:

1. The findings to apply, by smell and `path:line`.
2. Every file the edits touch, including tests, snapshots, and locale
   files.
3. The project's format, lint, and type-check commands, resolved per
   `references/verification-gates.md` § Local gate buckets.
4. Copy changes waiting on a fact from the user.

Present the plan and wait for approval, then exit plan mode.

## Step 5: Apply and validate

1. Edit the approved findings.
2. Re-run the search signals for the fixed smells on the edited files
   and read the changed lines back. Report any hit that remains.
3. Run the gate commands from the plan. Report each as pass or fail
   with its first error. Never install dependencies to make a gate run.
4. Leave the edits uncommitted for the user to review.

## Output

Write the report per `references/prose-rules.md`, with these
sections in this order:

1. `## Findings`: one plain sentence per finding, opening with
   `path:line` and the smell name, naming the element and why it is
   unmotivated. Order findings by smell as `ui-smells.md` lists them.
2. `## Kept`: one sentence per candidate that passed, naming the state
   or hierarchy it carries. Omit when none.
3. `## Proposed changes` after an audit, or `## Changes` after `--fix`:
   the diff or before and after for each finding.
4. `## Validation`: after `--fix` only, remaining hits and gate results.

Use plain text outside a code fence, plain bullets, no bold labels, no
preamble or recap, and no local paths:

````text
## Findings

- src/Dashboard.tsx:6 eyebrow: `01 // OVERVIEW — ACTIVE` sits above a heading that already names the section.
- src/Dashboard.tsx:9 fake telemetry: the pinging dot and `LIVE` pill mark a page that is always live.
- src/Dashboard.tsx:12 context leakage: "processed locally in your browser with WebAssembly" describes the build, not the user's task.

## Kept

- src/Dashboard.tsx:14 `animate-pulse` on "Syncing (3 left)" renders only while a sync runs.

## Proposed changes

```diff
-        <p className="font-mono text-xs uppercase tracking-widest text-slate-400">01 // OVERVIEW — ACTIVE</p>
```
````

A run with nothing to report prints one sentence: `No UI smells found
in <scope>.` A halted run prints one sentence naming the cause, then
what the user must do, with no sections.

End with the next step through `ask-user-choice`: after an audit, offer
applying all findings, applying the ones the user names, or stopping;
applying runs the Orchestration Plan as under `--fix`. After `--fix`,
offer reviewing the diff with `git diff` and committing it. Without a
question tool, print the options as a plain list and stop.


## Portability notes

- `ask-user-choice` — present the listed options and wait for the user to pick one. Hosts with a structured multiple-choice tool (Claude Code's `AskUserQuestion`) should use it; otherwise print a numbered list and wait for a numbered reply. Never proceed on an assumed answer.
- `$ARGUMENTS` — the text the user passed when invoking this skill. If your host does not substitute it, read it as the user's request in the current turn, and ask when there is none.
- Bundled files — every relative path in this skill points at a file shipped inside this skill directory. Read them from here, not from the host's plugin tree.
