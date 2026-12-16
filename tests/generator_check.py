#!/usr/bin/env python3
"""Check the generated Deep Forest across seeds and confirm deterministic output."""
from __future__ import annotations

import json
import os
import shlex
import subprocess
import sys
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


def sample(base: list[str]) -> str:
    command = base + [
        "gen",
        "sample",
        "forest_world",
        "--module",
        "modules/road-cover",
        "--modules",
        "modules",
        "--seeds",
        "1..8",
        "--param",
        "year=1",
        "--check",
        "--json",
    ]
    result = subprocess.run(
        command,
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    if result.returncode != 0:
        print(result.stdout, file=sys.stderr)
        raise SystemExit(f"tales gen sample exited {result.returncode}")
    return result.stdout


def main() -> int:
    base = cli_command()
    first = sample(base)
    second = sample(base)
    if first != second:
        print("gen sample is not deterministic", file=sys.stderr)
        return 1
    payload = json.loads(first)
    if not payload.get("ok"):
        print("gen sample did not pass --check", file=sys.stderr)
        return 1
    runs = payload.get("runs", [])
    if len(runs) != 8:
        print(f"expected 8 runs, got {len(runs)}", file=sys.stderr)
        return 1
    for run in runs:
        features = run["features"]
        problems = run.get("problems", [])
        if run["regions"] != 6 or problems:
            print(f"seed {run['seed']}: regions={run['regions']} problems={problems}", file=sys.stderr)
            return 1
        if features.get("flower", 0) < 3:
            print(f"seed {run['seed']}: fewer than 3 key flowers", file=sys.stderr)
            return 1
        if features.get("lost_folk", 0) < 4 or features.get("searcher", 0) < 2:
            print(f"seed {run['seed']}: too few lost folk or searchers", file=sys.stderr)
            return 1
        if features.get("critter", 0) < 1:
            print(f"seed {run['seed']}: no mossling actor", file=sys.stderr)
            return 1
        if run.get("budgets", {}).get("pieces", 0) > 26:
            print(f"seed {run['seed']}: piece budget exceeded", file=sys.stderr)
            return 1
    print("ok forest_world generates 8 seeds, 6 rooms each, keys before the lock, deterministic")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
