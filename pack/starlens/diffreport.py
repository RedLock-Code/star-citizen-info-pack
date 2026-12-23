"""Human-readable patch-day diff report."""

from __future__ import annotations

from pathlib import Path

from starlens.branding import PACK_NAME
from starlens.ini import IniDocument


def write_diff_report(
    path: Path,
    *,
    base: IniDocument,
    built: IniDocument,
    changes_by_category: dict[str, list[str]],
    missing_by_category: dict[str, list[str]],
    version: str,
    sc_build: str,
) -> None:
    before = {line.key: line.value for line in base.entries()}
    after = {line.key: line.value for line in built.entries()}
    lines: list[str] = [
        f"{PACK_NAME} diff report",
        f"Version: {version}",
        f"SC build: {sc_build}",
        f"Changed keys: {sum(len(v) for v in changes_by_category.values())}",
        "",
    ]
    for category, keys in changes_by_category.items():
        lines.append(f"[{category}] {len(keys)}")
        for key in keys:
            lines.append(f"  {key}")
            lines.append(f"    - {before.get(key, '')}")
            lines.append(f"    + {after.get(key, '')}")
        lines.append("")
    missing_total = sum(len(v) for v in missing_by_category.values())
    lines.append(f"Missing rule keys: {missing_total}")
    for category, keys in missing_by_category.items():
        if not keys:
            continue
        lines.append(f"[{category}] {len(keys)}")
        for key in keys:
            lines.append(f"  {key}")
        lines.append("")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
