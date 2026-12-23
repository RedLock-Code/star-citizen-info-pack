"""Apply modular rules to a base global.ini and emit a release pack."""

from __future__ import annotations

import json
import zipfile
from copy import deepcopy
from pathlib import Path
from typing import Any

from starlens.branding import PACK_NAME, PACK_SLUG
from starlens.diffreport import write_diff_report
from starlens.ini import IniDocument, extract_mission_tokens, parse_ini_file, write_ini_file
from starlens.manifest import build_manifest, write_manifest
from starlens.modules import MODULE_ORDER
from starlens.patchnotes import build_whats_new, render_release_notes
from starlens.protect import collect_protected_changes
from starlens.rules import load_rules
from starlens.style import resolve_style


USER_CFG = "g_language = english\n"


def clone_document(doc: IniDocument) -> IniDocument:
    return deepcopy(doc)


def collect_rule_keys(category: str, rules: dict[str, Any]) -> list[str]:
    keys: list[str] = []
    if category == "contracts":
        for entry in rules.get("blueprints", []):
            keys.extend(entry.get("titleKeys", []))
            keys.extend(entry.get("descKeys", []))
        for entry in rules.get("reputation", []):
            keys.extend(entry.get("titleKeys", []))
            keys.extend(entry.get("descKeys", []))
        for entry in rules.get("haulingTitles", []):
            if entry.get("key"):
                keys.append(entry["key"])
        for entry in rules.get("threats", []):
            keys.extend(entry.get("descKeys", []))
        for entry in rules.get("warnings", []):
            keys.extend(entry.get("titleKeys", []))
            keys.extend(entry.get("descKeys", []))
        for entry in rules.get("titles", []):
            keys.extend(entry.get("titleKeys", []))
            if entry.get("key"):
                keys.append(entry["key"])
    elif category == "components":
        for item in rules.get("components", []):
            if item.get("key"):
                keys.append(item["key"])
            if item.get("descKey"):
                keys.append(item["descKey"])
    elif category == "weapons":
        for item in rules.get("weapons", []):
            if item.get("key"):
                keys.append(item["key"])
            if item.get("descKey"):
                keys.append(item["descKey"])
    elif category == "missiles":
        keys.extend(item["key"] for item in rules.get("missiles", []) if item.get("key"))
    elif category == "fps":
        keys.extend(item["key"] for item in rules.get("magazines", []) if item.get("key"))
        keys.extend(item["key"] for item in rules.get("armor", []) if item.get("key"))
        keys.extend(item["key"] for item in rules.get("backpacks", []) if item.get("key"))
        keys.extend(rules.get("illegal", []))
        keys.extend(item["key"] for item in rules.get("multitool", []) if item.get("key"))
    elif category == "mining":
        keys.extend(rules.get("ores", []))
        keys.extend(rules.get("hud", {}).keys())
        keys.extend(item["descKey"] for item in rules.get("gear", []) if item.get("descKey"))
    elif category == "consumables":
        for item in rules.get("items", []):
            key = item.get("descKey") or item.get("key")
            if key:
                keys.append(key)
    elif category == "journal":
        for entry in rules.get("entries", []):
            if entry.get("titleKey"):
                keys.append(entry["titleKey"])
            if entry.get("bodyKey"):
                keys.append(entry["bodyKey"])
    seen: set[str] = set()
    unique: list[str] = []
    for key in keys:
        if key not in seen:
            seen.add(key)
            unique.append(key)
    return unique


def assert_tokens_preserved(before: IniDocument, after: IniDocument) -> None:
    before_map = {line.key: line.value or "" for line in before.entries()}
    for line in after.entries():
        if line.key is None:
            continue
        original = before_map.get(line.key)
        if original is None or original == line.value:
            continue
        missing = [
            token
            for token in extract_mission_tokens(original)
            if token not in (line.value or "")
        ]
        if missing:
            raise ValueError(
                f"Mission tokens lost on {line.key}: {', '.join(missing)}"
            )


