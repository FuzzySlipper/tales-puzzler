# Seeded transcripts

The tests directory holds deterministic `tales play` scripts for the **Road We Took** cover.

## Working now

- `m1-clearing.script` — the room tour: movement, map, journal, Almanac, HUD, and inspecting the Lantern and Waystone props.
- `m1-carry-rescue.script` — lift the lost neighbour, pay the normal-weather carrying cost, reunite them with the searcher and receive the +15 rescue warmth.
- `m1-acorns-gate.script` — lift all adjacent pieces, fling on the fixed pickup side, open the Old Gate with a two-acorn group, then bring the third acorn in to root a sapling.
- `m1-gate-refusal.script` — proves the Old Gate blocks the party while the acorn group is absent and that the refusal spends no turn.
- `m1-full-loop.script` — rescue, gate, recipe, the `year-end` summary and the handoff to year 2 in Hearthwood Village.
- `m2-enter-forest.script` — walk east from One Clearing into the generated Deep Forest and inspect the entry room, journal and map.
- `m2-full-year.script` — enter the Deep Forest, trigger the branch/berry recipes, warm the shrine, equip the Hearth Charm, rescue a lost neighbour, read the Almanac and close the year.
- `m2-village.script` — walk west to Hearthwood Village, talk to Hearthkeeper Marlow, then return to the clearing.
- `m3-year-rollover.script` — complete year 1, close it, return from the village, clear the grown sapling from the clearing gate and enter the dynamically generated year-2 forest.
- `m3-full-career.script` — a deterministic 15-year run from the year-1 forest through repeated yearly forest visits to the year-15 finale, with terrain/weather readouts each year.
- `m38-catalog.script` — prints the 218-object catalog summary, then inspects existing, generated and M4.4 expansion entries with their tags, art and spawn constraints.
- `m38-formulas.script` — prints the M3.8 91-formula summary and class filter, then inspects legacy, multi-cell and priority formula details.
- `m38-secrets.script` — lists the 122-secret Almanac, discovers the nearby Fallen Branch and Lost Folk, reads the journal/history and codex unlock, then inspects the 42-effect pool and a weather effect.
- `m39-traits-refusal.script` — prints the 29-flag literal behavior contract, inspects the Grave and Charge exemplar traits, enters the generated behavior garden and proves the grab-gated entry cannot be lifted.
- `m39-mobility.script` — carries the MoveDrop exemplar, drops it by MoveDrop and DropOneAsFreeMove, then pulses the full mobility group: Stalker, RandomMove, PredictableMove, Pusher, both swap flags, TeleportSelf, FlyAndSnatch and GrabOne.
- `m39-mutation.script` — proves MutateIf waits for a party move, then pulses mutation and environment behaviors: MutateWhenPushed, two-pulse MutateAfter, EatAndPoop, Potion, Charge, Web, WalkOnWeb and Ice.
- `m39-town.script` — enters the garden (ChatterOnEnter fires from `area.entered`), then pulses town, grave and presentation behaviors: NPC, Mayor, Doctor, Rescue, Grave, NPCGrave, ViewCredits and KidAnimation, with journal history and status readouts.
- `m310-npcs.script` — raises Tansy from bond 3 to level 9 through real errands and gifts, follows her schedule from the green to the cottage, and shows the nine-level limits. `m310-npcs-refusal.script` proves the yearly gift and errand caps.
- `m310-awards.script` — inspects the 57-award ledger, claims a level-1 relationship award, raises all six neighbours to level 9 with the hidden fixture, claims all remaining 56 awards and ends at 57/57 claimed with 13/36 charms and 9/38 trophies.
- `m3-home-hub.script` — after a year's work and Hearth Mark payout, enter the Wayfinder's Cottage, buy all three house upgrades, inspect the new hearth/guest bed/shelf and leave through the door.
- `m3-relationships.script` — in year 2, visit all six neighbours, talk before and after a yearly gift, trigger each yearly event, and check the bonds readout.
- `m3-yearly-events.script` — the relationship run followed by a year-2 forest visit and year-end: bonded neighbours trigger their handoff events and the HUD/Almanac show six bonds.
- `m3-collections.script` — resource-gift Tansy for two bond levels, list the 24 charms and 31 trophies, equip Warm Roll, then equip Kettle Comfort and show its turn regeneration. The Hearth Charm rescue-warmth proof lives in `m2-full-year` and the static charm balance check in `weather_check.py`.
- `m3-charms.script` — a two-year Bram relationship run to bond 4: acquire Pale Timber and Gate Mender, equip Gate Mender and prove a free cottage upgrade.
- `m3-bans.script` — the First Stone trophy bans boulders, then a year-1 Deep Forest visit is surveyed to show no boulders remain.
- `m3-checkpoints.script` — warms the year-1 forest shrine, carries a Lost Folk for 60 normal-weather steps, freezes at 0, and returns to the shrine with 60/400 and Cold Snap preserved.
- `m3-graveyard.script` — walks the village path into the graveyard, inspects the newest stone, reads the graveyard state, leaves, and shows the Almanac discovery entry.
- `m3-retire.script` — closes year 1, retires early from the village, and inspects the carved graveyard record and post-end Almanac.
- `m3-full-career.script` — calls `terrain` and `weather` before each year-end, covering all six terrain families, all four weather states and the finale.
- `m4-human-controls.script` — exercises the human-friendly digital board controls: `guide` readout, smart `wand` lift/fling to rescue a Lost Folk and craft a 3-acorn Sapling in One Clearing, `year-end` into Hearthwood Village, `here` and `gift-near` beside Rowan, and `here` to enter, upgrade and leave the Wayfinder's Cottage.
- `m4-playtest-fixes.script` & `m4-playtest-fixes-refusal.script` — verify targeted `lift <dir|name>` (including refusal on non-liftable objects like `lantern_path` without lifting another piece), `set-down` (`Q`) in place, `combine` recipe summary, `read`/`pick`/`interact` via `area.object_verb`, room-scoped Deep Forest crafting (no off-screen auto-craft on entry), and zero `move_actor` refusal spam.

