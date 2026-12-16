# Seeded transcripts

The tests directory holds deterministic `tales play` scripts for the **Road We Took** cover.

## Working now

- `m1-clearing.script` — the room tour: movement, map, journal, Almanac, HUD, and inspecting the Lantern and Waystone props.
- `m1-carry-rescue.script` — lift the lost neighbour, pay the Cold Snap + Laden step costs, and reunite them with the searcher.
- `m1-acorns-gate.script` — lift all adjacent pieces, fling on the fixed pickup side, open the Old Gate with a two-acorn group, then bring the third acorn in to root a sapling.
- `m1-gate-refusal.script` — proves the Old Gate blocks the party while the acorn group is absent and that the refusal spends no turn.
- `m1-full-loop.script` — rescue, gate, recipe, the `year-end` summary and the handoff to year 2 in Hearthwood Village.
- `m2-enter-forest.script` — walk east from One Clearing into the generated Deep Forest and inspect the entry room, journal and map.
- `m2-full-year.script` — enter the Deep Forest, trigger the branch/berry recipes, warm the shrine, equip the Hearth Charm, rescue a lost neighbour, read the Almanac and close the year.
- `m2-village.script` — walk west to Hearthwood Village, talk to Hearthkeeper Marlow, then return to the clearing.
- `m3-year-rollover.script` — complete year 1, close it, return from the village, clear the grown sapling from the clearing gate and enter the dynamically generated year-2 forest.
- `m3-full-career.script` — a deterministic 15-year run from the year-1 forest through repeated yearly forest visits to the year-15 finale.
- `m3-home-hub.script` — after a year's work and Hearth Mark payout, enter the Wayfinder's Cottage, buy all three house upgrades, inspect the new hearth/guest bed/shelf and leave through the door.
- `m3-relationships.script` — in year 2, visit all six neighbours, talk before and after a yearly gift, trigger each yearly event, and check the bonds readout.
- `m3-yearly-events.script` — the relationship run followed by a year-2 forest visit and year-end: bonded neighbours trigger their handoff events and the HUD/Almanac show six bonds.
- `m3-collections.script` — resource-gift Tansy for two bond levels, list the 24 charms and 31 trophies, equip Warm Roll, prove its max-Wanderlight effect, then equip Kettle Comfort and show its turn regeneration.
- `m3-charms.script` — a two-year Bram relationship run to bond 4: acquire Pale Timber and Gate Mender, equip Gate Mender and prove a free cottage upgrade.
- `m3-bans.script` — the First Stone trophy bans boulders, then a year-1 Deep Forest visit is surveyed to show no boulders remain.

Run:

```bash
python3 tests/run_tests.py
python3 tests/run_tests.py --update   # only after reviewing intentional changes
```

Scripts ending in `-refusal` intentionally contain a refused command and are run without `--fail-on-refusal`; all other transcripts run with it. Golden output lives in `tests/golden/`.

`tests/save_load_check.py` runs three save/load round trips: a mid-clearing carry/turn check, entering the generated Deep Forest and reloading to use `shrine`/hooks, and a mid-career year-2 forest save resumed to year 3. It checks position, carried state, conditions, turns, generated-area state, script commands and year progression.

`tests/generator_check.py` checks `forest_world` over seeds 1..8 twice for identical output, six rooms, required counts, recipe pairs and budgets, then runs each seed's generator output and verifies with real blocking-object reachability that the key flowers and lost folk are reachable before the lock and the exit is behind it.

M2's content is in and the suite above passes. `enter_forest` is generator-backed again; Rusty Tales **#11802** (scripts and hooks preserved when a runtime area is added) is pinned at `5ca46115`. `year-end` now advances the year and per-year forest instance instead of ending the run, restores Wanderlight for the new year, pays Hearth Marks, and requires a made piece rather than a reunion; the M3 task/milestone tracker lives in Asset Studio.
