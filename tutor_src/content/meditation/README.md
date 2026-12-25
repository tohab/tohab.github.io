---
id: meditation
title: "Meditation & Breathwork: A Practical Course"
kicker: "Eight levels · about 70% breathwork, 30% meditation"
subtitle: "Classical pranayama, modern breathwork, and holotropic theory, with mindfulness, compassion and open awareness"
student: "Rohan Prasad (experienced meditator, mainly interested in breathing practices)"
session_minutes: "10 min core daily + optional 20-30 min deeper sit"
status: first-edition-draft
version: 0.1
chapters:
  - file: chapter-1.md
    number: 1
    title: "Meet Your Breath: Awareness Before Control"
  - file: chapter-2.md
    number: 2
    title: "Downshifting: Box Breathing, the Physiological Sigh, and the Long Exhale"
  - file: chapter-3.md
    number: 3
    title: "Classical Calm: Ujjayi and Nadi Shodhana"
  - file: chapter-4.md
    number: 4
    title: "Resonance: Coherence Breathing and the Body Scan"
  - file: chapter-5.md
    number: 5
    title: "Activation: Kapalabhati and Bhastrika"
  - file: chapter-6.md
    number: 6
    title: "The Wim Hof Method, Safely"
  - file: chapter-7.md
    number: 7
    title: "Holotropic and Transformational Breathwork: Theory, Safety, and Solo Alternatives"
  - file: chapter-8.md
    number: 8
    title: "Retention, Compassion, and Open Awareness: Building Your Practice"
roadmap: roadmap.md
safety: safety.md
---

# Meditation & Breathwork: A Practical Course

Eight levels from fundamentals to advanced practice. About **70% breathwork** and **30% complementary meditation**: mindfulness of breathing and body scan, loving-kindness, and open monitoring with gentle inquiry. Every chapter has a **10-minute core practice**, an **optional deeper sit** of 20-30 minutes, one or two **challenges**, **articles**, **videos**, and a **TED or TEDx talk**.

Start with [safety.md](safety.md).

## Chapters

1. [Meet Your Breath: Awareness Before Control](chapter-1.md): natural breath, belly and rib breathing, mindfulness of breathing.
2. [Downshifting: Box Breathing, the Physiological Sigh, and the Long Exhale](chapter-2.md): box breathing, cyclic sighing, the Stanford 2023 trial.
3. [Classical Calm: Ujjayi and Nadi Shodhana](chapter-3.md): ocean breath, alternate nostril breathing, Vishnu mudra.
4. [Resonance: Coherence Breathing and the Body Scan](chapter-4.md): about 6 breaths per minute, personal pace, body scan.
5. [Activation: Kapalabhati and Bhastrika](chapter-5.md): skull-shining and bellows breath, with a safety gate.
6. [The Wim Hof Method, Safely](chapter-6.md): cyclic hyperventilation with retention, water and fainting warnings.
7. [Holotropic and Transformational Breathwork: Theory, Safety, and Solo Alternatives](chapter-7.md): Grof history, mechanisms, gentle connected breathing, when to find a facilitator.
8. [Retention, Compassion, and Open Awareness: Building Your Practice](chapter-8.md): gated kumbhaka, metta, open monitoring and inquiry, personal plan.

See [roadmap.md](roadmap.md) for the progression and weekly pacing.

## How each chapter is built

- **Frontmatter:** the shared Tutor keys (id, number, title, kicker, range, range_low, range_high, workout, focus, lead, sections), plus practice_family, tradition, core_minutes, deeper_minutes, intensity, safety_gate, status. Here "range" describes the breathing pace or pattern.
- **Body:** Markdown headings, paragraphs, lists, tables and inline marks. No HTML or CSS.
- **Directives:** tip, trap, listen and practice (as in the polyrhythms book), plus proposed warning (safety gates), challenge (optional deeper exercises) and breath (declarative breath-pacer marker). Directives are not nested.
- **Evidence check:** each chapter ends by separating well-supported findings, preliminary or mixed evidence, and traditional claims.

## Breath-pacer marker

Each breath block opens with a line of the form: three colons, then breath, then key=value attributes a future visual pacer can read.

- pattern: for example "4-4-4-4", "5-5", "inhale-top-up-inhale-long-exhale", "natural".
- phases: ordered phase names, such as inhale,hold_in,exhale,hold_out.
- duration_min, cycles, rounds, breaths_per_min, rate, rest_s, mode, depth.

Until a pacer exists, the block renders as a short text description of the pattern.

## Decoupling contract

Aligned with /workspace/tutor/decoupled-compiler-spec.md, option (a): Markdown + YAML frontmatter + ::: directives. Content carries meaning only. The engine maps directives to output classes, and themes style those classes.

Proposed new registered directives for the compiler: warning, challenge, breath. If the compiler does not yet register them, it should render them as callouts (warning like a caution box, challenge like practice, breath like a practice card) rather than fail.

Intended publication path: rohanprasad.org/etc/tutor/meditation/ (Tutor listed under the site's etc. menu).

## Validation

/workspace/tutor/meditation-tools/validate.py checks frontmatter, directives, required sections and leftover draft markers, and verifies every link: article and TED URLs by HTTP status, and every YouTube URL by oEmbed, matching the title and channel written in the Markdown.
