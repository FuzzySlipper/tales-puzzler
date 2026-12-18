# tales-puzzler — Road We Took

**Road We Took** is a faithful mechanical cover of Spry Fox's **Road Not Taken** (2014), built as a modular [Rusty Tales](https://github.com/FuzzySlipper/rusty-tales) game with original writing, art, audio, and interface.

It is a *cover* in the musical sense: we learn the tune and lyrics—the career loop, turn/energy economy, grab-and-throw puzzle board, groups and locks, reactive creatures, procedural forest, shrine, town/house meta—and perform them in our own voice. It is not a mod, an asset rip, or a data dump.

The cover exists to do three things:

1. Prove that Rusty Tales can express every load-bearing Road Not Taken mechanic using data and bounded scripts—promoting missing generic primitives upstream instead of hiding them in campaign code.
2. Provide clean native rules/art/campaign module sources that a downstream RPG spin can require, patch, or fork.
3. Be a warm, playable 15-year forest fable in its own right.

## Status

**M1–M3 are complete, the M4 shareable base and optional M4.4 content pass are complete, and only the deliberately deferred M3.6.3 hard/timed modes remain open.** The three modules validate and build. **One Clearing** is the M1 board loop:

- `lift` picks up every adjacent liftable piece; `fling` keeps each piece on the side it was lifted from and slides it until wall, edge, or blocker.
- Weather now follows the four-state scale: Cold Snap is free to walk and costs 1 while carrying; Still Air is free; Deep Snow costs 2 while carrying; Blizzard costs 1 to walk and 2 while carrying. The energy conditions are `road-rules:laden`, `heavy_load` and `blizzard_step`.
- Three connected acorns trigger a group recipe and become a sapling. Two connected acorns open the Old Gate; separating the group closes it (`tests/m1-gate-refusal.script`).
- A lost neighbour carried next to a searcher is reunited, raising the HUD count; the First Clearing Almanac entry completes when both that and a planting are done. `year-end` closes the year once at least one piece has been made.
- Movement, lifting, flinging, refusals and the year-end action are all driven by the landed per-action turn clock and `turn.after` hook.

The P0 Hearthwood art is generated from its own source scripts and wired into the preview: tileset, Wayfinder class figure, per-character `directional_stills` sheets, distinct prop sprites, Hearthwood skin and the Weather/Reunited/Planted/Turns HUD.

**M2 — One Year** adds:

- **Deep Forest** — the east gate leads to a generated 3×2, six-room forest. One room is locked behind a three-flower group; at least three key flowers are reachable before the lock across two rooms. It places four lost folk, two searchers, a shrine, berry bushes, acorns, saplings, boulders, lanterns, shy Mosslings and Forager Mosslings.
- **Hearthwood Village** — a hub stub west of One Clearing with two cottages, a well, a bench, a lantern, flowers and Hearthkeeper Marlow, who can be talked to.
- **Recipes and behaviors** — branches → Wood Bundle, berries → Berry Basket, acorns → Sapling; lift/carry/fling, cold and laden costs, group locks, rescue, shy and forager actor turns, shrine and charm. [docs/m2-systems.md](docs/m2-systems.md) maps the behaviors to proofs.
- **Shrine and Hearth Charm** — stand beside a forest shrine and call `shrine` to warm Wanderlight back to the shrine's 60-point reserve; the first visit grants the Hearth Charm, which warms every rescue by five extra Wanderlight.
- **Almanac and summary** — six new Almanac entries unlock as the forest, shrine, charm and village are discovered; `year-end` reports neighbours reunited, pieces made and turns taken.
- **P1/M2 art** — wood bundle, berry basket, well, bench, cottage and Hearth Charm sprites in `modules/road-art/`; the review board is [road_p1_style_board.png](modules/road-art/source/generated/road_p1_style_board.png).

