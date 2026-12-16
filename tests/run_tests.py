#!/usr/bin/env python3
"""Run every deterministic seeded `tales play` script and compare its golden transcript.

Usage:
  python3 tests/run_tests.py            # check goldens
  python3 tests/run_tests.py --update   # rewrite goldens (review the diff first!)

By default this uses the sibling ../rusty-tales checkout's CLI. Set TALES_CLI
to a command string (for example `node tales.mjs tales`) to run another CLI.
"""
from __future__ import annotations

import os
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TESTS = ROOT / "tests"
GOLDENS = TESTS / "golden"


def cli_command() -> list[str]:
    override = os.environ.get("TALES_CLI")
    if override:
        return shlex.split(override)
    sibling = ROOT.parent / "rusty-tales" / "src" / "RustyTales.Cli"
    if (ROOT.parent / "rusty-tales").is_dir():
        return ["dotnet", "run", "--no-build", "--project", str(sibling), "--"]
    return ["node", str(ROOT / "tales.mjs"), "tales"]


def main() -> int:
    update = "--update" in sys.argv[1:]
    base = cli_command()
    scripts = sorted(TESTS.glob("*.script"))
    if not scripts:
        print("No .script files found in tests/", file=sys.stderr)
        return 1

    failures: list[str] = []
    for script in scripts:
        name = script.stem
        golden = GOLDENS / f"{name}.txt"
        command = base + [
            "play",
            "--campaign",
            "modules/road-cover",
            "--modules",
            "modules",
            "--seed",
            "1",
            "--script",
            str(script.relative_to(ROOT)),
        ]
        if not name.endswith("-refusal"):
            command.append("--fail-on-refusal")
        result = subprocess.run(
            command,
            cwd=ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        output = result.stdout.replace("\r\n", "\n")
        if update:
            GOLDENS.mkdir(parents=True, exist_ok=True)
            golden.write_text(output)
            print(f"updated {golden.relative_to(ROOT)} ({len(output.splitlines())} lines)")
            continue

        if not golden.exists():
            failures.append(f"{name}: missing golden {golden.relative_to(ROOT)}")
            continue

        expected = golden.read_text()
        if output != expected:
            failures.append(f"{name}: transcript changed (exit {result.returncode})")
            continue

        if result.returncode != 0:
            failures.append(f"{name}: tales play exited {result.returncode}")
            continue

        print(f"ok {name} ({len(output.splitlines())} lines)")

    if update:
        return 0

    if failures:
        print("\n".join(failures), file=sys.stderr)
        return 1

    print(f"all {len(scripts)} seeded golden transcripts match")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
