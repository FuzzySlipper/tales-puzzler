#!/usr/bin/env python3
"""Verify a mid-room save/load round trip preserves carrying and turn state."""
from __future__ import annotations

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


def run(base: list[str], script: Path, *extra: str) -> str:
    command = base + [
        "play",
        "--campaign",
        "modules/road-cover",
        "--modules",
        "modules",
        "--script",
        str(script),
        "--fail-on-refusal",
        *extra,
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
        raise SystemExit(f"tales play exited {result.returncode} for {script.name}")
    return result.stdout.replace("\r\n", "\n")


def main() -> int:
    base = cli_command()
    with tempfile.TemporaryDirectory(prefix="road-save-") as scratch:
        work = Path(scratch)
        first = work / "first.script"
        second = work / "second.script"
        save = work / "mid.save.json"
        first.write_text("east\nlift\n")
        second.write_text("journal\nfling\njournal\n")

        run(base, first, "--save", str(save))
        resumed = run(base, second, "--load", str(save))

    required = [
        "wanderlight 59/60, Cold Snap, Laden",
        "Status: Year=1 | Weather=Cold Snap | Reunited=0 | Turns=2",
        "Slid acorn_south from [6, 6] to [8, 6]",
        "Party: Wayfinder (Wayfinder 1, wanderlight 59/60, Cold Snap)",
        "Turns=3",
    ]
    missing = [line for line in required if line not in resumed]
    if missing:
        print("save/load check missing expected state:", file=sys.stderr)
        for line in missing:
            print(f"  {line}", file=sys.stderr)
        return 1
    print("ok m1 save/load preserves carried state, conditions and turns")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
