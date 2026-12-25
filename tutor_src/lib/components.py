"""Shared HTML components for tutor chapters, hub cards, and PDF pages."""

from __future__ import annotations

from html import escape

from tutor_src.lib.flow import render_flow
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
        focus = chapter["focus"]
        if isinstance(focus, list):
            focus = focus[0] if focus else ""
        if focus:
            chips.append(f'<span class="chip slate">Focus {escape(str(focus))}</span>')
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
        inner = render_flow(str(body)) or "".join(
            f"<p>{render_inline(p)}</p>" for p in str(body).split("\n\n") if p.strip()
        )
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
    minutes = (
        f'<p class="note">{escape(str(practice["minutes"]))} min</p>' if practice.get("minutes") else ""
    )
    note = f'<p class="note">{render_inline(practice["note"])}</p>' if practice.get("note") else ""
    extra = f"\n      {minutes}" if minutes else ""
    return f"""
    <section class="practice" id="practice">
      <h2>{escape(practice.get("title") or "Practice workout")}</h2>{extra}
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


def score_block(
    src: str,
    title: str,
    notes: str = "",
    metronome: dict | None = None,
    slug: str = "",
    for_pdf: bool = False,
    clef: str = "treble",
) -> str:
    caption = f'<p class="note">{render_inline(notes)}</p>' if notes else ""
    metro = "" if for_pdf else metronome_bar(metronome or {}, slug)
    clef_label = "percussion staff" if clef == "percussion" else "treble clef"
    return f"""
    {metro}
    <div class="score-wrap">
      <h3>{escape(title)}</h3>
      {caption}
      <p class="score-hint">scroll →</p>
      <div class="score"><img src="{escape(src)}" alt="{escape(title)} in {clef_label}"></div>
    </div>
    """


def tubs_block(block: dict) -> str:
    pulses = int(block.get("pulses") or 0)
    beat_every = _beat_stride(pulses)
    rows_html = []
    for row in block.get("rows") or []:
        cells = []
        for index, cell in enumerate(row.get("cells") or [], start=1):
            classes = ["tubs-cell"]
            if row.get("header"):
                classes.append("tubs-pulse")
                if beat_every and (index - 1) % beat_every == 0:
                    classes.append("is-beat")
            elif cell not in {".", ""}:
                classes.append("is-hit")
            tag = "th" if row.get("header") else "td"
            cells.append(f'<{tag} class="{" ".join(classes)}">{escape(cell)}</{tag}>')
        label_class = "tubs-label tubs-pulse-label" if row.get("header") else "tubs-label"
        label_tag = "th" if row.get("header") else "th"
        rows_html.append(
            f'<tr><{label_tag} class="{label_class}">{escape(row.get("label") or "")}</{label_tag}>'
            f'{"".join(cells)}</tr>'
        )
    caption = f'<p class="note">{render_inline(block["caption"])}</p>' if block.get("caption") else ""
    pulses_attr = f' data-pulses="{pulses}"' if pulses else ""
    return f"""
    <figure class="tubs"{pulses_attr}>
      <figcaption class="tubs-title">{escape(block.get("title") or "TUBS grid")}</figcaption>
      <p class="score-hint">scroll →</p>
      <div class="tubs-scroll">
        <table class="tubs-grid">{"".join(rows_html)}</table>
      </div>
      {caption}
    </figure>
    """


def listen_block(block: dict) -> str:
    cards = []
    for item in block.get("items") or []:
        why = f'<p><strong>Why:</strong> {render_inline(item.get("why") or "")}</p>' if item.get("why") else ""
        do = f'<p><strong>Do:</strong> {render_inline(item.get("do") or "")}</p>' if item.get("do") else ""
        cards.append(
            f"""<article class="listen-item">
              <h3><a href="{escape(item["url"])}" target="_blank" rel="noopener">{escape(item["title"])}</a></h3>
              <p class="listen-channel">{escape(item.get("channel") or "")}</p>
              {why}{do}
            </article>"""
        )
    notes = "".join(f'<p class="note">{render_inline(note)}</p>' for note in block.get("notes") or [])
    return f"""
    <aside class="listen">
      <div class="callout-label"><span>{escape(block.get("title") or "Listening")}</span></div>
      <div class="listen-list">{"".join(cards)}</div>
      {notes}
    </aside>
    """


def markdown_list(items: list[str], *, ordered: bool = False) -> str:
    tag = "ol" if ordered else "ul"
    inner = "".join(f"<li>{render_inline(item)}</li>" for item in items)
    return f'<{tag} class="prose-list">{inner}</{tag}>'


def markdown_table(headers: list[str], rows: list[list[str]]) -> str:
    head = "".join(f"<th>{render_inline(cell)}</th>" for cell in headers)
    body = []
    for row in rows:
        body.append("<tr>" + "".join(f"<td>{render_inline(cell)}</td>" for cell in row) + "</tr>")
    return (
        '<div class="table-scroll"><table class="prose-table"><thead><tr>'
        + head
        + "</tr></thead><tbody>"
        + "".join(body)
        + "</tbody></table></div>"
    )


def _beat_stride(pulses: int) -> int:
    if pulses in {12, 24}:
        return 3
    if pulses in {16, 32, 48}:
        return 4
    if pulses == 6:
        return 2
    if pulses and pulses % 4 == 0:
        return 4
    if pulses and pulses % 3 == 0:
        return 3
    return 1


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
        if book.get("planned"):
            next_html = '<span><span class="dir">Next</span>Chapters 4–8 are planned on the book roadmap.</span>'
        else:
            next_html = f'<a href="{prefix}"><span class="dir">Next</span>Book contents</a>'
    return f'<nav class="chapter-nav" aria-label="Chapter">{prev_html}{next_html}</nav>'


def warning_callout(block: dict) -> str:
    title = block.get("title") or "Safety warning"
    return f"""
    <aside class="callout warning" role="alert">
      <div class="callout-label"><span>{escape(title)}</span></div>
      {render_flow(block.get("text") or "")}
    </aside>
    """


def challenge_card(block: dict) -> str:
    title = block.get("title") or "Challenge"
    minutes = f'<span class="chip amber">{escape(str(block["minutes"]))} min</span>' if block.get("minutes") else ""
    return f"""
    <section class="challenge-card">
      <div class="callout-label"><span>Challenge</span></div>
      <h2>{escape(title)}</h2>
      <div class="meta-row">{minutes}</div>
      {render_flow(block.get("text") or "")}
    </section>
    """


def listen_card(block: dict) -> str:
    title = block.get("title") or "Listen"
    return f"""
    <section class="listen-card">
      <div class="callout-label"><span>{escape(title)}</span></div>
      {render_flow(block.get("text") or "")}
    </section>
    """


def breath_card(block: dict, *, for_pdf: bool = False) -> str:
    title = block.get("title") or "Breath pacer"
    attrs = block.get("attrs") or {}
    pattern = str(block.get("pattern") or attrs.get("pattern") or "natural")
    phases = str(block.get("phases") or attrs.get("phases") or "")
    duration = str(block.get("duration_min") or attrs.get("duration_min") or "")
    cycles = str(block.get("cycles") or attrs.get("cycles") or "")
    mode = str(block.get("mode") or attrs.get("mode") or "")
    meta_bits = [f"Pattern {pattern}"]
    if duration:
        meta_bits.append(f"{duration} min")
    if cycles:
        meta_bits.append(f"{cycles} cycles")
    if block.get("rounds") or attrs.get("rounds"):
        meta_bits.append(f"{block.get('rounds') or attrs.get('rounds')} rounds")
    if block.get("breaths_per_min") or attrs.get("breaths_per_min"):
        meta_bits.append(f"{block.get('breaths_per_min') or attrs.get('breaths_per_min')} breaths/min")
    chips = "".join(f'<span class="chip">{escape(bit)}</span>' for bit in meta_bits)
    body = render_flow(block.get("text") or "")
    static = f"""
      <div class="breath-static">
        <p><strong>{escape(title)}</strong></p>
        <p>{escape(" · ".join(meta_bits))}</p>
        {body}
        <p class="breath-stop">Stop if you feel dizzy, faint, or unwell. Sit or lie down. This is a practice aid, not medical care.</p>
      </div>
    """
    if for_pdf:
        return f'<section class="breath-card is-print">{static}</section>'
    data = " ".join(
        [
            f'data-pattern="{escape(pattern, quote=True)}"',
            f'data-phases="{escape(phases, quote=True)}"',
            f'data-duration-min="{escape(duration, quote=True)}"',
            f'data-cycles="{escape(cycles, quote=True)}"',
            f'data-mode="{escape(mode, quote=True)}"',
        ]
    )
    return f"""
    <section class="breath-card" data-breath-pacer {data}>
      <div class="callout-label"><span>Breath pacer</span></div>
      <h2>{escape(title)}</h2>
      <div class="meta-row">{chips}</div>
      {body}
      <div class="breath-interactive">
        <div class="breath-visual" aria-hidden="true">
          <svg class="breath-orb" data-breath-orb viewBox="0 0 120 120" width="120" height="120" role="img" aria-label="Breath orb">
            <circle cx="60" cy="60" r="36" fill="none" stroke="currentColor" stroke-width="3"></circle>
          </svg>
          <svg class="breath-wave" data-breath-wave viewBox="0 0 160 36" width="160" height="36" role="img" aria-label="Breath waveform">
            <polyline fill="none" stroke="currentColor" stroke-width="2" points="0,18 20,18 40,8 60,28 80,18 100,18 120,10 140,26 160,18"></polyline>
          </svg>
          <div class="breath-ring" data-breath-ring></div>
          <div class="breath-bar-track"><div class="breath-bar" data-breath-bar></div></div>
        </div>
        <div class="breath-readout">
          <p class="breath-phase" data-breath-phase>Ready</p>
          <p class="breath-count" data-breath-count></p>
          <p class="breath-cycles">Cycles <span data-breath-cycles>0</span></p>
          <p class="breath-timer">Elapsed <span data-breath-timer>0:00</span></p>
        </div>
        <div class="breath-controls">
          <button type="button" class="btn" data-breath-start>Start</button>
          <button type="button" class="btn secondary" data-breath-pause hidden>Pause</button>
          <button type="button" class="btn secondary" data-breath-reset>Reset</button>
          <label class="breath-chime"><input type="checkbox" data-breath-chime> Chime on phase change</label>
        </div>
      </div>
      <p class="breath-stop">Stop if you feel dizzy, faint, or unwell. Sit or lie down, and return to natural breathing.</p>
      {static}
    </section>
    """
