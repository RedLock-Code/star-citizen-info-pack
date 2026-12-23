"""Mobiglas contract titles, blueprints, reputation, hauling, threats, and warnings."""

from __future__ import annotations

import re
from typing import Any

from starlens.ini import IniDocument
from starlens.modules.common import append_block, mark_changed, module_style, prepend_warning_tags
from starlens.style import blue, underline, warning


WARNING_LABELS = {
    "pyro": "[Pyro]",
    "crimestat": "[CS Risk]",
    "cs": "[CS Risk]",
    "unmonitored": "[Unmonitored]",
}

CHAIN_RE = re.compile(r"\s*\[Chain (?:#\d+|\d+/\d+)\]")


def _blueprint_block(entry: dict[str, Any], style: dict[str, str]) -> str:
    lines = [blue("BLUEPRINTS", style)]
    if entry.get("shared"):
        lines.append(
            warning(
                "Shared contract text. A blueprint drop is possible, not guaranteed.",
                style,
            )
        )
    rank = entry.get("rank")
    if rank:
        lines.append(f"Rank: {rank}")
    for item in entry.get("pool", []):
        lines.append(f"• {item}")
    return "\\n".join(lines)


def _reputation_line(entry: dict[str, Any], style: dict[str, str]) -> str:
    amount = entry.get("amount")
    faction = entry.get("faction", "Faction")
    sign = "+" if isinstance(amount, int) and amount >= 0 else ""
    return blue(f"{sign}{amount} REP · {faction}", style)


def _threat_block(entry: dict[str, Any], style: dict[str, str]) -> str:
    ships = entry.get("hostileShips")
    ace = entry.get("acePilotChance")
    cooldown = entry.get("cooldownMinutes")
    parts: list[str] = []
    threat_bits: list[str] = []
    if ships is not None:
        noun = "ship" if ships == 1 else "ships"
        threat_bits.append(f"{ships} {noun}")
    if ace is not None:
        threat_bits.append(f"Ace {ace}%")
    if threat_bits:
        parts.append(blue("THREAT", style) + "  " + " · ".join(threat_bits))
    if cooldown is not None:
        parts.append(blue("COOLDOWN", style) + f"  {cooldown} min")
    return "\\n".join(parts)


def _haul_title(entry: dict[str, Any], original: str, style: dict[str, str]) -> str:
    from_token = entry.get("fromToken", "~mission(Location)")
    to_token = entry.get("toToken", "~mission(Destination)")
    route = f"{from_token} → {to_token}"
    if entry.get("direct"):
        title = f"{underline('Direct', style)}  {route}"
    else:
        label = entry.get("label", "Haul")
        title = f"{label}  {route}"
    extras = []
    start = 0
    while True:
        idx = original.find("~mission(", start)
        if idx < 0:
            break
        end = original.find(")", idx)
        token = original[idx:] if end < 0 else original[idx : end + 1]
        if token not in title and token not in extras:
            extras.append(token)
        start = idx + 1 if end < 0 else end + 1
    if extras:
        title = title + "  " + " ".join(extras)
    return title


def warning_tags(entry: dict[str, Any]) -> list[str]:
    tags: list[str] = []
    for flag in entry.get("flags", []):
        label = WARNING_LABELS.get(str(flag).lower())
        if label and label not in tags:
            tags.append(label)
    return tags


def format_title_badge(
    style: dict[str, str],
    *,
    rep: Any = None,
    blueprint: bool = False,
    shared: bool = False,
    unofficial: bool = False,
) -> str | None:
    bp_token = "BP*" if shared else "BP"
    paint = warning if unofficial else blue
    if rep is not None and blueprint:
        return paint(f"[{rep} Rep + {bp_token}]", style)
    if rep is not None:
        return paint(f"[{rep} Rep]", style)
    if blueprint:
        return paint(f"[{bp_token}]", style)
    return None


def format_chain_tag(step: Any, total: Any = None) -> str | None:
    if step is None:
        return None
    if total is not None:
        return f"[Chain {step}/{total}]"
    return f"[Chain #{step}]"


def _unwrap(text: str, open_tag: str, close_tag: str) -> str:
    if text.startswith(open_tag) and text.endswith(close_tag):
        return text[len(open_tag) : -len(close_tag)]
    return text


def _strip_leading_warning_tags(text: str, style: dict[str, str]) -> str:
    labels = "|".join(re.escape(label) for label in WARNING_LABELS.values())
    pattern = re.compile(
        rf"^{re.escape(style['warning_open'])}(?:{labels}){re.escape(style['warning_close'])}\s*"
    )
    while True:
        updated = pattern.sub("", text, count=1)
        if updated == text:
            return text
        text = updated


