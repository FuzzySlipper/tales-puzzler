#!/usr/bin/env python3
"""Validate the worked River Spin example and its demo playthrough."""
from __future__ import annotations

import os
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

EXAMPLES = [
    {
        "name": "River Spin",
        "path": "examples/river_spin",
        "id": "river-spin",
        "required": [
            "The party is in River Crossing at [2, 6], facing east.",
            "A silver river divides the crossing.",
            "The party is in River Crossing at [8, 2], facing west.",
            "The party is in River Crossing at [2, 6], facing east.",
        ],
    },
    {
        "name": "Orchard Watch",
        "path": "examples/orchard_watch",
        "id": "orchard-watch",
        "required": [
            "The party is in Orchard Rows at [5, 6], facing north.",
            "The orchard rows are heavy with red apples.",
            "baskets is now 1.",
            "baskets is now 3.",
            "The Keeper rests under the boughs",
        ],
    },
]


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
    import json
    base = cli_command()
    for example in EXAMPLES:
        name = example["name"]
        directory = ROOT / example["path"]
        module = directory / "module.json"
        if not module.exists():
            print(f"example check: {example['path']}/module.json is missing", file=sys.stderr)
            return 1
        manifest = json.loads(module.read_text())
        if manifest.get("id") != example["id"] or manifest.get("kind") != "campaign":
            print(f"example check: {name} module metadata is wrong", file=sys.stderr)
            return 1
        requires = {entry.get("id"): entry.get("version") for entry in manifest.get("requires", [])}
        if set(requires) != {"road-rules", "road-art"} or set(requires.values()) != {"^1.0.0"}:
            print(f"example check: {name} must require only road-rules/road-art at ^1.0.0", file=sys.stderr)
            return 1
        for path in directory.rglob("*.json"):
            if path.name == "module.json":
                continue
            text = path.read_text()
            if "road-cover:" in text or '"road-cover"' in text:
                print(f"example check: {path.relative_to(ROOT)} depends on road-cover data", file=sys.stderr)
                return 1
        validated = run(base, "module", "validate", example["path"], "--modules", "modules")
        if validated.returncode != 0:
            print(validated.stdout, file=sys.stderr)
            print(f"example check: {name} did not validate", file=sys.stderr)
            return 1
        played = run(base, "play", "--campaign", example["path"], "--modules", "modules",
                     "--seed", "1", "--script", example["path"] + "/demo.script", "--fail-on-refusal")
        if played.returncode != 0:
            print(played.stdout, file=sys.stderr)
            print(f"example check: {name} demo did not play", file=sys.stderr)
            return 1
        output = played.stdout.replace("\r\n", "\n")
        for line in example["required"]:
            if line not in output:
                print(f"example check: {name} demo output lacks {line!r}", file=sys.stderr)
                return 1
    print("ok extension examples: River Spin and Orchard Watch require only road-rules and road-art; both validate and play")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
