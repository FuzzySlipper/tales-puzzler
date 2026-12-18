#!/usr/bin/env python3
"""Check the generated Deep Forest across seeds and confirm deterministic output."""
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


def run_area(base: list[str], seed: int) -> dict:
    command = base + [
        "gen",
        "run",
        "forest_world",
        "--module",
        "modules/road-cover",
        "--modules",
        "modules",
        "--seed",
        str(seed),
        "--instance",
        "year_1",
        "--param",
        "year=1",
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
        dx, dy = {
            "east": (1, 0),
            "west": (-1, 0),
            "north": (0, -1),
            "south": (0, 1),
        }[door["facing"]]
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
            if grid[nxt[1]][nxt[0]] not in "fg":
                continue
            if nxt in blocked:
                continue
            if locked_closed and ((cell, nxt) in locked or (nxt, cell) in locked):
                continue
            seen.add(nxt)
            queue.append(nxt)
    return seen


def adjacent_cell_reachable(cell: tuple[int, int], reachable: set[tuple[int, int]]) -> bool:
    return any(
        (cell[0] + dx, cell[1] + dy) in reachable
        for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0))
    )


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
        if features.get("critter", 0) < 1 or features.get("forager", 0) < 1:
            print(f"seed {run['seed']}: missing mossling actor", file=sys.stderr)
            return 1
        if features.get("berry_bush", 0) < 2 or features.get("fallen_branch", 0) < 2:
            print(f"seed {run['seed']}: recipe ingredients missing", file=sys.stderr)
            return 1
        if run.get("budgets", {}).get("pieces", 0) > 28:
            print(f"seed {run['seed']}: piece budget exceeded", file=sys.stderr)
            return 1
    for seed in range(1, 9):
        area = run_area(base, seed)
        closed = reach(area, locked_closed=True)
        opened = reach(area, locked_closed=False)
        flowers = [tuple(o["at"]) for o in area["objects"] if o["kind"] == "flower"]
        if any(not adjacent_cell_reachable(cell, closed) for cell in flowers):
            print(f"seed {seed}: a key flower is sealed behind blocking pieces", file=sys.stderr)
            return 1
        exit_at = tuple(area["entries"]["exit"]["at"])
        if exit_at not in opened or exit_at in closed:
            print(f"seed {seed}: exit is not behind the locked door or not reachable when open", file=sys.stderr)
            return 1
        shrine_entry = tuple(area["entries"]["shrine"]["at"])
        shrine_cells = [tuple(o["at"]) for o in area["objects"] if o["kind"] == "shrine"]
        if shrine_entry not in shrine_cells or not adjacent_cell_reachable(shrine_entry, closed):
            print(f"seed {seed}: no reachable shrine checkpoint entry", file=sys.stderr)
            return 1
        lost = [tuple(o["at"]) for o in area["objects"] if o["kind"] == "lost_folk"]
        if any(not adjacent_cell_reachable(cell, closed) for cell in lost):
            print(f"seed {seed}: a lost neighbour is unreachable before the lock", file=sys.stderr)
            return 1
        for kind in ("fallen_branch", "berry_bush"):
            cells = [tuple(o["at"]) for o in area["objects"] if o["kind"] == kind]
            if any(
                abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1
                for i, a in enumerate(cells)
                for b in cells[i + 1:]
            ):
                print(f"seed {seed}: pre-merged adjacent {kind} pair would auto-craft off-screen", file=sys.stderr)
                return 1
            if not any(
                abs(a[0] - b[0]) + abs(a[1] - b[1]) == 2
                for i, a in enumerate(cells)
                for b in cells[i + 1:]
            ):
                print(f"seed {seed}: no nearby {kind} pair (distance 2) for the recipe", file=sys.stderr)
                return 1
    print("ok forest_world generates 8 playable seeds (6 rooms, open-door keys and reachable exits), deterministic")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
