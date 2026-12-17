---
title: M3.8.1 — Content coverage ledger
type: note
status: active
tags: [m3.8, parity, content, ledger, coverage]
summary: Mapping the reference calibration counts and classes to original Hearthwood content targets for M3.8.
---

# M3.8.1 — Content coverage ledger

**Status:** complete; machine-readable source at [coverage.json](../modules/road-cover/source/content/coverage.json).

The reference calibration corpus was used only to count classes and dimensions. No reference names, descriptions, recipes, room layouts, object definitions, pixel art or audio are copied. Every Hearthwood row below is original content to be authored in the M3.8.2–M3.8.5 batches.

## Calibration → Hearthwood target

| Dimension | Reference calibration | Hearthwood target |
| --- | ---: | --- |
| Object types | 218 (with 21 placeholder equivalents) | 218 original entries: 197 authored + 21 expansion curios (M4.4 replaced the 21 placeholder-equivalents) |
| Formula classes | 91 | 91 original formula definitions with the class split below |
| Room equivalents | 60 custom rooms | 60 original room plans, all 6×8, ten per terrain family |
| Secret/discovery entries | 122 | 122 original secret object/discovery entries (a flagged subset of the catalog) |
| Effect pool | 42 | 42 original effect entries with yearly and career caps |
| Generated world | 3×3 worlds in the reference year tables | A 3×3 Hearthwood generated world target; the existing 3×2 year-1 career forest remains the regression slice |

## Object families (218 total)

| Hearthwood family | Count |
| --- | ---: |
| Flora | 24 |
| Fauna | 20 |
| Lost folk and searchers | 14 |
| Village and home props | 24 |
| Food and forage | 18 |
| Crafted goods and tools | 20 |
| Charms and trophies | 16 |
| Terrain, weather and landmarks | 16 |
| Secrets and curios | 45 |
| Expansion curios (M4.4) | 21 |
| **Total** | **218** |

`secret_entries: 122` is a flag on 122 catalog entries drawn from the 197 authored entries; the 21 expansion curios are not counted as secret entries. Every catalog entry must carry an id, original name/description, family, tags, art reference, and spawn constraints (terrain family, year range, weight/caps, blocking/movable states). Placeholder-equivalents are marked in the source and in provenance.

The authoring source will be [source/content/objects.json](../modules/road-cover/source/content/objects.json); the campaign's generated content file is rebuilt from it so the engine has typed, data-first access.

## Formula classes (91 total)

The 91 formulas preserve the reference's ingredient-count and feature-class shape while using Hearthwood ingredients and products:

| Class measure | Target |
| --- | ---: |
| Single-ingredient formulas | 28 |
| Two-ingredient formulas | 55 |
| Three-ingredient formulas | 8 |
| Ingredient slots | 162 |
| Catalyst ingredient slots | 45 |
| Remote / non-touching ingredient slots | 26 |
| Priority (`first_n`) formulas | 14 |
| Multi-cell ingredient formulas | 4 |

Combination classes: plain 38; catalyst-only 26; catalyst+remote 9; catalyst+remote+priority 6; remote-only 4; catalyst+priority 4; remote+priority 4. Catalyst ingredients are present for the match but are not consumed by a conversion. Remote ingredients do not need to touch the primary cluster; multi-cell formulas use a footprint object from the catalog. Priority formulas match before later formulas in the same pass.

The generic evaluator will consume one board grouping query per turn and the recipe table, giving all 91 formulas the same data-first path.

## Room plans (60 total)

| Room class | Target |
| --- | ---: |
| Grid | 6×8 for all 60 |
| Terrain families | 6 families × 10 rooms |
| Lockless rooms | 3 |
| Rooms with a closed side | 43 |
| `no_weather` rooms | 8 |
| `dont_teleport_objects_in` rooms | 7 |
| Career placement caps | 1 × 52 rooms; 2 × 3; unlimited × 3; 3 × 1; 10 × 1 |

Each room plan carries an original grid, object legend, lock legend, difficulty range, terrain family, and its placement/weather flags. The plans are authored in [source/content/rooms.json](../modules/road-cover/source/content/rooms.json) and are the room-template pool for the 3×3 world generator.

## Secrets, effects and worlds

