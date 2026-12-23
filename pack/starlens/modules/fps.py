"""FPS magazines, armor, backpacks, illegal goods, and MultiTool attachments."""

from __future__ import annotations

import re
from typing import Any

from starlens.ini import IniDocument

MAG_TAG_RE = re.compile(r"\s+\[[A-Z0-9][A-Z0-9\-]*\]$")
ARMOR_TAG_RE = re.compile(r"\s+\[[LMH]\s+·\s+\d+k\]$")
ILLEGAL_PREFIX = "[!] "


def apply_fps(doc: IniDocument, rules: dict[str, Any]) -> list[str]:
    changed: list[str] = []

    for entry in rules.get("magazines", []):
        key = entry.get("key")
        weapon = entry.get("weapon")
        if not key or not weapon:
            continue
        current = doc.get(key)
        if current is None:
            continue
        base = MAG_TAG_RE.sub("", current).rstrip()
        updated = f"{base}  [{weapon}]"
        if updated != current and doc.set_value(key, updated):
            changed.append(key)

    for entry in rules.get("armor", []) + rules.get("backpacks", []):
        key = entry.get("key")
        weight = entry.get("weight")
        capacity = entry.get("capacity")
        if not key or not weight or capacity is None:
            continue
        current = doc.get(key)
        if current is None:
            continue
        base = ARMOR_TAG_RE.sub("", current).rstrip()
        updated = f"{base}  [{weight} · {capacity}k]"
        if updated != current and doc.set_value(key, updated):
            changed.append(key)

    for key in rules.get("illegal", []):
        current = doc.get(key)
        if current is None:
            continue
        if current.startswith(ILLEGAL_PREFIX):
            continue
        updated = ILLEGAL_PREFIX + current
        if doc.set_value(key, updated):
            changed.append(key)

    for entry in rules.get("multitool", []):
        key = entry.get("key")
        name = entry.get("name")
        if not key or not name:
            continue
        current = doc.get(key)
        if current is None:
            continue
        if current != name and doc.set_value(key, name):
            changed.append(key)

    return changed
