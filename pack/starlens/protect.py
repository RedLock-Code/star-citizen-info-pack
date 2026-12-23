"""Refuse ship-name and other protected localization keys."""

from __future__ import annotations

from typing import Any

from starlens.ini import IniDocument


def is_protected(key: str, rules: dict[str, Any]) -> bool:
    exact = set(rules.get("keys", []))
    if key in exact:
        return True
    for prefix in rules.get("prefixes", []):
        if key.startswith(prefix):
            return True
    return False


def collect_protected_changes(
    before: IniDocument, after: IniDocument, rules: dict[str, Any]
) -> list[str]:
    blocked: list[str] = []
    before_map = {line.key: line.value for line in before.entries()}
    for line in after.entries():
        if line.key is None:
            continue
        if not is_protected(line.key, rules):
            continue
        if before_map.get(line.key) != line.value:
            blocked.append(line.key)
    return blocked
