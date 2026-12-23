"""Ship component name tags and 1-line description stat strips."""

from __future__ import annotations

import re
from typing import Any

from starlens.ini import IniDocument
from starlens.modules.common import append_em4_line, mark_changed, module_style
from starlens.style import blue, resolve_style

TAG_RE = re.compile(
    r"\s+S\d+\s+·\s+(?:Mil|Civ|Ind|Stl|Cmp)-[A-D](?:\s+·\s+\S+)?$"
)


def format_component_tag(entry: dict[str, Any]) -> str:
    size = entry["size"]
    klass = entry["class"]
    grade = entry["grade"]
    tag = f"S{size} · {klass}-{grade}"
    code = entry.get("code")
    if code:
        tag = f"{tag} · {code}"
    return tag


def format_stat_strip(entry: dict[str, Any], style: dict[str, str] | None = None) -> str | None:
    stats = entry.get("stats") or {}
    kind = str(entry.get("kind", "")).lower()
    if not stats and not kind:
        return None

    bits: list[str] = []
    if kind == "shield" or "hp" in stats or "regen" in stats:
        if "hp" in stats:
            bits.append(f"HP {stats['hp']}")
        if "regen" in stats:
            bits.append(f"Regen {stats['regen']}/s")
    elif kind in {"quantum", "qdrv"} or "speed" in stats or "rangeClass" in stats:
        if "speed" in stats:
            bits.append(f"Speed {stats['speed']}")
        if "rangeClass" in stats:
            bits.append(str(stats["rangeClass"]))
    elif kind in {"power", "powr"} or "output" in stats:
        if "output" in stats:
            bits.append(f"Output {stats['output']}")
    elif kind in {"cooler", "cool"} or "cooling" in stats:
        if "cooling" in stats:
            bits.append(f"Cooling {stats['cooling']}")
    elif kind in {"radar", "jump"}:
        if "range" in stats:
            bits.append(f"Range {stats['range']}")
        if "cooldown" in stats:
            bits.append(f"Cooldown {stats['cooldown']}")

    if not bits:
        return None
    return blue(" · ".join(bits), style or resolve_style(None))


def apply_components(doc: IniDocument, rules: dict[str, Any]) -> list[str]:
    changed: list[str] = []
    style = module_style(rules)
    for entry in rules.get("components", []):
        key = entry.get("key")
        if key:
            current = doc.get(key)
            if current is not None:
                base = TAG_RE.sub("", current).rstrip()
                updated = f"{base}  {format_component_tag(entry)}"
                if updated != current and doc.set_value(key, updated):
                    mark_changed(changed, key)

        desc_key = entry.get("descKey")
        strip = format_stat_strip(entry, style)
        if desc_key and strip:
            current = doc.get(desc_key)
            if current is not None:
                updated = append_em4_line(current, strip, style)
                if updated != current and doc.set_value(desc_key, updated):
                    mark_changed(changed, desc_key)
    return changed
