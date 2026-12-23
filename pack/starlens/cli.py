"""Command-line interface for the Star Citizen Info Pack builder."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from starlens.branding import PACK_NAME
from starlens.builder import build_pack


def pack_root() -> Path:
    return Path(__file__).resolve().parent.parent


def default_base() -> Path:
    dropped = pack_root() / "base" / "global.ini"
    if dropped.exists():
        return dropped
    return pack_root() / "fixtures" / "global.sample.ini"


def read_version() -> str:
    version_file = pack_root() / "VERSION"
    if version_file.exists():
        return version_file.read_text(encoding="utf-8").strip()
    return "0.0.0"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="info-pack",
        description=f"{PACK_NAME} in-game info pack builder",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    build = sub.add_parser("build", help="Build the localization pack from a base global.ini")
    build.add_argument("--base", type=Path, default=None, help="Path to the patch global.ini")
    build.add_argument("--rules", type=Path, default=None, help="Directory of modular rule JSON files")
    build.add_argument("--out", type=Path, default=None, help="Output directory (default: dist/)")
    build.add_argument("--version", default=None, help="Pack version (default: pack/VERSION)")
    build.add_argument(
        "--sc-build",
        default="sample",
        help="Star Citizen build tag recorded in the manifest",
    )
    build.add_argument(
        "--previous",
        type=Path,
        default=None,
        help="Previous manifest.json used to write What's new notes",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "build":
        root = pack_root()
        repo_root = root.parent
        base = args.base or default_base()
        rules = args.rules or (root / "rules")
        out = args.out or (repo_root / "dist")
        version = args.version or read_version()
        if not base.exists():
            print(f"Base global.ini not found: {base}", file=sys.stderr)
            return 2
        result = build_pack(
            base_path=base,
            rules_dir=rules,
            out_dir=out,
            version=version,
            sc_build=args.sc_build,
            previous_manifest=args.previous,
        )
        print(f"{PACK_NAME} {version} built")
        print(f"  global.ini  {result['ini']}")
        print(f"  user.cfg    {result['user_cfg']}")
        print(f"  zip         {result['zip']}")
        print(f"  manifest    {result['manifest']}")
        print(f"  diff        {result['diff']}")
        print(f"  notes       {result['notes']}")
        for category, count in result["counts"].items():
            print(f"  {category}: {count} strings")
        missing_total = sum(len(v) for v in result["missing"].values())
        if missing_total:
            print(f"  missing rule keys: {missing_total} (see diff report)")
        return 0
    parser.print_help()
    return 1