- **Secrets (122):** the 122 flagged object entries become discovery entries with Hearthwood discovery conditions, a yearly/career cap, and a text readout. Discovery is inspectable through a text command and the Almanac/journal path.
- **Effects (42):** families are bond 10, weather 6, resource 8, charm 6, curiosity 6 and legacy 6. Each entry has conditions, per-year and per-career caps, and an original narrative result. The effect pass runs at the year handoff.
- **Worlds (3×3):** the target is a nine-room generated Hearthwood world with connected rooms, key/lock gates, budgeted pools, and deterministic seeds. The existing 3×2 `forest_world` career forest stays the full-career regression slice; the 3×3 world is proven separately and can be promoted into the yearly campaign in a later content pass.

## Review and acceptance

- Object batch: **M3.8.2 complete; M4.4 replaced placeholders.** The 218-entry catalog is in [objects.json](../modules/road-cover/source/content/objects.json), with 194 generated icons, 24 reused accepted sprites, 21 M4.4 expansion curios (replacing the earlier 21 placeholder-equivalents), 122 secret flags, four multi-cell footprints, tags and spawn constraints. Art review board: [road_m38_object_catalog.png](../modules/road-art/source/generated/road_m38_object_catalog.png).
- Formula batch: **M3.8.3 complete.** [formulas.json](../modules/road-cover/source/content/formulas.json) holds 91 original formulas with the exact class counts in this ledger, including the reference quantity-class distribution. The generic evaluator in `scripts/recipes.ts` uses one `board_groups("", 1)` query, includes the three legacy group recipes as formula_001–formula_003, and is exposed through `catalog formulas` / `catalog formula`; `tests/m38-formulas.script` is the text-command proof and `tests/m38_formula_check.py` exercises all four multi-cell exemplar classes through the real evaluator. The new formulas use generated M3.8 ingredients so the legacy goldens remain stable until the M3.8.4 content worlds place those ingredients.
- Room/world batch: **M3.8.4 complete.** [rooms.json](../modules/road-cover/source/content/rooms.json) holds 60 original 6×8 plans with the exact family, flag, year and career-cap counts above; [hearthwood_3x3.json](../modules/road-cover/generators/hearthwood_3x3.json) carves a 3×3 grid, stamps nine room plans from the pool, places key objects and formula-example pieces under budgets, and requires a reachable key group before the locked exit. The hidden `content-world` command opens the generated instance through an inline teleport event; `m38_world_check.py` proves 12 year-one and 8 year-two seeds with real blocking-object reachability, and `save_load_check.py` round-trips the generated area after the formula engine has changed its object state. A visual review board is [road_m38_room_plans.png](../modules/road-art/source/generated/road_m38_room_plans.png).
- Secret/effect batch: **M3.8.5 complete.** [secrets.json](../modules/road-cover/source/content/secrets.json) maps all 122 flagged catalog objects to Hearthwood discovery entries with area/adjacent/carry conditions, 1/1 caps and text readouts; [effects.json](../modules/road-cover/source/content/effects.json) holds the 42 effects in the 10/6/8/6/6/6 families with year/terrain/weather/ownership conditions, yearly/career caps and bond/energy/resource/charm/secret/trophy outcomes. The `discover`, `secrets`, `secret`, `effects` and `effect` commands are proved by `m38-secrets.script`; discoveries write journal/history and unlock the Secret Almanac codex entry. Effects run at `year-end` and write narrative journal entries; `m38_effect_check.py` confirms all 42 trigger in the 15-year full-career transcript without exceeding career caps.
- Breadth proof gate: **M3.8.6 complete.** `bash scripts/check.sh` passes module validation/build, **22/22** seeded transcripts, save/load (including the generated 3x3 world and its formula-mutated object state), 8-seed forest generation, 12 year-one plus 8 year-two content-world seeds with real reachability, formula/multicell evaluation, all-42-effect full-career coverage, terrain/audio, weather/energy, provenance and UI checks. Current state: **409** tracked files, **249** runtime assets, **10** proof boards, **71** campaign variables, module graph **0 issues**.
- Internal review: counts, class splits, totals and family sums were checked against the source JSON and the calibration notes; no reference payloads are tracked.
- `tests/m38_check.py` will assert this ledger, then grow into the breadth proof gate: catalog counts, formula classes, room counts, secret/effect counts, generator seeds, reachability, save/load and provenance.
- M3.8.2–M3.8.5 kept these counts green; M3.8.6 closed the milestone with the full gate.