def strip_title_markup(title: str, style: dict[str, str]) -> str:
    text = title
    badge_body = r"\[(?:\d+\s+Rep(?:\s+\+\s+BP\*?)?|BP\*?)\]"
    for open_key, close_key in (("blue_open", "blue_close"), ("warning_open", "warning_close")):
        badge_re = re.compile(
            rf"\s*{re.escape(style[open_key])}{badge_body}{re.escape(style[close_key])}\s*$"
        )
        text = badge_re.sub("", text).rstrip()
    text = CHAIN_RE.sub("", text).rstrip()
    text = _strip_leading_warning_tags(text, style)
    direct_prefix = f"{style['underline_open']}Direct{style['underline_close']}  "
    if text.startswith(direct_prefix):
        rest = text[len(direct_prefix) :]
        rest = _unwrap(rest, style["blue_open"], style["blue_close"])
        rest = _unwrap(rest, style["warning_open"], style["warning_close"])
        return direct_prefix + rest.strip()
    text = _unwrap(text, style["blue_open"], style["blue_close"])
    text = _unwrap(text, style["warning_open"], style["warning_close"])
    return text.strip()


def wrap_title_name(name: str, style: dict[str, str], unofficial: bool) -> str:
    paint = warning if unofficial else blue
    direct_prefix = f"{style['underline_open']}Direct{style['underline_close']}  "
    if name.startswith(direct_prefix):
        rest = name[len(direct_prefix) :]
        return direct_prefix + paint(rest, style)
    return paint(name, style)


def compose_title(
    name: str,
    style: dict[str, str],
    *,
    unofficial: bool = False,
    chain_step: Any = None,
    chain_total: Any = None,
    badge: str | None = None,
) -> str:
    parts = [wrap_title_name(name, style, unofficial)]
    chain = format_chain_tag(chain_step, chain_total)
    if chain:
        parts.append(chain)
    if badge:
        parts.append(badge)
    return " ".join(parts)


def _title_annotations(rules: dict[str, Any]) -> dict[str, dict[str, Any]]:
    notes: dict[str, dict[str, Any]] = {}
    for entry in rules.get("blueprints", []):
        for key in entry.get("titleKeys", []):
            slot = notes.setdefault(key, {})
            slot["blueprint"] = True
            slot["shared"] = bool(entry.get("shared"))
    for entry in rules.get("reputation", []):
        for key in entry.get("titleKeys", []):
            slot = notes.setdefault(key, {})
            slot["rep"] = entry.get("amount")
    for entry in rules.get("titles", []):
        for key in entry.get("titleKeys", []) or ([entry["key"]] if entry.get("key") else []):
            slot = notes.setdefault(key, {})
            if entry.get("unofficial"):
                slot["unofficial"] = True
            if entry.get("chain_step") is not None:
                slot["chain_step"] = entry.get("chain_step")
            if entry.get("chain_total") is not None:
                slot["chain_total"] = entry.get("chain_total")
    for entry in rules.get("warnings", []):
        for key in entry.get("titleKeys", []):
            notes.setdefault(key, {})
    for entry in rules.get("haulingTitles", []):
        if entry.get("key"):
            notes.setdefault(entry["key"], {})
    return notes


def apply_contracts(doc: IniDocument, rules: dict[str, Any]) -> list[str]:
    changed: list[str] = []
    style = module_style(rules)

    for entry in rules.get("haulingTitles", []):
        key = entry.get("key")
        if not key:
            continue
        current = doc.get(key)
        if current is None:
            continue
        updated = _haul_title(entry, current, style)
        if updated != current and doc.set_value(key, updated):
            mark_changed(changed, key)

    for entry in rules.get("blueprints", []):
        block = _blueprint_block(entry, style)
        for key in entry.get("descKeys", []):
            current = doc.get(key)
            if current is None:
                continue
            updated = append_block(current, block)
            if updated != current and doc.set_value(key, updated):
                mark_changed(changed, key)

    for key, meta in _title_annotations(rules).items():
        current = doc.get(key)
        if current is None:
            continue
        badge = format_title_badge(
            style,
            rep=meta.get("rep"),
            blueprint=bool(meta.get("blueprint")),
            shared=bool(meta.get("shared")),
            unofficial=bool(meta.get("unofficial")),
        )
        name = strip_title_markup(current, style)
        updated = compose_title(
            name,
            style,
            unofficial=bool(meta.get("unofficial")),
            chain_step=meta.get("chain_step"),
            chain_total=meta.get("chain_total"),
            badge=badge,
        )
        if updated != current and doc.set_value(key, updated):
            mark_changed(changed, key)

    for entry in rules.get("warnings", []):
        tags = warning_tags(entry)
        if not tags:
            continue
        for key in entry.get("titleKeys", []) + entry.get("descKeys", []):
            current = doc.get(key)
            if current is None:
                continue
            updated = prepend_warning_tags(current, tags, style)
            if updated != current and doc.set_value(key, updated):
                mark_changed(changed, key)

    for entry in rules.get("reputation", []):
        line = _reputation_line(entry, style)
        for key in entry.get("descKeys", []):
            current = doc.get(key)
            if current is None:
                continue
            updated = append_block(current, line)
            if updated != current and doc.set_value(key, updated):
                mark_changed(changed, key)

    for entry in rules.get("threats", []):
        block = _threat_block(entry, style)
        if not block:
            continue
        for key in entry.get("descKeys", []):
            current = doc.get(key)
            if current is None:
                continue
            updated = append_block(current, block)
            if updated != current and doc.set_value(key, updated):
                mark_changed(changed, key)

    return changed
