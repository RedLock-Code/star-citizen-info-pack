"""Missile seeker tags."""

from __future__ import annotations

import re
from typing import Any

from starlens.ini import IniDocument

TAG_RE = re.compile(r"\s+\[(?:EM|IR|CS)\]$")
SEEKER_TAGS = {"EM": "[EM]", "IR": "[IR]", "CS": "[CS]"}


def apply_missiles(doc: IniDocument, rules: dict[str, Any]) -> list[str]:
    changed: list[str] = []
    for entry in rules.get("missiles", []):
        key = entry.get("key")
        seeker = str(entry.get("seeker", "")).upper()
        if not key or seeker not in SEEKER_TAGS:
            continue
        current = doc.get(key)
        if current is None:
            continue
        base = TAG_RE.sub("", current).rstrip()
        updated = f"{base}  {SEEKER_TAGS[seeker]}"
        if updated != current and doc.set_value(key, updated):
            changed.append(key)
    return changed
