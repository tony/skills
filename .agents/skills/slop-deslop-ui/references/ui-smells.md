# LLM UI smells

Adapted from birep's public-domain gist
[LLM UI Smells & How to Avoid Them](https://gist.github.com/birep/bb865b2799d3f86d55fde62d7911afbb).

## Contents

- The motivation test
- Smells
  - Eyebrows and tactical furniture
  - Context leakage
  - Pulsing badges and fake telemetry
  - Purple and aurora monoculture
  - Fingernail cards and card inception
  - Emoji decoration
  - Performative copy
  - The tasteful-AI over-correction
- Search signals

## The motivation test

Every animation, gradient, border, badge, and line of copy does one of
three jobs: it shows users where they are, shows what state something
is in, or points to the next action. An element that does none is
unmotivated: cut it, or replace it with the plain version.

"It looked too plain without it" is not a motivation, and neither is
"modern software looks like this". If a choice only announces that its
maker knew how to make it, delete it.

## Smells

Each smell lists what to look for, the fix, and when to keep the
element. Read a keep guard before flagging; a guarded element goes in
the report's `Kept` section with the state or hierarchy it carries.

### Eyebrows and tactical furniture

Look for a small uppercase, letter-spaced, often monospace label above
a heading or card: `01 — OVERVIEW`, `// SYSTEM STATUS: OPTIMAL`,
`MODULE 02 | ACTIVE`.

Fix: delete it. The heading already names the section.

Keep monospace for code, terminal output, IDs, serial numbers, and
tabular figures, and a step number in a real ordered flow ("Step 2 of
3" in a checkout).

### Context leakage

Look for copy that explains the stack, the architecture, or the brief
instead of the user's task:

- The build: "Built with Hugo. Written from Neovim."
- The architecture, on a tool where it decides nothing for the user:
  "All files processed locally in your browser for privacy."
- The client brief: "One campus. One app."
- The prompt, in code: "Real services, no mocks" in a test name.
- The server's state instead of the person's: "Your upload is in the
  queue", "Not processed yet".
- A data-model field turned into a label: `relation: known` becomes
  "Save 3 contacts as known people".

Compare each string against the brief: the ticket, the PR description,
the commit messages, and the request that produced the UI. A phrase
that restates an implementation instruction is leakage.

Fix: rewrite the string around what the user sees and can do
("Uploading 2 of 5", "Save 3 contacts"), or delete it.

Keep a statement the user acts on: a privacy note on a public tool that
handles sensitive files, an offline notice, an error that names the
failing service when the user can do something about it.

### Pulsing badges and fake telemetry

Look for `LIVE`, `ACTIVE`, `SYNCED`, `VERIFIED`, or `SYSTEM READY` pills
on static or always-true state, pulsing or pinging dots, and a
`Verified` badge on the product's own logo.

Fix: delete badges for normal, permanent state. A badge marks an
exceptional or changing state (`Disconnected`, `Error`, `Syncing (3
left)`), and it animates only while a background process runs.

Keep a badge rendered from a value that changes
(`{status === "syncing" && …}`) and an animation bound to in-flight
work. Read the condition that renders the element before judging it.

### Purple and aurora monoculture

Look for the template-default indigo and violet (`#6366f1`, `#8b5cf6`,
`indigo-500`, `violet-600`), 135° diagonal gradients, large blurred
background blobs, and glassmorphism (`backdrop-blur`).

Fix: high-contrast neutrals plus one deliberate accent, and a flat
color wherever a gradient adds nothing.

Keep a color the project defines as its brand (a design token, a brand
guide, the logo), a gradient that encodes data (a heatmap, a progress
scale), and blur behind a modal that must stand apart from the page.

### Fingernail cards and card inception

Look for a tab or pill sticking out of a card's top edge, a card inside
a card, every block wrapped in `rounded-xl border p-4 shadow-sm`, and a
`repeat(auto-fit, minmax(280px, 1fr))` grid of identical cards.

Fix: separate content with spacing, divider rules, and type scale. Make
the primary workspace large and asymmetric; keep secondary details
compact.

Keep a card for an item the user acts on as a unit: a kanban ticket, a
product tile that links, a draggable widget. Flag the nesting, not the
outer card.

### Emoji decoration

Look for emoji leading headings, nav links, buttons, and bullets:
`🚀 Fast performance`, `✨ Smart workflows`, `💡 Pro tip`.

Fix: remove them from controls and headings. Where a control needs an
icon, use the project's icon set at one weight, and only where the
icon adds meaning.

Keep emoji that are user content (reactions, messages) or the product's
subject (an emoji picker), and status glyphs such as ✓ and ⚠ that carry
state.

### Performative copy

Look for:

- Inflated verbs and adjectives: elevate, supercharge, unleash,
  streamline, empower, unlock, transform; seamless, intuitive,
  cutting-edge, next-generation.
- Formulas: "It's not just a dashboard — it's your command center."
- A stack of slogans on a utility screen: a login page with three
  taglines above "Sign in to pick up where you left off."
- A hint that repeats its button: `[Add a reference]` above "Add a
  reference to something whose value you know, then type its value."
- A disabled button labeled with an instruction: `[Select items to
  import]`.
- A performing greeting: "Welcome back, Alex! Ready to unleash today's
  potential?"

Fix: literal copy that names the task. "Supercharge your team's
velocity with next-generation issue tracking" becomes "Assign bugs,
track progress, and ship updates"; the greeting becomes the page's
name, such as "Open tasks". A button names its action (`Add a known
value`) with no sentence explaining it. A disabled button keeps its
action label, and the screen shows why the action is unavailable.

Keep literal, specific benefit claims on a landing page; cut only the
inflation around them.

### The tasteful-AI over-correction

Look for the counter-trend applied by default: cream or oatmeal paper
(`#FBF9F5`), an editorial serif (Fraunces, Playfair, Cormorant) paired
with JetBrains Mono, terracotta, clay, or sage accents, and `//` on
technical headings.

Fix: match the visual language to the domain and medium. An inventory
tracker is not an apothecary catalogue.

Keep the style when the domain or the brand asks for it: a publisher, a
journal, a bakery.

## Search signals

Run each command from the project root over the files in scope,
replacing `<paths>` with them. A hit is a candidate, not a finding:
read it in context and apply the motivation test and the smell's keep
guard. A file with no hits is not clean, because context leakage, card
nesting, slogan stacks, and button hints rarely match a pattern. Read
the files in scope whole after the searches, and read them instead
when `rg` is not installed.

Eyebrows: uppercase plus letter spacing, and numbered or slashed
labels:

```console
$ rg -n \
    -e 'uppercase[^"]*tracking-|tracking-[^"]*uppercase' \
    -e 'text-transform:\s*uppercase' \
    -e '(^|[>"'"'"'])\s*(//|0[0-9]\s*(//|[—–|-]))' \
    -- <paths>
```

Telemetry: pulse and ping animations, and always-on status words:

```console
$ rg -n \
    -e 'animate-(pulse|ping)' \
    -e '@keyframes\s+(pulse|ping|glow)' \
    -e 'animation:[^;]*(pulse|ping|glow)' \
    -e '\b(LIVE|ACTIVE|ONLINE|SYNCED|VERIFIED|OPERATIONAL|SYSTEM READY)\b' \
    -- <paths>
```

Palette: default purples, diagonal gradients, heavy blur, glass:

```console
$ rg -n -i \
    -e '#(6366f1|8b5cf6|7c3aed|a855f7|4f46e5)\b' \
    -e '\b(indigo|violet|purple)-[4-7]00\b' \
    -e 'bg-gradient-to-|linear-gradient\(\s*135deg' \
    -e 'blur-(2xl|3xl)|blur\(\s*[4-9][0-9]px|blur\(\s*[1-9][0-9]{2}px' \
    -e 'backdrop-(blur|filter)' \
    -- <paths>
```

Cards: bordered rounded containers and auto-fit card grids. Nesting
shows only when you read the matches together:

```console
$ rg -n \
    -e 'minmax\(\s*2[0-9]{2}px' \
    -e 'rounded-(xl|2xl|3xl)\b[^"]*\bborder\b|\bborder\b[^"]*rounded-(xl|2xl|3xl)\b' \
    -- <paths>
```

Emoji: default-emoji-presentation characters only, so ✓ and ⚠ pass:

```console
$ rg -n '\p{Emoji_Presentation}' -- <paths>
```

Copy: inflated words, the not-just formula, and greetings:

```console
$ rg -n -i \
    -e '\b(elevate|supercharge|unleash|streamline|empower|unlock|seamless(ly)?|intuitive|effortless(ly)?|cutting-edge|next-generation|revolutioni[sz]e)\b' \
    -e '\btransform (your|the|how)\b' \
    -e "not just (a|an|the) [^.]*[—–-] it'?s" \
    -e '\bwelcome back\b' \
    -- <paths>
```

Leakage: stack and architecture talk:

```console
$ rg -n -i \
    -e '\b(client-side|in your browser|webassembly|built with|powered by|no mocks|in the queue|not processed)\b' \
    -- <paths>
```

Tasteful-AI: cream paper, editorial serifs, earthy accents:

```console
$ rg -n -i \
    -e '#(fbf9f5|f5f1e8|faf7f2)\b' \
    -e '\b(fraunces|playfair|cormorant|jetbrains mono)\b' \
    -e '\b(terracotta|clay|sage)\b' \
    -e '\bfont-serif\b' \
    -- <paths>
```
