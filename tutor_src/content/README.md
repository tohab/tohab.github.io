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

On screen the breath pacer keeps the same `data-breath-*` hooks and adds an SVG orb (`data-breath-orb`), a waveform (`data-breath-wave`), a cycle counter (`data-breath-cycles`), an optional chime checkbox (`data-breath-chime`), and the existing pause/reset controls. Safety text stays visible. Print PDFs still show the static breath card only.

## Interactive widgets and callouts

Unknown attributes are rejected. Print PDFs show a static fallback: no buttons, sliders, or checkboxes. Raw HTML and `style=` remain rejected.

General (every book):

```markdown
:::takeaway title="Takeaway"
Keep hole 1 down for A4. The fingering is `1234-----`.
:::

:::compare title="Register" left="Low" right="Upper"
- Hole 1 closed | Hole 1 open as the vent
- Quieter air | A little more mouthpiece
:::
```

- `:::takeaway` — optional `title=` (default `Takeaway`). Body required.
- `:::compare` — optional `title=`, `left=` / `right=` (defaults `A` / `B`). Body rows: `- left text | right text`. At least one row.

Xaphoon plugin:

```markdown
:::finger_explorer title="Fingering explorer" note=G4 register=all audio=true
Verified Standard C fingerings.
:::

:::register_visual title="Register and airflow"
Hole 1 is the register vent in the upper octave.
:::

:::drone title="Drone trainer" root=G4 bpm=72
Hold G4 against the drone.
:::
```

- `:::finger_explorer` — `title=` default `Fingering explorer`, `note=` default `G4`, `register=` `all|low|upper` default `all`, `audio=` `true|false` default `true`. Body optional caption. Fingerings come from the verified chart (`A4` = `1234-----`, `B4` = `12-45----`).
- `:::register_visual` — `title=` default `Register and airflow`. Body optional.
- `:::drone` — `title=` default `Drone trainer`, `root=` default `G4`, optional `bpm=`.

Polyrhythms plugin (static `:::tubs` is unchanged):

````markdown
:::tubs_player title="Bell player" pulses=12 bpm=80
```text
Pulse:     1  2  3  4  5  6  7  8  9 10 11 12
Bell:      X  .  X  .  X  X  .  X  .  X  .  X
```
:::

:::pulse_clock title="Pulse clock" pulses=12 bpm=80 pattern="X . X . X X . X . X . X"
:::

:::cross_rhythm title="Three against two" ratio=3:2 bpm=72
Clap 3 in the time of 2.
:::
````

- `:::tubs_player` — same fenced ```text grid as `:::tubs`. `title=`, `pulses=`, `bpm=` default `80`.
- `:::pulse_clock` — `title=`, `pulses=` `12` or `16` default `12`, `bpm=` default `80`, `pattern=` or a pattern in the body. `.` is a rest; any other token or `X`/`O`/`F` is a hit.
- `:::cross_rhythm` — `title=`, `ratio=` `3:2|4:3|2:3|3:4` default `3:2`, `bpm=` default `72`.

Meditation plugin:

```markdown
:::breath_compare title="Breathing-rate explorer" practice=box
:::

:::posture title="Posture checkpoints"
Sit so the breath can move without gripping.
:::

:::session_builder title="Session builder" core=10 deeper=25
- Natural breath | 4 | core
- Longer sit | 15 | deeper
:::

:::safety_guide title="Safety check"
Answer honestly. This is education, not a diagnosis.
:::
```

- `:::breath_compare` — `title=` default `Breathing-rate explorer`, `practice=` default `box`. Optional body rows: `- id | Label | pattern | seconds`. Empty body ships cyclic sighing, box, coherence, resonance, and ujjayi.
- `:::posture` — `title=` default `Posture checkpoints`. Built-in checkpoints: seat, pelvis, spine, shoulders, chin, jaw, hands. Body optional intro.
- `:::session_builder` — `title=`, `core=` default `10`, `deeper=` default `25`. Body rows: `- Label | minutes | core` or `- Label | minutes | deeper`.
- `:::safety_guide` — `title=` default `Safety check`. Body optional intro. Built-in questions cover dizziness, crisis, pregnancy, cardiovascular risk, water plus retention, and unsupervised intense hyperventilation. Outcomes are solo-safe, a gentle home alternative, or stop and call or text 988. Educational, not a diagnosis. Safety copy stays visible.

A compiler preview of every widget lives at `/etc/tutor/widgets/`.

## Method-book voice

Write in a **tight, mildly quirky John Green voice**: dry understatement, specific nerdy observations, no padded or stock metaphors, no throat-clearing. Keep word count at or under the original. Pair that with **Gary Provost sentence variety**: short punchy 3–6 word beats beside longer crisp lines. Bold the clear key takeaways (`:::takeaway`, bold lead-ins, scannable callouts).

Do not change verified pedagogy, facts, safety gates, citations, or fingerings to chase a new voice. Existing chapters stay as published until a later revision asks for that work.

Gold-standard examples (trim as needed; do not pad):

**Xaphoon, Chapter 6**

On paper, a chromatic scale looks orderly. On a Xaphoon, it is mildly unhinged: a half-hole, a pinky-plus-lip negotiation, two cross-fingerings, a thumb lift, and a hole-1 lift, all pretending to be cousins. No new fingerings here. Just **evenness**. Six different finger problems, one exact clock.

**Meditation, Chapter 1**

Unsupervised, most adults breathe 12 to 20 times a minute. Oxygen in, carbon dioxide out. Easy to assume CO₂ is just exhaust you're politely returning to the houseplants. It isn't. **Carbon dioxide sets the pace.** Its level in your blood triggers your urge to breathe, tweaks your blood pH, and adjusts the width of blood vessels in your brain.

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

## Word-count ratchet

Each Tutor chapter, plus Meditation `safety.md` and `roadmap.md`, has a committed
word-count ceiling in `scripts/tutor_word_ratchets.json`. `scripts/check_site.rb`
fails if a chapter grows past that ceiling or if a new chapter is missing from
the file.

Counts strip YAML front matter and then count whitespace-separated tokens. To
expand a chapter on purpose, recount it, raise that file's integer, and commit
the baseline with the chapter. See `docs/build-validation.md`.
