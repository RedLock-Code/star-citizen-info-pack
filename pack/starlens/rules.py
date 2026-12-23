"""Load modular JSON rule files from rules/."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


RULE_FILES = (
    "contracts.json",
    "components.json",
    "weapons.json",
    "missiles.json",
    "fps.json",
    "mining.json",
    "consumables.json",
    "journal.json",
    "protect.json",
    "style.json",
)


def _strip_json_comments(text: str) -> str:
    lines: list[str] = []
    for raw in text.splitlines():
        stripped = raw.lstrip()
        if stripped.startswith("//"):
            continue
        lines.append(raw)
    return "\n".join(lines)


def load_json(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    data = json.loads(_strip_json_comments(text))
    if not isinstance(data, dict):
        raise ValueError(f"Rule file must be a JSON object: {path}")
    return data


def load_rules(rules_dir: Path) -> dict[str, dict[str, Any]]:
    loaded: dict[str, dict[str, Any]] = {}
    for name in RULE_FILES:
        path = rules_dir / name
        if not path.exists():
            raise FileNotFoundError(f"Missing rule file: {path}")
        loaded[name.removesuffix(".json")] = load_json(path)
    return loaded
