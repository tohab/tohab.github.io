"""Shared HTML components for tutor chapters, hub cards, and PDF pages."""

from __future__ import annotations

from html import escape

from tutor_src.lib.markup import render_inline, slug_note

ICONS = {
    "tip": '<svg width="14" height="14" viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="7" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M8 4.2v4.2" stroke="currentColor" stroke-width="1.6"/><circle cx="8" cy="11.3" r="0.8" fill="currentColor"/></svg>',
    "sax_trap": '<svg width="14" height="14" viewBox="0 0 16 16" aria-hidden="true"><path d="M8 1.6 14.4 13H1.6Z" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M8 6v3.2" stroke="currentColor" stroke-width="1.5"/><circle cx="8" cy="11.2" r="0.7" fill="currentColor"/></svg>',
    "trap": '<svg width="14" height="14" viewBox="0 0 16 16" aria-hidden="true"><path d="M8 1.6 14.4 13H1.6Z" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M8 6v3.2" stroke="currentColor" stroke-width="1.5"/><circle cx="8" cy="11.2" r="0.7" fill="currentColor"/></svg>',
    "check": '<svg width="14" height="14" viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="7" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M4.6 8.2 7 10.5 11.5 5.6" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>',
    "try_this": '<svg width="14" height="14" viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8c2-4 8-4 10 0-2 4-8 4-10 0Z" fill="none" stroke="currentColor" stroke-width="1.5"/><circle cx="8" cy="8" r="1.6" fill="currentColor"/></svg>',
    "shelf": '<svg width="14" height="14" viewBox="0 0 16 16" aria-hidden="true"><path d="M2.5 3.5h11v9h-11z" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M2.5 6.5h11M6 3.5v9" stroke="currentColor" stroke-width="1.4"/></svg>',
}

LABELS = {
    "tip": "Tip",
    "sax_trap": "Saxophonist trap",
    "trap": "Saxophonist trap",
    "check": "Seal / intonation check",
    "try_this": "Try this",
    "shelf": "Play-by-ear shelf",
}


def chapter_opener(chapter: dict) -> str:
    chips = []
    if chapter.get("range"):
        chips.append(f'<span class="chip">Range {escape(chapter["range"])}</span>')
    if chapter.get("workout"):
        chips.append(f'<span class="chip amber">Est. workout {escape(chapter["workout"])}</span>')
    if chapter.get("focus"):
        chips.append(f'<span class="chip slate">Focus {escape(chapter["focus"])}</span>')
    kicker = escape(chapter.get("kicker") or f"Chapter {chapter['number']}")
    lead = render_inline(chapter.get("lead") or chapter.get("summary") or "")
    number = f"{int(chapter['number']):02d}"
    return f"""
    <header class="hero" id="top">
      <div class="hero-num" aria-hidden="true">{number}</div>
      <span class="kicker">{kicker}</span>
      <h1 class="chapter-title">{escape(chapter["title"])}</h1>
      <p class="lead">{lead}</p>
      <div class="meta-row">{''.join(chips)}</div>
    </header>
    """


def section_nav(sections: list[tuple[str, str]]) -> str:
    if not sections:
        return ""
    links = "".join(f'<a href="#{escape(sid)}">{escape(label)}</a>' for sid, label in sections)
    return f'<nav class="section-nav" aria-label="Chapter sections">{links}</nav>'


def callout(kind: str, body: str | list[str], title: str | None = None) -> str:
    label = title or LABELS.get(kind, kind.replace("_", " "))
    icon = ICONS.get(kind, ICONS["tip"])
    if isinstance(body, list):
        inner = "<ul>" + "".join(f"<li>{render_inline(item)}</li>" for item in body) + "</ul>"
    else:
        inner = "".join(f"<p>{render_inline(p)}</p>" for p in str(body).split("\n\n") if p.strip())
    return f"""
    <aside class="callout {escape(kind)}">
      <div class="callout-label">{icon}<span>{escape(label)}</span></div>
      {inner}
    </aside>
    """


def pull_quote(text: str) -> str:
    return f'<blockquote class="pull-quote">{render_inline(text)}</blockquote>'


def practice_card(practice: dict) -> str:
    items = "".join(
        f'<label class="check-row"><input type="checkbox"> <span>{render_inline(item)}</span></label>'
        for item in practice.get("items", [])
    )
    ladder = "".join(f"<span>{escape(step)}</span>" for step in practice.get("tempos", []))
    ladder_html = f'<div class="tempo-ladder">{ladder}</div>' if ladder else ""
    note = f'<p class="note">{render_inline(practice["note"])}</p>' if practice.get("note") else ""
    return f"""
    <section class="practice" id="practice">
      <h2>{escape(practice.get("title") or "Practice workout")}</h2>
      {ladder_html}
      {items}
      {note}
    </section>
    """


