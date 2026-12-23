"""Ship weapon size tags plus DPS / velocity description lines."""

from __future__ import annotations

import re
from typing import Any

from starlens.ini import IniDocument
from starlens.modules.common import append_em4_line, mark_changed, module_style
from starlens.style import blue, resolve_style

TAG_RE = re.compile(r"\s+S\d+\s+·\s+(?:Laser|Ballistic|Distortion|Plasma|Neutron|Tachyon)$")


def format_weapon_stats(entry: dict[str, Any], style: dict[str, str] | None = None) -> str | None:
    bits: list[str] = []
    if entry.get("dps") is not None:
        bits.append(f"DPS {entry['dps']}")
    if entry.get("damage"):
        bits.append(str(entry["damage"]))
    if entry.get("velocity") is not None:
        bits.append(f"{entry['velocity']} m/s")
    if not bits:
        return None
    return blue(" · ".join(bits), style or resolve_style(None))


def apply_weapons(doc: IniDocument, rules: dict[str, Any]) -> list[str]:
    changed: list[str] = []
    style = module_style(rules)
    for entry in rules.get("weapons", []):
        key = entry.get("key")
        if key:
            current = doc.get(key)
            if current is not None:
                base = TAG_RE.sub("", current).rstrip()
                updated = f"{base}  S{entry['size']} · {entry['damage']}"
                if updated != current and doc.set_value(key, updated):
                    mark_changed(changed, key)

        desc_key = entry.get("descKey")
        strip = format_weapon_stats(entry, style)
        if desc_key and strip:
            current = doc.get(desc_key)
            if current is not None:
                updated = append_em4_line(current, strip, style)
                if updated != current and doc.set_value(desc_key, updated):
                    mark_changed(changed, desc_key)
    return changed
