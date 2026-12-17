#!/usr/bin/env python3
"""Exercise the four multi-cell formula exemplars through the real evaluator."""
from __future__ import annotations

import json
import os
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "modules" / "road-cover" / "source" / "content"


def cli_command() -> list[str]:
    override = os.environ.get("TALES_CLI")
    if override:
        return shlex.split(override)
    sibling = ROOT.parent / "rusty-tales" / "src" / "RustyTales.Cli"
    if (ROOT.parent / "rusty-tales").is_dir():
        return ["dotnet", "run", "--no-build", "--project", str(sibling), "--"]
    return ["node", str(ROOT / "tales.mjs"), "tales"]


def main() -> int:
    base = cli_command()
    objects = {entry["id"]: entry for entry in json.loads((CONTENT / "objects.json").read_text())["objects"]}
    formulas = [entry for entry in json.loads((CONTENT / "formulas.json").read_text())["formulas"] if entry.get("multi_cell")]
    if len(formulas) != 4:
        print("m38 formula check: expected four multi-cell formulas", file=sys.stderr)
        return 1
    with tempfile.TemporaryDirectory(prefix="road-formula-") as scratch:
        for formula in formulas:
            script = Path(scratch) / (formula["id"] + ".script")
            script.write_text(f"formula-trial {formula['id']}\nsurvey\n")
            command = base + [
                "play", "--campaign", "modules/road-cover", "--modules", "modules",
                "--seed", "1", "--script", str(script), "--fail-on-refusal",
            ]
            result = subprocess.run(
                command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
            )
            output = result.stdout.replace("\r\n", "\n")
            product = formula["product"]
            expected = f"Spawned {product}_1 ({product})"
            message = "The Hearthwood shapes " + objects[product]["name"] + " from the gathered pieces."
            if result.returncode != 0 or expected not in output or message not in output:
                print(output, file=sys.stderr)
                raise SystemExit(f"m38 formula check: {formula['id']} did not produce {product} ({result.returncode})")
    print("ok m38 formula evaluation: all four multi-cell exemplars consume ingredients and produce their products")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
