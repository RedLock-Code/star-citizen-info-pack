"""Central in-game markup tags loaded from rules/style.json."""

from __future__ import annotations

from typing import Any

DEFAULT_STYLE = {
    "blue_open": "<EM4>",
    "blue_close": "</EM4>",
    "underline_open": "<EM3>",
    "underline_close": "</EM3>",
    "warning_open": "<EM2>",
    "warning_close": "</EM2>",
    "em1_open": "<EM1>",
    "em1_close": "</EM1>",
    "em5_open": "<EM5>",
    "em5_close": "</EM5>",
}


def resolve_style(style: dict[str, Any] | None) -> dict[str, str]:
    merged = dict(DEFAULT_STYLE)
    if style:
        for key, value in style.items():
            if isinstance(value, str):
                merged[key] = value
    return merged


def style_from_rules(rules: dict[str, Any] | None) -> dict[str, str]:
    if not rules:
        return resolve_style(None)
    if "_style" in rules:
        return resolve_style(rules.get("_style"))
    return resolve_style(rules)


def wrap(text: str, open_tag: str, close_tag: str) -> str:
    if text.startswith(open_tag) and text.endswith(close_tag):
        return text
    return f"{open_tag}{text}{close_tag}"


def blue(text: str, style: dict[str, str]) -> str:
    return wrap(text, style["blue_open"], style["blue_close"])


def underline(text: str, style: dict[str, str]) -> str:
    return wrap(text, style["underline_open"], style["underline_close"])


def warning(text: str, style: dict[str, str]) -> str:
    return wrap(text, style["warning_open"], style["warning_close"])
