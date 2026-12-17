---
title: Provenance, Attribution & Licensing
type: policy
status: active
tags: [provenance, licensing, attribution, ip-hygiene]
summary: Spry Fox attribution, MIT license scope, git-ignored reference corpus, and the original-material ledger for Road We Took.
pinned: true
---

# Provenance, attribution & licensing

## 1. Attribution to Spry Fox

**Road We Took** is an unofficial, open-source tribute and technical demonstration inspired by **Spry Fox's Road Not Taken** (2014).

- Spry Fox owns all original Road Not Taken designs, trademarks, visual designs, text, sounds, music, and other intellectual property.
- This repository makes no claim of ownership over Road Not Taken or Spry Fox's work and is neither affiliated with nor endorsed by Spry Fox.
- In the spirit of a respectful musical cover, we attribute the game's mechanics and structure to Spry Fox while supplying our own Rusty Tales implementation, writing, art, audio, and interface.

## 2. Licensing and content boundaries

| Content | Shipped in git? | License / provenance |
| --- | :---: | --- |
| Repository code, tools, scripts, test harnesses, docs, bounded TypeScript | Yes | **MIT** ([LICENSE](LICENSE)) |
| Authored game data in `modules/road-rules/` and `modules/road-cover/` (rules, maps, recipes, quests, original writing) | Yes | **MIT** for our authored representation; mechanical inspiration attributed to Spry Fox's Road Not Taken |
| Original art, UI, audio, fonts, and generated assets in `modules/road-art/` | Yes | **MIT** — newly authored original renditions; no original Spry Fox pixels, audio, or text |
| Third-party open assets, if any are later adopted | Yes, with notice | Original license retained and recorded in the ledger below |
| The local Road Not Taken install, extracted data, decompiled source, and research notes | **Never** (`local/`, git-ignored) | Local calibration reference only; never required to build, validate, or play |

The local reference corpus is not part of the project's source. A fresh clone must build and play without it.

## 3. Original-material ledger

Assets and content families are added here as they are accepted. At the planning stage there are no shipped game assets or modules yet.

