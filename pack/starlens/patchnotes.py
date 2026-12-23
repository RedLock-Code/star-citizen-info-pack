"""Concise patch-diff notes for the manifest and Windows installer."""

from __future__ import annotations

from typing import Any


def blueprint_snapshot(rules: dict[str, Any]) -> list[dict[str, Any]]:
    snapshot: list[dict[str, Any]] = []
    for entry in rules.get("blueprints", []):
        snapshot.append(
            {
                "titleKeys": list(entry.get("titleKeys", [])),
                "shared": bool(entry.get("shared")),
                "rank": entry.get("rank"),
                "pool": list(entry.get("pool", [])),
            }
        )
    return snapshot


def _blueprint_id(entry: dict[str, Any]) -> str:
    keys = entry.get("titleKeys") or []
    return ",".join(keys) if keys else "unknown"


def diff_blueprints(
    current: list[dict[str, Any]], previous: list[dict[str, Any]] | None
) -> dict[str, list[str]]:
    if not previous:
        return {
            "added": [_blueprint_id(item) for item in current],
            "updated": [],
            "removed": [],
        }
    prev_map = {_blueprint_id(item): item for item in previous}
    curr_map = {_blueprint_id(item): item for item in current}
    added = [key for key in curr_map if key not in prev_map]
    removed = [key for key in prev_map if key not in curr_map]
    updated = [
        key
        for key, item in curr_map.items()
        if key in prev_map and prev_map[key] != item
    ]
    return {"added": added, "updated": updated, "removed": removed}


def build_whats_new(
    *,
    rules: dict[str, Any],
    counts: dict[str, int],
    previous_manifest: dict[str, Any] | None = None,
) -> dict[str, Any]:
    current_bps = blueprint_snapshot(rules.get("contracts", {}))
    previous_bps = None
    if previous_manifest:
        previous_bps = previous_manifest.get("blueprints")
        if previous_bps is None:
            previous_bps = (previous_manifest.get("whatsNew") or {}).get("blueprints")
    bp_diff = diff_blueprints(current_bps, previous_bps)

    lines: list[str] = []
    if previous_manifest:
        prev_version = previous_manifest.get("version", "previous")
        lines.append(f"Compared with pack {prev_version}.")
    else:
        lines.append("First pack notes for this build.")

    if bp_diff["added"]:
        lines.append("Added blueprints: " + ", ".join(bp_diff["added"]))
    if bp_diff["updated"]:
        lines.append("Updated blueprints: " + ", ".join(bp_diff["updated"]))
    if bp_diff["removed"]:
        lines.append("Removed blueprints: " + ", ".join(bp_diff["removed"]))
    if not any(bp_diff.values()):
        lines.append("Blueprint list unchanged.")

    contract_count = counts.get("contracts", 0)
    lines.append(f"Changed contracts: {contract_count} strings")

    for category, count in counts.items():
        lines.append(f"{category}: {count} strings")

    total = sum(counts.values())
    summary = (
        f"{total} in-game strings updated"
        f" · {contract_count} contract strings"
        f" · {len(current_bps)} blueprint contracts"
    )
    return {
        "summary": summary,
        "lines": lines,
        "blueprints": current_bps,
        "blueprintDiff": bp_diff,
        "categoryCounts": counts,
        "contractsChanged": contract_count,
    }


def render_release_notes(whats_new: dict[str, Any], version: str, sc_build: str) -> str:
    lines = [
        f"# Star Citizen Info Pack {version}",
        "",
        f"Star Citizen build: {sc_build}",
        "",
        whats_new.get("summary", ""),
        "",
        "## What's new in this patch",
        "",
    ]
    for item in whats_new.get("lines", []):
        lines.append(f"- {item}")
    lines.append("")
    return "\n".join(lines)