def apply_all(doc: IniDocument, rules: dict[str, dict[str, Any]]) -> dict[str, list[str]]:
    changes: dict[str, list[str]] = {}
    style = resolve_style(rules.get("style"))
    for category, apply_fn in MODULE_ORDER:
        module_rules = dict(rules[category])
        module_rules["_style"] = style
        changes[category] = apply_fn(doc, module_rules)
    return changes


def package_zip(zip_path: Path, files: dict[str, Path]) -> None:
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for arcname, path in files.items():
            archive.write(path, arcname.replace("\\", "/"))


def load_previous_manifest(path: Path | None) -> dict[str, Any] | None:
    if path is None or not path.exists():
        return None
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    return data if isinstance(data, dict) else None


def build_pack(
    *,
    base_path: Path,
    rules_dir: Path,
    out_dir: Path,
    version: str,
    sc_build: str,
    previous_manifest: Path | None = None,
) -> dict[str, Any]:
    rules = load_rules(rules_dir)
    base_doc = parse_ini_file(base_path)
    working = clone_document(base_doc)
    previous = load_previous_manifest(previous_manifest or (out_dir / "manifest.json"))

    changes = apply_all(working, rules)
    blocked = collect_protected_changes(base_doc, working, rules.get("protect", {}))
    if blocked:
        raise ValueError(
            "Protected keys were modified (ship names stay vanilla): "
            + ", ".join(blocked)
        )
    assert_tokens_preserved(base_doc, working)

    ini_out = out_dir / "data" / "Localization" / "english" / "global.ini"
    write_ini_file(ini_out, working, force_bom=True)

    user_cfg_path = out_dir / "user.cfg"
    user_cfg_path.parent.mkdir(parents=True, exist_ok=True)
    user_cfg_path.write_text(USER_CFG, encoding="utf-8", newline="\n")

    missing: dict[str, list[str]] = {}
    present = set(working.keys())
    for category, _ in MODULE_ORDER:
        missing[category] = [
            key for key in collect_rule_keys(category, rules[category]) if key not in present
        ]

    counts = {category: len(keys) for category, keys in changes.items()}
    whats_new = build_whats_new(rules=rules, counts=counts, previous_manifest=previous)
    diff_path = out_dir / "diff-report.txt"
    write_diff_report(
        diff_path,
        base=base_doc,
        built=working,
        changes_by_category=changes,
        missing_by_category=missing,
        version=version,
        sc_build=sc_build,
    )

    notes_path = out_dir / "release-notes.md"
    notes_path.write_text(
        render_release_notes(whats_new, version, sc_build), encoding="utf-8"
    )

    zip_name = f"{PACK_SLUG}-{version}.zip"
    zip_path = out_dir / zip_name
    manifest_path = out_dir / "manifest.json"
    inner_manifest_path = out_dir / "manifest.inner.json"
    extra = {
        "missingRuleKeys": {k: v for k, v in missing.items() if v},
        "whatsNew": whats_new,
        "blueprints": whats_new["blueprints"],
    }

    inner = build_manifest(
        version=version,
        sc_build=sc_build,
        counts=counts,
        files={
            "global.ini": ini_out,
            "user.cfg": user_cfg_path,
        },
        extra=extra,
    )
    write_manifest(inner_manifest_path, inner)

    package_zip(
        zip_path,
        {
            "data/Localization/english/global.ini": ini_out,
            "user.cfg": user_cfg_path,
            "manifest.json": inner_manifest_path,
        },
    )
    inner_manifest_path.unlink(missing_ok=True)

    manifest = build_manifest(
        version=version,
        sc_build=sc_build,
        counts=counts,
        files={
            "global.ini": ini_out,
            "user.cfg": user_cfg_path,
            zip_name: zip_path,
        },
        extra=extra,
    )
    write_manifest(manifest_path, manifest)

    return {
        "ini": ini_out,
        "user_cfg": user_cfg_path,
        "zip": zip_path,
        "manifest": manifest_path,
        "diff": diff_path,
        "notes": notes_path,
        "counts": counts,
        "missing": missing,
        "whatsNew": whats_new,
        "document": working,
        "base": base_doc,
        "pack": PACK_NAME,
    }
