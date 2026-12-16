#!/usr/bin/env python3
"""Audit tracked files for reference material and catalogue completeness.

This check runs in a fresh clone and never reads the local reference corpus.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORBIDDEN_EXTENSIONS = (".swf", ".exe", ".dll", ".dylib", ".mov", ".rpak", ".pak", ".jar", ".love")
FORBIDDEN_BASENAMES = {
    "roadnottaken.swf", "roadnottaken.exe", "rnottitle.mov",
    "config_objects.json", "config_terrains.json", "config_boosts.json",
    "config_basics.json", "config_rooms.json", "config_crafting.json",
    "config_floors.json", "config_generic_gfx.json", "config_borders.json",
    "config_years_version1.json", "config_years_version2.json",
    "config_version1.json", "config_version2.json", "config_compile_time.json",
}


def tracked_files() -> list[str]:
    result = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=ROOT,
        check=True,
        stdout=subprocess.PIPE,
    )
    return [item for item in result.stdout.decode().split("\0") if item]


def main() -> int:
    issues: list[str] = []
    tracked = tracked_files()

    ignore = (ROOT / ".gitignore").read_text()
    if "/local/" not in ignore:
        issues.append(".gitignore no longer excludes /local/")
    for path in tracked:
        lowered = path.lower()
        name = Path(path).name.lower()
        if lowered == "local" or lowered.startswith("local/"):
            issues.append(f"reference corpus is tracked: {path}")
        if name in FORBIDDEN_BASENAMES or (name.startswith("config_") and name.endswith(".json")):
            issues.append(f"reference-shaped config or binary is tracked: {path}")
        if lowered.endswith(FORBIDDEN_EXTENSIONS):
            issues.append(f"forbidden binary/media type is tracked: {path}")
        if "roadnottaken" in lowered:
            issues.append(f"reference name appears in a tracked path: {path}")

    assets = json.loads((ROOT / "modules/road-art/assets.json").read_text())
    declared = {
        entry["file"]
        for entry in assets
        if entry.get("type") == "asset" and entry.get("file")
    }
    art_root = ROOT / "modules/road-art"
    actual: set[str] = set()
    for folder in ("tiles", "objects", "sprites", "ui", "audio"):
        base = art_root / folder
        if base.exists():
            actual.update(str(path.relative_to(art_root)) for path in base.rglob("*") if path.is_file())
    for missing in sorted(declared - actual):
        issues.append(f"declared runtime asset file is missing: {missing}")
    for undeclared in sorted(actual - declared):
        issues.append(f"runtime asset is not declared in assets.json: {undeclared}")

    if issues:
        for issue in issues:
            print(f"provenance check: {issue}", file=sys.stderr)
        return 1
    print(f"ok provenance audit: {len(tracked)} tracked files, no local reference corpus, {len(declared)} runtime assets declared")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
