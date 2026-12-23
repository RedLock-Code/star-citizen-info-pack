"""Build manifest.json and SHA-256 checksums."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from starlens.branding import PACK_NAME


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build_manifest(
    *,
    version: str,
    sc_build: str,
    counts: dict[str, int],
    files: dict[str, Path],
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    checksums = {name: sha256_file(path) for name, path in files.items()}
    manifest: dict[str, Any] = {
        "pack": PACK_NAME,
        "version": version,
        "scBuild": sc_build,
        "generatedAt": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "modified": counts,
        "modifiedTotal": sum(counts.values()),
        "sha256": checksums,
    }
    if extra:
        manifest.update(extra)
    return manifest


def write_manifest(path: Path, manifest: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
