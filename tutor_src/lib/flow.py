"""Render a small Markdown subset used in chapter bodies and directive cards."""

from __future__ import annotations

from html import escape

from tutor_src.engine.parser import parse_chapter_text
from tutor_src.lib.markup import render_inline

FRONTMATTER = """---
id: fragment
number: 1
title: Fragment
kicker: FRAGMENT
range: n/a
range_low: n/a
range_high: n/a
workout: n/a
focus: n/a
lead: Fragment
sections: []
---
"""


def render_flow(text: str) -> str:
    """Turn Markdown prose, lists, and tables into HTML."""
    body = (text or "").strip()
    if not body:
        return ""
    chapter = parse_chapter_text(FRONTMATTER + body + "\n", path="fragment.md")
    return "".join(render_flow_block(block) for block in chapter.get("blocks") or [])


def render_flow_block(block: dict) -> str:
    kind = block.get("type")
    if kind == "prose":
        return f"<p>{render_inline(block['text'])}</p>"
    if kind == "h2":
        sid = f' id="{escape(block["id"])}"' if block.get("id") else ""
        return f"<h2{sid}>{render_inline(block['text'])}</h2>"
    if kind == "h3":
        return f"<h3>{render_inline(block['text'])}</h3>"
    if kind in {"ul", "ol"}:
        return render_list(block)
    if kind == "table":
        return render_table(block)
    return f"<p>{render_inline(str(block.get('text') or ''))}</p>"


def render_list(block: dict) -> str:
    tag = "ol" if block.get("type") == "ol" else "ul"
    items = []
    for item in block.get("items") or []:
        inner = render_inline(item.get("text") or "")
        children = item.get("children") or []
        if children:
            child_tag = "ol" if item.get("child_ordered") else "ul"
            nested = "".join(
                f"<li>{render_inline(child.get('text') or '')}</li>" for child in children
            )
            inner += f"<{child_tag}>{nested}</{child_tag}>"
        items.append(f"<li>{inner}</li>")
    return f"<{tag}>{''.join(items)}</{tag}>"


def render_table(block: dict) -> str:
    header = "".join(f"<th>{render_inline(cell)}</th>" for cell in block.get("header") or [])
    rows = []
    for row in block.get("rows") or []:
        cells = "".join(f"<td>{render_inline(cell)}</td>" for cell in row)
        rows.append(f"<tr>{cells}</tr>")
    return (
        '<div class="table-wrap"><table class="course-table">'
        f"<thead><tr>{header}</tr></thead><tbody>{''.join(rows)}</tbody>"
        "</table></div>"
    )
