#!/usr/bin/env python3
"""Check the 3x3 Hearthwood content world across seeds and real reachability."""
from __future__ import annotations

import json
import os
import shlex
import subprocess
import sys
from collections import deque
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


def sample(base: list[str], year: int, seeds: str) -> str:
    command = base + [
        "gen", "sample", "hearthwood_3x3",
        "--module", "modules/road-cover", "--modules", "modules",
        "--seeds", seeds, "--param", f"year={year}", "--check", "--json",
    ]
    result = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if result.returncode != 0:
        print(result.stdout, file=sys.stderr)
        raise SystemExit(f"tales gen sample exited {result.returncode}")
    return result.stdout


def run_area(base: list[str], seed: int, year: int) -> dict:
    command = base + [
        "gen", "run", "hearthwood_3x3",
        "--module", "modules/road-cover", "--modules", "modules",
        "--seed", str(seed), "--instance", "world_check", "--param", f"year={year}",
    ]
    result = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if result.returncode != 0:
        print(result.stdout, file=sys.stderr)
        raise SystemExit(f"tales gen run exited {result.returncode} for seed {seed}")
    marker = "emits:"
    at = result.stdout.find(marker)
    if at < 0:
        raise SystemExit("gen run printed no emitted area")
    return json.loads(result.stdout[at + len(marker):].strip())


def reach(area: dict, locked_closed: bool) -> set[tuple[int, int]]:
    grid = area["tilemap"]["layers"][0]
    height, width = len(grid), len(grid[0])
    blocked = {
        tuple(obj["at"])
        for obj in area.get("objects", [])
        if obj.get("blocking")
    }
    locked = set()
    for door in area.get("doors", []):
        if not door.get("locked"):
            continue
        x, y = door["at"]
        dx, dy = {"east": (1, 0), "west": (-1, 0), "north": (0, -1), "south": (0, 1)}[door["facing"]]
        locked.add(((x, y), (x + dx, y + dy)))
    start = tuple(area["entries"]["entry"]["at"])
    seen = {start}
    queue = deque([start])
    while queue:
        cell = queue.popleft()
        x, y = cell
        for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
            nxt = (x + dx, y + dy)
            if nxt in seen or not (0 <= nxt[0] < width and 0 <= nxt[1] < height):
                continue
            if grid[nxt[1]][nxt[0]] not in "fpg":
                continue
            if nxt in blocked:
                continue
            if locked_closed and ((cell, nxt) in locked or (nxt, cell) in locked):
                continue
            seen.add(nxt)
            queue.append(nxt)
    return seen


def adjacent_cell_reachable(cell: tuple[int, int], reachable: set[tuple[int, int]]) -> bool:
    return any((cell[0] + dx, cell[1] + dy) in reachable for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)))


def main() -> int:
    base = cli_command()
    first = sample(base, 1, "1..12")
    second = sample(base, 1, "1..12")
    if first != second:
        print("3x3 sample is not deterministic", file=sys.stderr)
        return 1
    payload = json.loads(first)
    runs = payload.get("runs", [])
    if not payload.get("ok") or len(runs) != 12:
        print("3x3 year-one sample did not pass or did not return 12 runs", file=sys.stderr)
        return 1
    for run in runs:
        features = run["features"]
        if run["regions"] != 9 or run.get("problems"):
            print(f"seed {run['seed']}: regions={run['regions']} problems={run.get('problems')}", file=sys.stderr)
            return 1
        if features.get("room") != 9:
            print(f"seed {run['seed']}: expected nine room features", file=sys.stderr)
            return 1
        if features.get("m38_mist_bloom", 0) < 3:
            print(f"seed {run['seed']}: fewer than three year-one key objects", file=sys.stderr)
            return 1
        if features.get("m38_dawn_pod", 0) < 1 or features.get("m38_rain_box", 0) < 1:
            print(f"seed {run['seed']}: formula exemplar ingredients missing", file=sys.stderr)
            return 1
        budgets = run.get("budgets", {})
        if budgets.get("pieces", 0) > 28 + 4 * 1 or budgets.get("keys", 0) > 24:
            print(f"seed {run['seed']}: budget exceeded {budgets}", file=sys.stderr)
            return 1

    later = json.loads(sample(base, 2, "1..8"))
    if not later.get("ok") or len(later.get("runs", [])) != 8:
        print("3x3 year-two sample did not pass", file=sys.stderr)
        return 1
    for run in later["runs"]:
        if run["regions"] != 9 or run.get("problems"):
            print(f"year-two seed {run['seed']}: regions={run['regions']} problems={run.get('problems')}", file=sys.stderr)
            return 1
        if run["features"].get("m38_briar_lattice", 0) > 1:
            print(f"year-two seed {run['seed']}: too many multi-cell lattice placements", file=sys.stderr)
            return 1

    for year, seeds in ((1, range(1, 9)), (2, range(1, 5))):
        for seed in seeds:
            area = run_area(base, seed, year)
            closed = reach(area, locked_closed=True)
            opened = reach(area, locked_closed=False)
            keys = [tuple(obj["at"]) for obj in area["objects"] if obj["kind"] == "m38_mist_bloom"]
            if len(keys) < 3:
                print(f"seed {seed}/year {year}: fewer than three key objects in the emitted area", file=sys.stderr)
                return 1
            if any(not adjacent_cell_reachable(cell, closed) for cell in keys):
                print(f"seed {seed}/year {year}: a key object is sealed behind blocking pieces or a lock", file=sys.stderr)
                return 1
            exit_at = tuple(area["entries"]["exit"]["at"])
            if exit_at not in opened or exit_at in closed:
                print(f"seed {seed}/year {year}: exit is not behind the locked door or not reachable when open", file=sys.stderr)
                return 1

    print("ok hearthwood_3x3 generates 12 year-one and 8 year-two seeds (9 rooms, budgets, reachable keys and locked exits), deterministic")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
