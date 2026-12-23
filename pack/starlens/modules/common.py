"""Shared helpers for localization modules."""

from __future__ import annotations

import re
from typing import Any

from starlens.ini import IniDocument, extract_mission_tokens
from starlens.style import blue, style_from_rules, warning


def append_block(value: str, block: str) -> str:
    if block in value:
        return value
    if value.endswith("\\n"):
        return value + "\\n" + block
    return value + "\\n\\n" + block


def append_em4_line(value: str, line: str, style: dict[str, str] | None = None) -> str:
    tags = style_from_rules({"_style": style} if style else None)
    open_tag = tags["blue_open"]
    close_tag = tags["blue_close"]
    tagged = line if line.startswith(open_tag) else blue(line, tags)
    if tagged in value:
        return value
    pattern = re.compile(
        rf"(?:\\n)*{re.escape(open_tag)}.*?{re.escape(close_tag)}\s*$"
    )
    stripped = pattern.sub("", value).rstrip()
    if stripped.endswith("\\n"):
        return stripped + "\\n" + tagged
    return stripped + "\\n\\n" + tagged


def prepend_badge(value: str, badge: str) -> str:
    prefix = f"{badge} "
    if value.startswith(prefix) or value.startswith(badge):
        return value
    return prefix + value


def prepend_warning_tags(
    value: str, tags: list[str], style: dict[str, str] | None = None
) -> str:
    resolved = style_from_rules({"_style": style} if style else None)
    prefix: list[str] = []
    for tag in tags:
        marked = (
            tag
            if tag.startswith(resolved["warning_open"])
            else warning(tag, resolved)
        )
        if marked in value or marked in prefix:
            continue
        prefix.append(marked)
    if not prefix:
        return value
    return " ".join(prefix) + " " + value


def tokens_preserved(before: str, after: str) -> bool:
    return extract_mission_tokens(before) == extract_mission_tokens(after) or set(
        extract_mission_tokens(before)
    ).issubset(set(extract_mission_tokens(after)))


def apply_key_map(doc: IniDocument, mapping: dict[str, str], category: str) -> list[str]:
    changed: list[str] = []
    for key, new_value in mapping.items():
        current = doc.get(key)
        if current is None:
            continue
        if current != new_value and doc.set_value(key, new_value):
            changed.append(key)
    return changed


def missing_keys(doc: IniDocument, keys: list[str]) -> list[str]:
    present = set(doc.keys())
    return [key for key in keys if key not in present]


def mark_changed(changed: list[str], key: str) -> None:
    if key not in changed:
        changed.append(key)


def module_style(rules: dict[str, Any]) -> dict[str, str]:
    return style_from_rules(rules)