Run:

```bash
python3 tests/run_tests.py
python3 tests/run_tests.py --update   # only after reviewing intentional changes
```

Scripts ending in `-refusal` intentionally contain a refused command and are run without `--fail-on-refusal`; all other transcripts run with it. Golden output lives in `tests/golden/`.

`tests/save_load_check.py` runs four save/load round trips: a mid-clearing carry/turn check, entering the generated Deep Forest and reloading to use `shrine`/hooks, a mid-career year-2 forest save resumed to year 3, and a generated 3x3 content-world save whose formula-crafted Seed Case and key objects must survive. It checks position, carried state, conditions, turns, generated-area state, script commands and year progression.

`tests/generator_check.py` checks `forest_world` over seeds 1..8 twice for identical output, six rooms, required counts, recipe pairs and budgets, then runs each seed's generator output and verifies with real blocking-object reachability that the key flowers and lost folk are reachable before the lock and the exit is behind it.

`tests/terrain_check.py` verifies the P4 terrain sheet, all six family `tile_when` conditions, the forest generator's tileset/ambient wiring, the six-clip ambient bank and every four-second WAV.

`tests/m39_check.py` validates the 29-flag behavior contract, every object trait set, the behavior-garden fixture placement, the proof-board file and the trait, mobility, mutation/environment and town/grave/presentation transcripts. `tests/m310_check.py` validates the six archetypes, nine-level curve, presence schedules, progression variables and the gift/errand limit transcripts. `tests/m310_awards_check.py` validates the 57-award ledger, the six reward types, the 19 new items, 36 charms, 38 trophies, HUD wiring and the full claim transcript. `tests/m310_sfx_check.py` validates the 19 non-temporary replaceable M4.4 cues, their WAV format and replacement manifest, the four sound banks, seven skin UI cues, the default action cue and two item-object cues, and confirms no gameplay transcript depends on a cue asset ID. `tests/example_spin_check.py` validates the worked River Spin and Orchard Watch examples in isolation and plays both demos. `tests/release_check.py` builds the 1.0.0 release packages, verifies the merged index and SHA256SUMS, and proves a clean module-library install resolves `road-cover` with both dependencies.

`tests/m38_effect_check.py` parses the 15-year full-career transcript to verify every one of the 42 effects triggers at least once and no effect exceeds its career cap; it also checks the secret command/history/codex proof in the secrets transcript.

`tests/m38_world_check.py` samples the 3x3 `hearthwood_3x3` generator for 12 year-one and 8 year-two seeds, checks room counts, key/formula features and budgets, then runs each area with real blocking-object reachability to prove the key objects are reachable before the lock and the exit is behind it.

`tests/m38_formula_check.py` runs four fresh seeded sessions through the hidden `formula-trial` fixture (plain mult-cell, catalyst, catalyst+remote, and remote+priority) to prove the real formula evaluator consumes ingredients and produces each product.

`tests/weather_check.py` verifies the four weather icons and cue clips, the four condition sound bindings, the six rescue-warmth charm modifiers, save fixtures for Cold Snap/Still Air/Deep Snow/Blizzard carrying costs and shrine restoration, and a Blizzard freeze/respawn fixture for the upstream #11808 fix.

`tests/provenance_check.py` audits tracked files for `local/` reference material and forbidden reference-shaped names, and verifies that every runtime art/audio file is declared in `modules/road-art/assets.json`. It does not require the local reference corpus.

`tests/ui_check.py` checks the board UI customization: the `hearthwood_board` skin hides controls, hotbar and portraits while keeping the board-cutout widescreen layout; the campaign uses it; only Turns stays on the status strip; the `wayfinder_board_hud` center panel exposes the weather tile plus Lift, Fling, Survey, Friends, Charms and Trophies actions; and `wayfinder_vitality_hud` shows the party-sourced Wanderlight meter at `bottom_hotbar`.

M2's content is in and the suite above passes. `enter_forest` is generator-backed again; Rusty Tales **#11802** (scripts and hooks preserved when a runtime area is added) is included in the current `7f0280e8` pin. `year-end` advances the year and per-year forest instance, starts the new year with a 60-point reserve plus half of unspent Wanderlight, advances weather, pays Hearth Marks and requires a made piece rather than a reunion; the M3 task/milestone tracker lives in Asset Studio. The 8-seed generator check now also verifies each generated Deep Forest has a reachable shrine checkpoint entry. Den **#11808** is fixed upstream at `be1002ef`; the campaign restores from `party.defeated` with `set_track`, and `m3-checkpoints` covers the regression. Campaign scripts are split under `modules/road-cover/scripts/` into catalogs, weather/energy, recipes, behaviors, board actions, village meta and actors.
