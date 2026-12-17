#!/usr/bin/env python3
"""Validate the worked River Spin example and its demo playthrough."""
from __future__ import annotations

import os
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "examples" / "river_spin"


def cli_command() -> list[str]:
    override = os.environ.get("TALES_CLI")
    if override:
        return shlex.split(override)
    sibling = ROOT.parent / "rusty-tales" / "src" / "RustyTales.Cli"
    if (ROOT.parent / "rusty-tales").is_dir():
        return ["dotnet", "run", "--no-build", "--project", str(sibling), "--"]
    return ["node", str(ROOT / "tales.mjs"), "tales"]


def run(base: list[str], *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(base + list(args), cwd=ROOT, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True)


def main() -> int:
    module = EXAMPLE / "module.json"
    if not module.exists():
        print("example check: examples/river_spin/module.json is missing", file=sys.stderr)
        return 1
    import json
    manifest = json.loads(module.read_text())
    if manifest.get("id") != "river-spin" or manifest.get("kind") != "campaign":
        print("example check: River Spin module metadata is wrong", file=sys.stderr)
        return 1
    if [entry.get("id") for entry in manifest.get("requires", [])] != ["road-rules", "road-art"]:
        print("example check: River Spin must require only road-rules and road-art", file=sys.stderr)
        return 1
    for path in EXAMPLE.rglob("*.json"):
        if path.name == "module.json":
            continue
        text = path.read_text()
        if "road-cover:" in text or '"road-cover"' in text:
            print(f"example check: {path.relative_to(ROOT)} depends on road-cover data", file=sys.stderr)
            return 1
    base = cli_command()
    validated = run(base, "module", "validate", "examples/river_spin", "--modules", "modules")
    if validated.returncode != 0:
        print(validated.stdout, file=sys.stderr)
        print("example check: River Spin did not validate", file=sys.stderr)
        return 1
    played = run(base, "play", "--campaign", "examples/river_spin", "--modules", "modules",
                 "--seed", "1", "--script", "examples/river_spin/demo.script", "--fail-on-refusal")
    if played.returncode != 0:
        print(played.stdout, file=sys.stderr)
        print("example check: River Spin demo did not play", file=sys.stderr)
        return 1
    output = played.stdout.replace("\r\n", "\n")
    required = [
        "The party is in River Crossing at [2, 6], facing east.",
        "A silver river divides the crossing.",
        "The party is in River Crossing at [8, 2], facing west.",
        "The party is in River Crossing at [2, 6], facing east.",
    ]
    for line in required:
        if line not in output:
            print(f"example check: demo output lacks {line!r}", file=sys.stderr)
            return 1
    print("ok extension example: River Spin requires only road-rules and road-art; module validate and demo play pass")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