The generator is checked across eight seeds for rooms, budgets, pre-lock keys, reachable exits, recipe pairs, shrine checkpoint entries and deterministic output. **Thirty-two** seeded golden transcripts, six save/load round trips (including generated areas, the 3×3 content world, formula-mutated object state, mid-career, neighbour progression and award claims), forest and 3×3 generator checks, terrain/audio, weather/energy, the M3.8 catalog/world/formula/effect checks, the M3.9 29/29 literal-behavior proofs, the M3.10 neighbour, 57-award and SFX checks, the M4 extension-examples check and the release-packaging/clean-install check pass under `bash scripts/check.sh`.

**Runtime generation is restored.** The clearing's east gate generates the **Deep Forest** through `forest_world`; script commands and hooks survive the generated area via the `#11802` fix, and the workspace is pinned to `4a4ffab5`. The eight-seed generator check still runs the generator directly.

**M3.1–M3.10 are complete; M3.6.3 hard/timed modes are deferred and M4 is underway in Asset Studio.** `year-end` closes a year, accumulates career totals, resets per-year counters, opens the next year in Hearthwood Village with a 60-point village reserve plus half of unspent Wanderlight, advances the weather, and keys each year's forest instance (`year_1`, `year_2`, …). `m3-full-career` reaches the year-15 finale and the save/load check resumes mid-career into year 3. The M3 scope and task breakdown are in [docs/m3-career-plan.md](docs/m3-career-plan.md) and are tracked in Asset Studio as milestones **M3.1–M3.10** plus **M4** and their tasks.

**M3.2.1 — the town/house hub** is in: the Wayfinder's Cottage can be entered from the village green, its interior is built from the P2 Hearthwood interior tileset, and three Hearth Mark upgrades add a hearth, a guest bed and a Hearthwood Shelf. Year-end pays Hearth Marks for the year's work, and the cottage interior has readable look/verb text actions.

**M3.2.2 — six relationship neighbours** are in: Hearthkeeper Marlow, Tansy the baker, Bram the cooper, Elowen the weaver, Rowan the seed-keeper and Juniper the herbalist now stand on the village green with original P3 stills. `talk` follows a hello → warm → yearly event path per bond, `gift <neighbour>` shares one gift a year and builds that bond, and `friends` prints the current bonds.

**M3.2.3–M3.2.4 — yearly events and the gift/resource loop** are in: bonds surface as the HUD **Bonds** total and as Almanac entries, and at every year's handoff each bonded neighbour triggers their yearly event. Forest recipes now feed the hub economy: year-end pays 2 Hearth Marks, 1 per neighbour reunited and 2 per piece made, while gifts and cottage upgrades spend those marks. The `m3-yearly-events` transcript proves the HUD, Almanac, handoff events and payout.

**M3.3 — resources, charms and trophies** is in:

