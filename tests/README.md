# Seeded transcripts

The tests directory holds deterministic `tales play` scripts for the **Road We Took** cover.

## Working now

- `m1-clearing.script` — the room tour: movement, map, journal, Almanac, HUD, and inspecting the Lantern and Waystone props.
- `m1-carry-rescue.script` — lift the lost neighbour, pay the Cold Snap + Laden step costs, and reunite them with the searcher.
- `m1-acorns-gate.script` — lift all adjacent pieces, fling on the fixed pickup side, open the Old Gate with a two-acorn group, then bring the third acorn in to root a sapling.
- `m1-gate-refusal.script` — proves the Old Gate blocks the party while the acorn group is absent and that the refusal spends no turn.
- `m1-full-loop.script` — rescue, gate, recipe, and the `year-end` summary/end.
- `m2-enter-forest.script` — walk east from One Clearing into the generated Deep Forest and inspect the entry room, journal and map.

Run:

```bash
python3 tests/run_tests.py
python3 tests/run_tests.py --update   # only after reviewing intentional changes
```

Scripts ending in `-refusal` intentionally contain a refused command and are run without `--fail-on-refusal`; all other transcripts run with it. Golden output lives in `tests/golden/`.

`tests/save_load_check.py` runs a mid-room save/load round trip and checks that position, carried state, the Laden condition, turn count and subsequent flinging all survive.

`tests/generator_check.py` runs `tales gen sample forest_world` over seeds 1..8 twice, requiring identical output, six rooms per seed, at least three key flowers before the lock, four lost folk, two searchers, a Mossling actor, and the piece budget.

All five upstream tasks are now adapted. Remaining M2 work is campaign content, not an upstream blocker: more group recipes and actor behaviors, shrine use, hub/town stub, Almanac entries, one charm, and a full-year script.
