# Tutor author guide

Write books as Markdown. Do not edit CSS, themes, or Python.

## Where files live

```
tutor_src/content/<book>/
  book.yaml
  chapters/01-….md
  data/                 optional subject data, e.g. fingerings
```

Published pages go to `/etc/tutor/`. Old `/tutor/` URLs redirect there.

## Chapter frontmatter

Every chapter starts with YAML:

```yaml
---
id: chapter-1
number: 1
title: Left Hand Reset, Sealing & G4–D5
kicker: LEFT HAND · G4–D5
range: G4–D5
range_low: G4
range_high: D5
workout: 25–30 min
focus: seal, B4 cross-fingering
lead: One sentence the chapter opens with.
sections:
  - id: transfer
    label: Transfer
---
```

Use `## Heading {#transfer}` so the section nav can jump to that id.

## Markdown

- Paragraphs are plain text.
- `**bold**` for emphasis.
- `[[G4 · 12345----]]` for a note pill.
- Nine-character fingering codes such as `12345----` become fingering chips.

Raw HTML and `style=` are rejected.

## Directives

```markdown
:::tip
A practical shortcut.
:::

:::trap
A habit from the previous instrument that backfires here.
:::

:::check
Play G4 and listen for a leak.
:::

:::try_this
Hold the note against a drone.
:::

:::shelf title="Play-by-ear shelf"
Heads that stay off the page.
:::

:::pull_quote
Pads used to forgive you. Skin does not.
:::

:::cards
- G4 | LH home
- A4 | keep 1 down
- B4 | cross | from=Bb4
:::

:::fingering note=D5 caption="thumb off"
:::

:::score slug=ch2-neighbors title="Low neighbors"
Same landing every time.

```abc
X:1
T:Low Neighbors
M:4/4
L:1/8
Q:1/4=69
K:C
C D E F|
```
:::

:::practice title="25–30 minute workout"
tempos: ♩=66 | ♩=80 | ♩=96
- 6 min — long tones
note: Stop while the seal is still honest.
:::

:::exit_check
- G4 speaks without a leak
:::
```

Unknown `:::` names are rejected. A new subject can register its own directive (`:::tubs`, `:::board`, `:::script`) in a tiny plugin without changing the theme.

Rhythm books can register:

```markdown
:::tubs title="Standard bell" pulses=12
```text
Pulse:     1  2  3  4  5  6  7  8  9 10 11 12
Bell:      X  .  X  .  X  X  .  X  .  X  .  X
```
Caption under the grid.
:::

:::notation title="Standard bell" meter=12/8
```abc
X:1
T:Standard bell
M:12/8
L:1/8
Q:3/8=80
K:C clef=perc
V:1 name="Bell"
czc zcc zcz czc |]
```
Count: `1 . . 2 . . 3 . . 4 . .`
:::

:::listen title="Verified videos"
- **"Title as YouTube reports it"** · channel: **Channel** · https://www.youtube.com/watch?v=example
  - Why: why this clip is here.
  - Do: what to try while it plays.
:::
```

Course plugins may also register:

```markdown
:::warning
A safety gate that stays visible.
:::

:::challenge title="Optional stretch" minutes=10
A practice challenge.
:::

:::breath title="Box breathing" pattern="4-4-4-4" duration_min=4 cycles=15
Inhale 4 · hold 4 · exhale 4 · hold 4.
:::
```

## Metronome

A score with ABC `Q:` gets a metronome automatically.

- `metronome=false` hides it on a reading excerpt.
- `bpm=72`, `meter=3/4`, and `subdivision=1|2|3` override the ABC.
- `feel=` and `pattern=` are stored for later polyrhythm clicks.

No metronome appears on prose, fingering charts, or untimed blocks.

## New chapter or book

```bash
python3 tutor_src/build.py --new-chapter xaphoon
python3 tutor_src/build.py --new-subject african-polyrhythms
python3 tutor_src/build.py
python3 -m tutor_src.validators
```

`--new-subject` writes `book.yaml` and a starter `.md` chapter. Rebuild publishes `/etc/tutor/<book>/`.