- **Resources:** Timber, Berries and Herbs are now currencies in `road-rules`. Year-end converts Wood Bundles to Timber, Berry Baskets to Berries, and planted saplings/reunions to Herbs; gifts can spend one resource for extra bond (a neighbour's favourite gives more). The journal wealth line shows all four balances.
- **24 bond charms (36 total after M3.10.2):** the Hearth Charm plus 23 new charms, granted at bond levels 1–4 by the six neighbours. They use the existing charm slot and a mix of item modifiers and campaign-global effects (rescue warmth, step/turn recovery, year-end resources, gift/upgrade economics). Twelve additional award charms arrive from the M3.10.2 neighbour award pool. `charms` lists the full collection and `equip Wayfinder <charm>` wears one.
- **31 bond trophies (38 total after M3.10.2):** First Stone plus five trophies per neighbour (30), each with a unique object-ban target. Seven award trophies join them in M3.10.2. `trophies` shows ownership and bans, `ban <trophy>` sets or lifts the active object ban (one slot, plus one from Patient Row), and banned kinds are removed from generated Deep Forest visits. Nine targets map to live Deep Forest object kinds today; the other 22 are wired for the M3.5 behaviour/terrain families.
- **HUD/Almanac and proofs:** the HUD now has **Charms** and **Trophies** totals; the Almanac lists the full charm and trophy catalogs. `m3-collections`, `m3-charms` and `m3-bans` prove acquisition, equipment, resource gifts, higher-bond rewards, free Gate Mender upgrades, and boulder ban removal.

**M3.4 — Almanac, checkpoints and legacy** is in:

- **Almanac discovery:** new entries cover the Almanac itself, the long road and retirement, shrine checkpoints, the Hearthwood Graveyard and the Wayfinder's Rest; each appears through its own discovery condition. The HUD adds **Falls**.
- **Shrine checkpoints:** generated forests now expose a `shrine` entry at the warmed feature. A fall returns the Wayfinder with the shrine's 60-point reserve, clears carrying and reapplies the weather, returns to that year's shrine (or Hearthwood Village if none/old), costs one Hearth Mark and increments Falls. The earlier each-step respawn overwrite was Den **#11808**; the upstream fix (`be1002ef`) now lets restoration run from `party.defeated` without a per-turn workaround.
- **Retirement and graveyard:** the Hearthwood Graveyard is a new visitable area off the village green with old stones, a blank newest stone, flowers and a sign. `graveyard` reads the projected/current stone, `retire` lays down the lantern early in the village or cottage, and both early retirement and the year-15 finale carve the same record in the epilogue. Proofs: `m3-checkpoints`, `m3-graveyard` and `m3-retire`.

**M3.5 — behaviour and terrain parity** is in:

- **29-class matrix:** [m35-parity.md](docs/m35-parity.md) documents 29 original Hearthwood behaviour classes with an exemplar, fixture and proof each, plus a calibration index mapping the reference's 29 object-behavior flags. The classes cover lift/carry/fling, weather and loading, group recipes and locks, rescue, actor turns, shrines, charms, gifts and bonds, economy, bans, discovery, legacy, terrain and presentation.
- **Six terrain families:** Hearthwood, Amberfall, Duskwood, Frostmere, Icehollow and Weaver are selected by year. The generated Deep Forest uses `deep_forest_terrain` with `tile_when` on `campaign.var.terrain_family`; `terrain` and the HUD show the active family. `m3-full-career` now prints the family before every year-end and exercises all six.
- **P4 art and audio:** `generate_p4.py` builds a 96-frame atlas from the original P0 tiles with six locked-palette remaps; `generate_audio.py` builds six deterministic four-second ambient loops. The loops are grouped as `road-art:terrain_ambience` and used as the generated forest ambience. Review boards: [road_p4_style_board.png](modules/road-art/source/generated/road_p4_style_board.png) and [road_p4_audio_board.png](modules/road-art/source/generated/road_p4_audio_board.png). `tests/terrain_check.py` verifies the atlas, conditions, bank and every WAV.

**M3.6.1–M3.6.2 — certification and publication** are in:

- **Gate set:** [m3-certification.md](docs/m3-certification.md) records the accepted results: module validation/build, 19/19 goldens, full-career determinism (byte-identical; M3.7/prep refreshed the transcript and hash to 1,798 lines / `f0f08701…`), save/load, 8-seed forest check, terrain/audio check, all three module packs, and provenance audit.
- **Provenance:** `tests/provenance_check.py` now runs in `scripts/check.sh`; Asset Studio catalog reports 0 unprovenanced records and 0 dangling provenance paths, with 55 runtime assets and 8 proof boards after M3.7.
- **Publication:** the P2/P3/P4 proof boards and the generated 29-class parity board were posted to the [Workbench feed](http://192.168.1.10:8960/feed/feed-20261216161222618-f53c494d); the matrix and certification report are visible in Asset Studio project docs. **M3.6.3** is deferred until after the parity milestones.

**M3.7 — weather and energy parity** is in — details and proofs in [m3-weather-energy.md](docs/m3-weather-energy.md):

- **Four weather states:** Cold Snap (normal), Still Air (peaceful), Deep Snow and the special Blizzard. Weather advances with the forest's year/terrain face; `weather` reports the current costs and the next year's turn. Carrying and blizzard use `laden`, `heavy_load` and `blizzard_step` so the per-step numbers match the calibration table.
- **Wanderlight economy:** base maximum 400, start 60, rescue +15 plus the equipped charm's rescue warmth, shrine reserve 60, freezing at 0, and each new year's 60-point village reserve plus 50% of unspent Wanderlight. The six bond-1 charms now add rescue warmth instead of exceeding the 400 cap.
- **Presentation and audio:** four original 32px weather icons drive a dynamic weather tile in the center HUD; a `wayfinder_vitality_hud` meter shows live Wanderlight; four short generated weather cue clips are bound to the weather conditions. `tests/weather_check.py` proves the four states, carrying math, save/load, cues and shrine recovery, and `m3-checkpoints` proves freezing/respawn.

**M3.8 prep — upstream `7f0280e8` and split scripts:** the workspace now pins `7f0280e8`. The `#11808` respawn workaround is retired: restoration runs from the post-respawn `party.defeated` event and `set_track`, with no `pending_restore` turn hook. Area-entry flags and banned-object pruning use `area.entered` instead of per-turn scans, hot campaign-variable reads use `read("vars.*")`, and the campaign TypeScript is split into [catalogs.ts](modules/road-cover/scripts/catalogs.ts), [weather_energy.ts](modules/road-cover/scripts/weather_energy.ts), [recipes.ts](modules/road-cover/scripts/recipes.ts), [behaviors.ts](modules/road-cover/scripts/behaviors.ts), [board_actions.ts](modules/road-cover/scripts/board_actions.ts), [village_meta.ts](modules/road-cover/scripts/village_meta.ts) and [actors.ts](modules/road-cover/scripts/actors.ts). One `board_groups("", 2)` query now feeds all three connected-group recipes. At that point the gate set was still green: **19/19** goldens, **1,798**-line full-career transcript (`f0f08701…`), 55 runtime assets, 69 campaign variables and 0 graph issues.

**M3.8 — content breadth parity** is complete (M3.8.1–M3.8.6). It adds **218** original object types (197 authored plus 21 M4.4 expansion curios that replaced the initial 21 placeholder-equivalents, with 122 secret flags and 194 generated one-frame icons), **91** data-first formulas with a one-query evaluator, **60** original 6×8 room plans plus a **3×3** room-grid content world, **122** discovery entries and **42** year-handoff effects in the required 10/6/8/6/6/6 families. Text paths include `catalog`, `catalog formulas`, `discover`, `secrets`, `secret`, `effects` and `effect`; the hidden `content-world` command opens the generated 3×3 preview. The full gate is green: **22/22** goldens, **2,479**-line full-career transcript, 409 tracked files, 249 runtime assets, 10 proof boards, 71 campaign variables and **0** module-graph issues. Evidence and counts: [docs/m38-coverage.md](docs/m38-coverage.md).

**M3.9 — literal object behaviors** is complete (M3.9.1–M3.9.5). Every catalog object has a generated trait block (`grab`, `carry`, step energy and four per-weather values), and all 29 reference behavior flags have original Hearthwood exemplars and trait-driven handlers: 11 mobility/swapping, 9 mutation/environment and 9 town/grave/presentation behaviors. A fixed 20×17 Behavior Garden holds the exemplars; `behave` dispatches them, `literal-behaviors` / `literal-behavior` / `object-traits` expose the contract, and ChatterOnEnter fires from the real `area.entered` hook. The final gate is green: **26/26** goldens, four behavior proofs, 425 tracked files, 249 runtime assets, 11 proof boards, 71 campaign variables and **0** module-graph issues. Evidence and the proof matrix: [docs/m39-literals.md](docs/m39-literals.md).

**M3.10 — neighbour meta, 57 awards and replaceable SFX** is complete (M3.10.1–M3.10.4). Six Hearthwood archetypes grow through a bond-integrated 1–9 curve with 18 schedule-driven room-presence slots and level-gated gift/errand limits. A 57-award ledger (54 level awards plus 3 shared) covers keepsakes, resources, charms, trophies, relationship and house effects; the HUD shows available awards and `awards`/`award`/`claim` expose the pool. Nineteen replaceable SFX clips (the M3.10.3 placeholder pass was refreshed in M4.4) are wired through four sound banks, seven skin UI cues, default action cues and item-object cues, with a replacement manifest. M3.10 close gate: **29/29** goldens, **463** tracked files, **264** runtime assets, **12** proof boards, **96** campaign variables, **43** items and **0** module-graph issues. Achievements, leaderboards, ghost-child, Twitch and the basement remain out of scope for M3.10. Evidence: [m310-npcs.md](docs/m310-npcs.md), [m310-awards.md](docs/m310-awards.md), [sfx-replacement.md](docs/sfx-replacement.md), [m310-meta.md](docs/m310-meta.md).


**M4.1 — extension guide and worked example** is complete. A new campaign can require only `road-rules` and `road-art`; the guide is [docs/extension-guide.md](docs/extension-guide.md) and the runnable example is [examples/river_spin/README.md](examples/river_spin/README.md). River Spin imports no `road-cover` data. `tests/example_spin_check.py` validates the module in isolation and plays its demo.

**M4.2 — final parity ledger and release notes** are complete: [docs/final-parity-ledger.md](docs/final-parity-ledger.md) records supported features, intentional deviations, placeholder inventory and upgrade notes; [docs/release-notes.md](docs/release-notes.md) is the release-facing summary. Current M4.2 gate: **29/29** goldens, **476** tracked files, **264** runtime assets, **12** proof boards, **96** campaign variables, **43** items, **4** sound banks and **0** module-graph issues.

**M4.3 — release-ready modules** are complete. `road-rules`, `road-art` and `road-cover` are versioned **1.0.0**; `scripts/release.sh` builds the three `.rpak` packages, merged `module-index.json` and `SHA256SUMS` into `exports/release/`; `tests/release_check.py` proves a clean module-library install resolves all three; and `scripts/clean_clone_check.sh` runs the full gate from a fresh clone. M4.3 gate: **29/29** goldens, **479** tracked files, **264** runtime assets, **12** proof boards, **96** campaign variables, **43** items, **4** sound banks and **0** module-graph issues.

**M4.4 — optional content expansion** is complete. The 21 placeholder-equivalent catalog entries are replaced by 21 original catalog-only expansion curios; the 19 SFX cues are refreshed as non-temporary replaceable M4.4 originals; and [Orchard Watch](examples/orchard_watch/README.md) is a second runnable spin with a `baskets` variable, HUD readout and guarded `harvest` action. M4.4 gate: **29/29** goldens, **490** tracked files, **264** runtime assets, **12** proof boards, **96** campaign variables, **43** items, **4** sound banks, **0** module-graph issues; full-career 2,484 lines.
**Remaining path:** M3.6.3 hard/timed modes remain deferred under M3.6. Scope and exit criteria: [m3-parity-plan.md](docs/m3-parity-plan.md).

**Board UI & human playability polish:** the campaign uses the `road-art:hearthwood_board` cutout skin with upstream `camera.follow: "room"` + `safe_area_bottom` unobstructed per-room board framing (zero per-area camera overrides, snapping cleanly per room in generated forests via Den **#11863** / **#11879**), subtle 1px inlaid puzzle-grid cell borders with decoy-free floor tiles, full-height upright 4-direction `directional_stills` character figures (including the Wayfinder's glowing Wanderlight wand, via Den **#11862**), board cell click/hover/tether feedback (Den **#11864** / **#11880** + `board.cell_clicked`), rebindable digital controls (`WASD`/Arrows + HUD `← ↑ ↓ →` step buttons, `Space` smart `wand`, `E` `lift`, `F` `fling`, `1`–`4` directional flings, `R` universal context `here`, `G` `gift-near`, `H` `guide`, with HUD button blur and `{ hidden: true }` `help` filtering via Den **#11865**), a 3-tab `Z` **Wayfinder's Almanac & Board Map** overlay (`wayfinder_almanac_overlay`), and a `wayfinder_vitality_hud` bottom meter for live Wanderlight. All upstream UX gaps (**#11862**–**#11865**, **#11879**–**#11880**) are landed and adapted ([docs/feedback.md](docs/feedback.md)). Live playtest screenshots are in [docs/ui-layout.md](docs/ui-layout.md), and `tests/ui_check.py` + `tests/m4-human-controls.script` guard the controls and layout in `scripts/check.sh`.

![Hearthwood Storybook P0 style board](modules/road-art/source/generated/road_p0_style_board.png)

![Hearthwood Storybook P1/M2 sprite batch](modules/road-art/source/generated/road_p1_style_board.png)

![Hearthwood Storybook P2 interior batch](modules/road-art/source/generated/road_p2_style_board.png)

![Hearthwood Storybook P3 neighbour cast](modules/road-art/source/generated/road_p3_style_board.png)

![Hearthwood Storybook P4 terrain families](modules/road-art/source/generated/road_p4_style_board.png)

![Hearthwood Storybook P4 terrain ambience](modules/road-art/source/generated/road_p4_audio_board.png)

![Hearthwood Storybook P5 weather batch](modules/road-art/source/generated/road_p5_weather_board.png)

![M3 proof and parity index](modules/road-art/source/generated/road_m3_parity_board.png)

![Live play with the Hearthwood board UI](modules/road-art/source/live/live_clearing_board.png)

- [Adaptation plan](docs/road-we-took-plan.md) — the tune, the three-module split, Rusty Tales fit, candidate upstream tasks, milestones, and verification.
- [M3 career plan](docs/m3-career-plan.md) — M3 scope, six milestones and task breakdown, also tracked in Asset Studio.
- [M3.7 weather and energy](docs/m3-weather-energy.md) — four weather states, the 400-cap Wanderlight economy, HUD/audio hooks and proofs.
- [M3.5 parity matrix](docs/m35-parity.md) — the 29 behaviour classes, exemplars and proofs, plus the terrain/audio map.
- [M3 certification](docs/m3-certification.md) — accepted M3.6.1 gate results, provenance audit and M3.6.2 publication record.
- [Board UI layout](docs/ui-layout.md) — the board-cutout skin, custom HUD panel, hidden generic panels and live-play screenshots.
- [M3.7–M3.10 parity plan](docs/m3-parity-plan.md) — weather/energy, content breadth, literal behavior, NPC levels/SFX, and the follow-on M4 path.
- [Extension guide](docs/extension-guide.md) — require `road-rules` + `road-art`, ship a new campaign or RPG spin, and run the [River Spin example](examples/river_spin/README.md) and [Orchard Watch example](examples/orchard_watch/README.md).
- [M4.4 content pass](docs/m44-content-pass.md) — expansion curios, refreshed SFX and the Orchard Watch spin.
- [Final parity ledger](docs/final-parity-ledger.md) — supported features, intentional deviations, placeholder inventory and upgrade notes.
- [Release notes](docs/release-notes.md) — the 1.0.0 feature summary, known limits, packaging and clean-clone validation commands.
- [Art & audio direction](docs/art-direction.md) — the original **Hearthwood Storybook** look and the Asset Studio pipeline.
- [Provenance](PROVENANCE.md) — attribution, licensing, and the no-copied-material boundary.
- [Agent guidance](AGENTS.md) — rules for working in this workspace.

## The module stack

| Module | Rusty Tales kind | Role |
| --- | --- | --- |
| `road-rules` | `ruleset` | Campaign-agnostic puzzle-survival mechanics: Wayfinder/Wanderlight, actions and turns, weather costs, grid-piece behaviors, grab/carry/throw traits, group recipes, locks, charms, resources. No story, maps, or art. Currently owns the Wayfinder/Wanderlight core (60 start, 400 cap), the four weather markers plus energy conditions, `rescue_warmth`, Hearth Mark/Timber/Berries/Herbs currencies, the Charm slot and 24 charm items. |
| `road-art` | `assets` | Original Hearthwood Storybook tiles, figures, object sheets, HUD/skin, FX, and audio, plus `source/` generators and style profile. Ships P0 sheets and stills, P1/M2 recipe/village/charm sprites, the P2 interior tileset/furniture, the P3 six-neighbour cast, the P4 six-terrain atlas and six ambient loops, the P5 weather icons and short weather cues, with proof boards. |
| `road-cover` | `campaign` | The Road Not Taken-shaped campaign: 15-year loop, generated forest, town/house hub, lost folk and searchers, shrine, Almanac, NPCs, year handoff, and HUD. Requires `road-rules` + `road-art`. Currently contains One Clearing, the generated Deep Forest, Hearthwood Village, the Wayfinder's Cottage, Hearthwood Graveyard, the forest generator/events and the bounded campaign script. |

The plan recommends **systems parity first**: every mechanic and behavior class gets an exemplar and a test; content breadth (the reference's 218 object types, 91 recipes, 60 custom rooms, etc.) is a separate expansion track. That keeps the bones useful to the RPG spin before we recreate a whole game's worth of content.

## Repository map

```text
tales-puzzler/
  tales.json                     workspace manifest; pairs with rusty-tales 4a4ffab5
  tales.mjs                      paired driver (node tales.mjs tales ... / dev)
  asset-studio.json              Asset Studio project, mounts, palette/style, catalog
  README.md, AGENTS.md, PROVENANCE.md, LICENSE
  docs/
    road-we-took-plan.md         adaptation plan and milestones
    art-direction.md             Hearthwood Storybook direction and asset plan
    m2-systems.md                M2 behavior matrix and proof map
    feedback.md                  upstream gap ledger (filled as tasks are confirmed)
  modules/
    road-rules/                  Wayfinder/Wanderlight, cold/laden, Hearth Charm and slot
    road-art/                    P0 tiles/props/figures, P1/M2 sprites, generators, proofs
    road-cover/                  One Clearing, generated Deep Forest, Hearthwood Village, script
  tests/                         thirty-two golden transcripts + save/load + generator checks
  scripts/check.sh               validate, build, run transcripts + save/load + generation
  local/                         git-ignored Road Not Taken reference copy; never shipped
```

`local/` contains the local reference copy of Road Not Taken and any raw extracts. It stays outside git and is never required to build, validate, or play this workspace. See [PROVENANCE.md](PROVENANCE.md).

## Working in the workspace

Requires the .NET 10 SDK, Node.js 20+, and the pinned `rusty-tales` pairing (the driver fetches it into `.tales/` on first use; for local iteration set `TALES_SOURCE=../rusty-tales`).

Run the whole check locally:

```bash
bash scripts/check.sh

# or step by step
node tales.mjs tales module validate modules/road-cover --modules modules
node tales.mjs tales workspace build .
node tales.mjs tales play --campaign modules/road-cover --modules modules \
  --seed 1 --script tests/m1-clearing.script --fail-on-refusal
```

The three modules are listed in `tales.json` under `authoring.modules` with staging `.tales/staged` and exports `exports`. See [tests/README.md](tests/README.md) for the M1/M2 proof scripts and [docs/m2-systems.md](docs/m2-systems.md) for the behavior map.

## Attribution

*Road Not Taken* is a game by Spry Fox. We make no claim of ownership over its original designs, trademarks, art, text, or audio, and this project is not affiliated with or endorsed by Spry Fox. No original Road Not Taken files are distributed here; see [PROVENANCE.md](PROVENANCE.md) and [LICENSE](LICENSE).
