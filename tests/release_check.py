#!/usr/bin/env python3
"""Verify release versions, packaging, merged index and clean installation."""
from __future__ import annotations

import json
import os
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def cli_command() -> list[str]:
    override = os.environ.get("TALES_CLI")
    if override:
        return shlex.split(override)
    sibling = ROOT.parent / "rusty-tales" / "src" / "RustyTales.Cli"
    if (ROOT.parent / "rusty-tales").is_dir():
        return ["dotnet", "run", "--no-build", "--project", str(sibling), "--"]
    return ["node", str(ROOT / "tales.mjs"), "tales"]


def run(command: list[str], cwd: Path, env: dict[str, str] | None = None,
        check: bool = True) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(command, cwd=cwd, env=env, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True)
    if check and result.returncode != 0:
        print(result.stdout, file=sys.stderr)
        raise SystemExit(f"release check: command failed: {' '.join(command)}")
    return result


def main() -> int:
    for mid in ("road-rules", "road-art", "road-cover"):
        manifest = json.loads((ROOT / "modules" / mid / "module.json").read_text())
        if manifest.get("version") != "1.0.0":
            print(f"release check: {mid} is {manifest.get('version')}, expected 1.0.0", file=sys.stderr)
            return 1
    cover = json.loads((ROOT / "modules" / "road-cover" / "module.json").read_text())
    ranges = {entry["id"]: entry["version"] for entry in cover.get("requires", [])}
    if ranges != {"road-rules": "^1.0.0", "road-art": "^1.0.0"}:
        print(f"release check: road-cover dependency ranges are {ranges}", file=sys.stderr)
        return 1
    example = json.loads((ROOT / "examples" / "river_spin" / "module.json").read_text())
    example_ranges = {entry["id"]: entry["version"] for entry in example.get("requires", [])}
    if example_ranges != {"road-rules": "^1.0.0", "road-art": "^1.0.0"}:
        print("release check: River Spin dependency ranges are stale", file=sys.stderr)
        return 1

    with tempfile.TemporaryDirectory(prefix="road-release-") as scratch:
        work = Path(scratch)
        release = work / "release"
        run(["bash", "scripts/release.sh", str(release)], ROOT)
        index = json.loads((release / "module-index.json").read_text())
        modules = {entry["id"]: entry for entry in index.get("modules", [])}
        if set(modules) != {"road-rules", "road-art", "road-cover"}:
            print("release check: merged index does not hold the three modules", file=sys.stderr)
            return 1
        for mid, entry in modules.items():
            package = release / entry["file"]
            if entry.get("version") != "1.0.0" or not package.exists() or package.stat().st_size < 1000:
                print(f"release check: package {mid} is missing or empty", file=sys.stderr)
                return 1
        if not (release / "SHA256SUMS").exists():
            print("release check: SHA256SUMS is missing", file=sys.stderr)
            return 1
        library = work / "library"
        library.mkdir()
        env = os.environ.copy()
        env["TALES_MODULE_LIBRARY"] = str(library)
        installed = run(cli_command() + ["module", "get", str(release), "--id", "road-cover"],
                        work, env=env)
        if "ok: 3 module(s) installed" not in installed.stdout:
            print(installed.stdout, file=sys.stderr)
            print("release check: clean installation did not resolve all three modules", file=sys.stderr)
            return 1
        uploaded = sorted(path.name for path in library.glob("*.rpak"))
        if len(uploaded) != 3 or not any(name.startswith("road-cover-1.0.0") for name in uploaded):
            print(f"release check: library holds {uploaded}, expected three 1.0.0 packages", file=sys.stderr)
            return 1
    print("ok release: 1.0.0 packs and merged index build, and a clean module-library install resolves road-cover with both dependencies")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
