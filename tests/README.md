# Seeded transcripts

The tests directory holds deterministic `tales play` scripts for the **Road We Took** cover.

## Working now

- `m1-clearing.script` — the room tour: movement, map, journal, Almanac, HUD, and inspecting the Lantern and Waystone props.
- `m1-carry-rescue.script` — lift the lost neighbour, pay the Cold Snap + Laden step costs, and reunite them with the searcher.
- `m1-acorns-gate.script` — lift all adjacent pieces, fling on the fixed pickup side, open the Old Gate with a two-acorn group, then bring the third acorn in to root a sapling.
- `m1-gate-refusal.script` — proves the Old Gate blocks the party while the acorn group is absent and that the refusal spends no turn.
- `m1-full-loop.script` — rescue, gate, recipe, and the `year-end` summary/end.

Run:

```bash
python3 tests/run_tests.py
python3 tests/run_tests.py --update   # only after reviewing intentional changes
```

Scripts ending in `-refusal` intentionally contain a refused command and are run without `--fail-on-refusal`; all other transcripts run with it. Golden output lives in `tests/golden/`.

`tests/save_load_check.py` runs a mid-room save/load round trip and checks that position, carried state, the Laden condition, turn count and subsequent flinging all survive.

## Remaining upstream gap

The generated multi-room forest waits on Den **#11794** (seeded object budgets and lock/key reachability). The M1 clearing is fully authored and does not need it. Add the M2 generation/golden scripts here once it lands.