| Family | Path | Source / method | Status |
| --- | --- | --- | --- |
| Workspace docs and scaffold | `README.md`, `AGENTS.md`, `docs/`, `tales.json`, `asset-studio.json` | Authored for this repository | Present |
| Rules definitions | `modules/road-rules/core.json`, `items.json` | Original Wayfinder/Wanderlight core (60 start, 400 cap), four weather markers and three energy conditions, `rescue_warmth` derived stat, Hearth Mark/Timber/Berries/Herbs currencies, Charm slot and 24 original charm items; no reference JSON committed | Present |
| Cover campaign data and writing | `modules/road-cover/` | Original campaign, Wayfinder NPC, Hearthwood tilesets, One Clearing, Hearthwood Village, Wayfinder's Cottage, Hearthwood Graveyard, generated Deep Forest, variables, HUD, figures, generator/events, checkpoints, retirement/graveyard records, weather progression, weather cue bindings and codex; no reference maps or text | Present |
| M1/M2 board logic and actors | `modules/road-cover/scripts/{catalogs,weather_energy,recipes,behaviors,board_actions,village_meta,actors}.ts` | Original bounded TypeScript composing A–D primitives: lift-all/fixed-side fling, reunion, acorn/branch/berry recipes, shy and forager Mossling turns, shrine/charm glue, turn mirror, year-end summary, collection/checkpoint/retirement commands and hooks; split by responsibility for M3.8 scaling | Present |
| M3.3 resources, charms and trophies | `modules/road-rules/items.json`, `modules/road-cover/{variables.json,campaign.json}`, `modules/road-cover/scripts/*.ts` | Original resource flow, 24 charm items, 31-trophy catalog and acquisition tables, object-ban state/filter, collection commands and HUD/Almanac entries; no copied reference data or text | Present |
| M3.4 Almanac, checkpoints and legacy | `modules/road-cover/{variables.json,campaign.json,generators/forest_world.json,areas/hearthwood_graveyard.json}`, `modules/road-cover/areas/hearthwood_village.json`, `modules/road-cover/scripts/*.ts` | Original discovery entries, generated shrine checkpoint entry, party-defeat return hook and post-respawn restoration, graveyard area, retirement/early-retire epilogues and text commands; no copied reference data or text | Present |
| P4 terrain families | `modules/road-art/tiles/road_tiles_p4.png`, `modules/road-art/source/terrain_families.json`, `modules/road-art/source/generated/generate_p4.py`, `source/generated/road_p4_style_board.png` | Original 96-frame atlas generated from the project's own P0 tile drawings with six locked-palette remaps; no copied terrain pixels | Present |
| P4 terrain ambience | `modules/road-art/audio/amb_{hearthwood,amberfall,duskwood,frostmere,icehollow,weaver}.wav`, `modules/road-art/audio.json`, `source/generated/generate_audio.py`, `source/generated/road_p4_audio_board.png` | Original deterministic four-second WAV loops generated from integer-cycle tones and envelopes; one bank covering all six families | Present |
| M3.6 certification and parity review | `docs/m3-certification.md`, `modules/road-art/source/generated/generate_m3_parity.py`, `source/generated/road_m3_parity_board.png`, `tests/provenance_check.py` | Original audit summary, generated parity/proof index board derived from the project's own matrix, and a fresh-clone-safe static provenance checker; no copied reference material | Present |
| M3.7 weather and energy | `modules/road-cover/scripts/*.ts`, `modules/road-cover/weather_audio.json`, `modules/road-cover/panels.json`, `modules/road-rules/core.json`, `modules/road-rules/items.json`, `docs/m3-weather-energy.md`, `tests/weather_check.py` | Original four-state weather progression, energy conditions/cap, rescue-warmth charm rebalance, weather command, HUD icon/meter bindings and deterministic proofs; calibration numbers only, no copied reference payloads | Present |
| M3.8.1 content coverage ledger | `docs/m38-coverage.md`, `modules/road-cover/source/content/coverage.json`, `tests/m38_check.py` | Original calibration-to-Hearthwood coverage mapping and ledger assertions: 218 object entries (21 placeholder-equivalents), 91 formula classes, 60 room plans, 122 secrets, 42 effects and a 3x3 world target; no reference payloads | Present |
| M3.8.5 secrets and effect pool | `modules/road-cover/source/content/{secrets.json,generate_secrets.py,effects.json,generate_effects.py}`, `modules/road-cover/scripts/{content_data.ts,secrets_effects.ts,board_actions.ts}`, `modules/road-cover/{module.json,variables.json,campaign.json}`, `tests/{m38-secrets.script,m38_effect_check.py,m38_check.py}` | Original 122 secret/discovery entries keyed to the 122 flagged catalog objects (area/adjacent/carry conditions, 1/1 caps, text readouts) and 42 year-handoff effects in the required 10/6/8/6/6/6 families with conditions, yearly/career caps and original narrative results; generic evaluator with journal/history entries, discover/secrets/effects text commands, Almanac codex unlock, and full-career proof that all 42 effects trigger within career caps. No reference payloads. | Present |
| M3.8.4 room plans and 3x3 content world | `modules/road-cover/source/content/{rooms.json,generate_rooms.py,generate_world.py}`, `modules/road-cover/fragments/m38_rooms.json`, `modules/road-cover/generators/hearthwood_3x3.json`, `modules/road-cover/scripts/catalog.ts`, `modules/road-cover/variables.json`, `modules/road-art/source/generated/{generate_m38_rooms.py,road_m38_room_plans.png}`, `tests/{m38_check.py,m38_world_check.py,save_load_check.py}` | Original 60-plan pool of 6x8 interiors (10 per terrain family; 43 closed sides, 8 no-weather, 7 no-object-teleport, 3 lockless; career caps 52/3/1/1/3), 40 year-one plans, a 3x3 room-grid generator with stamped plans, budgeted object pools, a key-group lock and locked exit, hidden text-command access, deterministic seed/reachability proof, and a saved content-world object state round trip. Review board generated from the same plan pool. No reference layouts or payloads. | Present |
| M3.8.3 formula catalog and engine | `modules/road-cover/source/content/{formulas.json,generate_formulas.py}`, `modules/road-cover/scripts/{content_data.ts,recipes.ts,catalog.ts}`, `tests/m38-formulas.script`, `tests/m38_formula_check.py`, `tests/m38_check.py` | Original 91-formula Hearthwood catalog matching the calibration class shape (28/55/8 ingredient counts, 45 catalyst, 26 remote, 14 priority, 4 multi-cell) with original quantities/ingredients/products; generic one-query evaluator and catalog text readouts. No reference payloads. | Present |
| M3.8.2 object catalog and icon batch | `modules/road-cover/source/content/{objects.json,generate_objects.py,generate_content_data.py}`, `modules/road-cover/scripts/{content_data.ts,catalog.ts}`, `modules/road-art/objects/m38/*.png`, `modules/road-art/source/generated/generate_m38_objects.py`, `source/generated/road_m38_object_catalog.png`, `tests/m38_check.py`, `tests/m38-catalog.script` | Original 218-entry Hearthwood object catalog (194 generated one-frame 32x32 figure sheets plus 24 reused accepted sprites; 21 placeholder-equivalents, 122 secret entries, four multi-cell footprints), tags and spawn constraints; generated into typed campaign data and proved through the catalog text command. No reference payloads. | Present |
| M3.8 prep — upstream 7f0280e8 and script split | `tales.json`, `modules/road-cover/scripts/*.ts`, `docs/feedback.md` | Re-pinned the workspace to Rusty Tales `7f0280e8`; retired the Den #11808 respawn workaround with `party.defeated` + `set_track`; adopted `area.entered` and `read("vars.*")`; split campaign TypeScript by responsibility and reduced the three group recipes to one `board_groups("", 2)` query per turn. No new reference material. | Present |
| P5 weather icons and cue audio | `modules/road-art/ui/weather_{cold_snap,still_air,deep_snow,blizzard}.png`, `modules/road-art/audio/sfx_weather_{cold_snap,still_air,deep_snow,blizzard}.wav`, `modules/road-art/source/generated/generate_weather.py`, `source/generated/road_p5_weather_board.png` | Original deterministic 32px icons and 0.9-second generated cues in the locked palette; weather sound cues bind them to the conditions; review board generated from the same batch | Present |
| Board UI layout and live-play captures | `modules/road-art/skin_board.json`, `modules/road-cover/panels.json`, `docs/ui-layout.md`, `modules/road-art/source/live/live_*.png`, `tests/ui_check.py` | Original full-bleed board layout extending the project's Hearthwood skin, declarative center HUD, and live captures from the project's own playtest host; no reference UI or media | Present |
| Deep Forest generator | `modules/road-cover/generators/forest_world.json`, `events/forest.json` | Original 3×2 forest recipe: room grid, flower key group before the locked room, weighted object/actor pools, deterministic 8-seed playability check. Runtime generation is used directly through the `#11802` fix. No reference maps or extracted data. | Present |
| P0 tiles and props | `modules/road-art/tiles/road_tiles_p0.png`, `modules/road-art/objects/road_props_p0.png`, `modules/road-art/objects/props/*.png` | Deterministically generated by `generate_p0.py`; the individual prop sheets are cropped from that atlas by `derive_p0_frames.py`; no reference pixels | Present |
| P0 figures | `modules/road-art/sprites/road_figures_p0.png`, `modules/road-art/sprites/*_stills.png` | Same generator; original Wayfinder, lost folk, searcher and critter designs at 32×48. The per-character `directional_stills` sheets are pose-major reorders by `derive_p0_frames.py`, used by the Wayfinder class figure and preview characters. | Present |
| P0 interface | `modules/road-art/ui/*.png`, `modules/road-art/skin.json` | Original Hearthwood panel/frame/button and Wanderlight icon generated by `generate_p0_ui.py` from the locked palette; no reference UI | Present |
| P1/M2 sprite batch | `modules/road-art/objects/props/{wood_bundle,berry_basket,well,bench,cottage}.png`, `modules/road-art/ui/icon_hearth_charm.png`, `source/generated/road_p1_style_board.png` | Deterministically generated by `generate_p1.py` from the same locked Hearthwood palette; recipe outputs, village hub props and the first charm, reviewed on the P1 board | Present |
| P2 interior batch | `modules/road-art/tiles/road_interior_p2.png`, `modules/road-art/objects/props/{bed,hearth,table,shelf}.png`, `source/generated/road_p2_style_board.png` | Deterministically generated by `generate_p2.py` from the same palette; original cottage interior tiles, furniture and 10×8 home mockup, reviewed on the P2 board | Present |
| P3 neighbour cast | `modules/road-art/sprites/{marlow,tansy,bram,elowen,rowan,juniper}_stills.png`, `source/generated/road_p3_style_board.png` | Deterministically generated by `generate_p3.py`; six directional still sheets derived from our P0 searcher silhouette with role palettes, original names, roles and dialogue, reviewed on the P3 board | Present |
| P0 style board | `modules/road-art/source/generated/road_p0_style_board.png` | Same generator; review/document proof, not a runtime asset | Present |
| Tests, goldens, and scripts | `tests/`, `scripts/` | Twenty-two original seeded transcripts, save/load checks (including generated areas, the 3x3 content world, formula-mutated object state and mid-career), 8-seed forest and 12/8 content-world generator checks, terrain/audio and weather/energy checks, M3.8 catalog/room/formula/effect proofs, provenance audit, bespoke UI layout check and validation runner | Present |

## 4. Reference-use notes

- The local copy is the final PC build lineage (build 741). Its `mods/mod1` sample is an older build 688 snapshot with stale localization; the SWF's embedded 741 configs are the calibration source where they differ. The P0 art and Wayfinder/Wanderlight rules are original; no numbers, names or text from those configs are shipped.
- Reference configs use JSON-with-comments and a legacy `config.json`; the live definitions are `config_basics.json` and `config_objects.json`. None of those files are committed.
- Town, house, and tutorial layouts are not fully represented in the reference's data files. Our hub and tutorials are original designs performing the same functions, not copies of those layouts.
- No reference pixels, audio samples, fonts, names, map layouts, or verbatim strings enter the repository.

## 5. No third-party material

At this stage the repository contains no third-party art, audio, code, or data beyond the Rusty Tales tooling referenced through `tales.json`.
