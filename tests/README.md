# Seeded transcripts

The tests directory holds deterministic `tales play` scripts for the **Road We Took** cover.

## Working now

- `m1-clearing.script` — the room tour: movement, map, journal, Almanac, HUD, and inspecting the Lantern and Waystone props.
- `m1-carry-rescue.script` — lift the lost neighbour, pay the Cold Snap + Laden step costs, and reunite them with the searcher.
- `m1-acorns-gate.script` — lift all adjacent pieces, fling on the fixed pickup side, open the Old Gate with a two-acorn group, then bring the third acorn in to root a sapling.
- `m1-gate-refusal.script` — proves the Old Gate blocks the party while the acorn group is absent and that the refusal spends no turn.
- `m1-full-loop.script` — rescue, gate, recipe, and the `year-end` summary/end.
- `m2-enter-forest.script` — walk east from One Clearing into the generated Deep Forest and inspect the entry room, journal and map.
- `m2-full-year.script` — enter the Deep Forest, trigger the branch/berry recipes, warm the shrine, equip the Hearth Charm, rescue a lost neighbour, read the Almanac and close the year.
- `m2-village.script` — walk west to Hearthwood Village, talk to Hearthkeeper Marlow, then return to the clearing.

Run:

```bash
python3 tests/run_tests.py
python3 tests/run_tests.py --update   # only after reviewing intentional changes
```

Scripts ending in `-refusal` intentionally contain a refused command and are run without `--fail-on-refusal`; all other transcripts run with it. Golden output lives in `tests/golden/`.

`tests/save_load_check.py` runs a mid-room save/load round trip and checks that position, carried state, the Laden condition, turn count and subsequent flinging all survive.

`tests/generator_check.py` checks `forest_world` over seeds 1..8 twice for identical output, six rooms, required counts, recipe pairs and budgets, then runs each seed's generator output and verifies with real blocking-object reachability that the key flowers and lost folk are reachable before the lock and the exit is behind it.

M2's content is in and the suite above passes. The one remaining blocker is upstream Den **#11802**: runtime-generated areas lose module script commands/hooks, so `enter_forest` currently teleports to the generated seed-1 bake `modules/road-cover/areas/deep_forest.json`. `forest_world` and this check stay live until the fix lands.