def exit_check(items: list[str]) -> str:
    rows = "".join(
        f'<label class="check-row"><input type="checkbox"> <span>{render_inline(item)}</span></label>'
        for item in items
    )
    return f"""
    <section class="exit-check" id="exit-check">
      <h2>Exit check</h2>
      {rows}
    </section>
    """


def metronome_bar(meta: dict, slug: str) -> str:
    if not meta or not meta.get("enabled"):
        return ""
    bpm = int(meta["bpm"])
    beats = int(meta.get("beats") or 4)
    dots = "".join(
        f'<span class="metro-dot" data-beat="{i}" aria-hidden="true"></span>' for i in range(beats)
    )
    subdivision = int(meta.get("subdivision") or 1)
    feel = escape(meta.get("feel") or "")
    pattern = escape(meta.get("pattern") or "")
    meter = escape(meta.get("meter") or "")
    return f"""
    <div class="metronome" data-metronome
         data-slug="{escape(slug)}"
         data-bpm="{bpm}"
         data-beats="{beats}"
         data-meter="{meter}"
         data-subdivision="{subdivision}"
         data-dot-step="{int(meta.get("dot_step") or 1)}"
         data-feel="{feel}"
         data-pattern="{pattern}"
         role="group"
         aria-label="Metronome for {escape(slug)}, {bpm} BPM, {meter}">
      <button type="button" class="metro-play" aria-pressed="false" aria-label="Play metronome">Play</button>
      <button type="button" class="metro-minus" aria-label="Decrease tempo">−</button>
      <span class="metro-bpm" aria-live="polite">{bpm}</span>
      <button type="button" class="metro-plus" aria-label="Increase tempo">+</button>
      <span class="metro-dots" aria-hidden="true">{dots}</span>
      <button type="button" class="metro-sub" data-sub="1" aria-pressed="{"true" if subdivision == 1 else "false"}" aria-label="Subdivision 1×">1×</button>
      <button type="button" class="metro-sub" data-sub="2" aria-pressed="{"true" if subdivision == 2 else "false"}" aria-label="Subdivision 2×">2×</button>
      <button type="button" class="metro-sub" data-sub="3" aria-pressed="{"true" if subdivision == 3 else "false"}" aria-label="Subdivision 3×">3×</button>
    </div>
    """


def score_block(src: str, title: str, notes: str = "", metronome: dict | None = None, slug: str = "", for_pdf: bool = False) -> str:
    caption = f'<p class="note">{render_inline(notes)}</p>' if notes else ""
    metro = "" if for_pdf else metronome_bar(metronome or {}, slug)
    return f"""
    <div class="score-wrap">
      <h3>{escape(title)}</h3>
      {caption}
      {metro}
      <p class="score-hint">scroll →</p>
      <div class="score"><img src="{escape(src)}" alt="{escape(title)} in treble clef"></div>
    </div>
    """


def fingering_cards(cards: list[dict], asset_prefix: str) -> str:
    bits = []
    for card in cards:
        note = card["note"]
        src = card.get("src") or f"{asset_prefix}/fingerings/{slug_note(note)}.svg"
        caption = f'<div class="caption-badge">{escape(card["caption"])}</div>' if card.get("caption") else ""
        bits.append(
            f"""<div class="mini-card">
              <img src="{escape(src)}" alt="Fingering for {escape(note)}">
              <div><strong>{escape(note)}</strong></div>
              <div class="code">{escape(card.get("pattern", ""))}</div>
              {caption}
            </div>"""
        )
    return f'<div class="mini-cards">{"".join(bits)}</div>'


def chapter_nav(book: dict, index: int, *, prefix: str) -> str:
    chapters = book["chapters"]
    if index > 0:
        prev = chapters[index - 1]
        prev_html = (
            f'<a href="{prefix}{escape(prev["id"])}/"><span class="dir">Previous</span>'
            f'Chapter {prev["number"]} · {escape(prev["title"])}</a>'
        )
    else:
        prev_html = f'<a href="{prefix}"><span class="dir">Previous</span>Book contents</a>'
    if index + 1 < len(chapters):
        nxt = chapters[index + 1]
        next_html = (
            f'<a href="{prefix}{escape(nxt["id"])}/"><span class="dir">Next</span>'
            f'Chapter {nxt["number"]} · {escape(nxt["title"])}</a>'
        )
    else:
        next_html = '<span><span class="dir">Next</span>Chapters 4–8 are planned on the book roadmap.</span>'
    return f'<nav class="chapter-nav" aria-label="Chapter">{prev_html}{next_html}</nav>'
