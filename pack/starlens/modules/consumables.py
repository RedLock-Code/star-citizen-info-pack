"""Food, drink, and medpen quick-effect summaries."""

from __future__ import annotations

from typing import Any

from starlens.ini import IniDocument
from starlens.modules.common import append_em4_line, mark_changed, module_style
from starlens.style import blue, resolve_style


def format_consumable_effect(entry: dict[str, Any], style: dict[str, str] | None = None) -> str | None:
    bits: list[str] = []
    if entry.get("hunger") is not None:
        bits.append(f"Hunger {entry['hunger']}")
    if entry.get("hydration") is not None:
        bits.append(f"Hydration {entry['hydration']}")
    if entry.get("treats"):
        bits.append(f"Treats {entry['treats']}")
    if entry.get("effect"):
        bits.append(str(entry["effect"]))
    if not bits:
        return None
    return blue(" · ".join(bits), style or resolve_style(None))


def apply_consumables(doc: IniDocument, rules: dict[str, Any]) -> list[str]:
    changed: list[str] = []
    style = module_style(rules)
    for entry in rules.get("items", []):
        desc_key = entry.get("descKey") or entry.get("key")
        strip = format_consumable_effect(entry, style)
        if not desc_key or not strip:
            continue
        current = doc.get(desc_key)
        if current is None:
            continue
        updated = append_em4_line(current, strip, style)
        if updated != current and doc.set_value(desc_key, updated):
            mark_changed(changed, desc_key)
    return changed
