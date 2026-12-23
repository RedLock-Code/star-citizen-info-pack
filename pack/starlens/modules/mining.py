"""Ore names, mining HUD strings, and laser/module/gadget modifiers."""

from __future__ import annotations

import re
from typing import Any

from starlens.ini import IniDocument
from starlens.modules.common import append_em4_line, mark_changed, module_style
from starlens.style import blue, resolve_style

RAW_PREFIX_RE = re.compile(r"^Raw\s+(.+)$", re.IGNORECASE)
RAW_SUFFIX_RE = re.compile(r"\s*\(Raw\)$", re.IGNORECASE)


def normalize_raw_name(value: str) -> str:
    match = RAW_PREFIX_RE.match(value.strip())
    if match:
        return f"{match.group(1).strip()} (Raw)"
    return value


def format_modifier_strip(entry: dict[str, Any], style: dict[str, str] | None = None) -> str | None:
    bits: list[str] = []
    if entry.get("power") is not None:
        bits.append(f"Power {entry['power']}")
    if entry.get("instability") is not None:
        bits.append(f"Instability {entry['instability']}")
    if entry.get("resistance") is not None:
        bits.append(f"Resistance {entry['resistance']}")
    if not bits:
        return None
    return blue(" · ".join(bits), style or resolve_style(None))


def apply_mining(doc: IniDocument, rules: dict[str, Any]) -> list[str]:
    changed: list[str] = []
    style = module_style(rules)
    short_names: dict[str, str] = rules.get("shortNames", {})

    for key in rules.get("ores", []):
        current = doc.get(key)
        if current is None:
            continue
        updated = normalize_raw_name(current)
        bare = RAW_SUFFIX_RE.sub("", updated).strip()
        suffix = (
            " (Raw)"
            if RAW_SUFFIX_RE.search(updated) or RAW_PREFIX_RE.match(current.strip())
            else ""
        )
        if bare in short_names:
            updated = short_names[bare] + suffix
        elif updated in short_names:
            updated = short_names[updated]
        if updated != current and doc.set_value(key, updated):
            mark_changed(changed, key)

    for key, short in rules.get("hud", {}).items():
        current = doc.get(key)
        if current is None:
            continue
        if current != short and doc.set_value(key, short):
            mark_changed(changed, key)

    for entry in rules.get("gear", []):
        desc_key = entry.get("descKey")
        strip = format_modifier_strip(entry, style)
        if not desc_key or not strip:
            continue
        current = doc.get(desc_key)
        if current is None:
            continue
        updated = append_em4_line(current, strip, style)
        if updated != current and doc.set_value(desc_key, updated):
            mark_changed(changed, desc_key)

    return changed
