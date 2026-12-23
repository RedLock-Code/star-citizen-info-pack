"""Mobiglas Journal cheat sheets, including A–Z Where to Mine."""

from __future__ import annotations

from typing import Any

from starlens.ini import IniDocument
from starlens.modules.common import module_style
from starlens.style import blue


def format_where_to_mine(ores: list[dict[str, Any]], style: dict[str, str] | None = None) -> list[str]:
    from starlens.style import resolve_style

    tags = style or resolve_style(None)
    lines = [blue("WHERE TO MINE", tags)]
    ordered = sorted(ores, key=lambda item: str(item.get("name", "")).lower())
    for ore in ordered:
        name = ore.get("name", "")
        rarity = ore.get("rarity", "")
        locations = ore.get("locations", [])
        loc_text = ", ".join(str(loc) for loc in locations)
        rarity_tag = f" [{rarity}]" if rarity else ""
        suffix = f" — {loc_text}" if loc_text else ""
        lines.append(f"{blue(name, tags)}{rarity_tag}{suffix}")
    return lines


def format_journal_body(entry: dict[str, Any], style: dict[str, str] | None = None) -> str:
    from starlens.style import resolve_style

    tags = style or resolve_style(None)
    blocks: list[str] = []
    ores = entry.get("whereToMine")
    if ores:
        blocks.append("\\n".join(format_where_to_mine(ores, tags)))
    for section in entry.get("sections", []):
        header = section.get("header", "")
        lines = [blue(header, tags)] if header else []
        for item in section.get("lines", []):
            lines.append(str(item))
        blocks.append("\\n".join(lines))
    return "\\n\\n".join(blocks)


def apply_journal(doc: IniDocument, rules: dict[str, Any]) -> list[str]:
    changed: list[str] = []
    style = module_style(rules)
    for entry in rules.get("entries", []):
        title_key = entry.get("titleKey")
        body_key = entry.get("bodyKey")
        title = entry.get("title")
        if title_key and title:
            current = doc.get(title_key)
            if current is not None and current != title and doc.set_value(title_key, title):
                changed.append(title_key)
        if body_key:
            current = doc.get(body_key)
            if current is None:
                continue
            body = format_journal_body(entry, style)
            if current != body and doc.set_value(body_key, body):
                changed.append(body_key)
    return changed
