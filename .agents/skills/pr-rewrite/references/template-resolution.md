# PR Template Resolution

Procedure for skills that draft a PR description from scratch (the `pr` skill and
this skill). the `pr-refresh` skill never resolves templates; it keeps the
existing structure and does not discuss templates at all.

## Precedence

1. **Template named in the user's message.** When the message or
   argument names a template (a file path, a repo-relative path, or a
   URL), read it and use it. It wins over everything below with no
   question. When the named path does not exist, ask the user to correct
   it; never fall back silently.

2. **Repository template.** Search these locations, case-insensitively:
   - `.github/pull_request_template.md`
   - `pull_request_template.md` (repo root)
   - `docs/pull_request_template.md`
   - `.github/PULL_REQUEST_TEMPLATE/*.md` (multi-template directory)

3. **No template.** Use the section patterns in the `pr` skill (the `pr` skill,
   step 3).

Never mention templates in the reply except to ask which one applies: no
"no template found", no "I used the default sections", no list of skipped
templates.

## When to ask

Ask through `ask-user-choice`, never guess, when:

- The multi-template directory holds more than one template and the
  message does not say which applies.
- Templates in more than one standard location differ.
- The user's mention is ambiguous (a name that matches several files).

Offer the candidates as options, plus the `pr` skill section patterns. Without
an interactive question tool, use the `pr` skill section patterns.

## Blending

A template supplies the structure: keep its sections, order, headings, and
checklists, and strip placeholder HTML comments and prompt parentheticals when
filling them. When one template prompt holds several failures or gates, use
nested sub-bullets instead of packing them into a single line. The the `pr` skill
patterns (lead + verb-first Summary bullets, short bullets across sections,
proportionality, the What-not-to-include list) fill the content inside that
structure. Add a section the template lacks only when the diff clearly
warrants it.
