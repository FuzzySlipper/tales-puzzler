# M3.5 — Behaviour and terrain parity

**Purpose:** keep the full cover's mechanics visible and testable. The reference exposes 29 low-level object-behavior flags; this cover keeps its own 29 behaviour classes, implemented as board physics, campaign systems, or generated-world presentation. The reference flags are calibration, not a quota for literal object flags. Some reference flags map to the same cover class when the cover composes them into one system (for example, move-drop and drop-one are both settled by the fling rules).

## 1. The 29 behaviour classes

| # | Hearthwood class | What it does | Original exemplar / fixture | Proof |
| --- | --- | --- | --- | --- |
| 1 | **Adjacent lift** | `lift` attaches every adjacent liftable piece. | One Clearing acorns and lost folk; `lift`. | `tests/m1-carry-rescue.script` |
| 2 | **Fixed-side carry and fling** | Carried pieces stay on their pickup side; `fling` slides each to its blocker/bound. | One Clearing lift/fling; acorn gate. | `tests/m1-acorns-gate.script` |
| 3 | **Laden carry cost** | Carrying applies Laden, costing 1 Wanderlight per step. | One Clearing lost folk carry. | `tests/m1-carry-rescue.script` |
| 4 | **Cold Snap step cost** | Cold Snap costs 1 Wanderlight per move. | One Clearing step economy. | `tests/m1-clearing.script`; every walk transcript |
| 5 | **Acorn group recipe** | Three connected acorns become a Sapling. | One Clearing acorn group. | `tests/m1-full-loop.script` |
| 6 | **Branch group recipe** | Two connected fallen branches become a Wood Bundle. | Deep Forest generated branch pair. | `tests/m2-full-year.script` |
| 7 | **Berry group recipe** | Two connected berry bushes become a Berry Basket. | Deep Forest generated berry pair. | `tests/m2-full-year.script` |
| 8 | **Group-gated gate** | The Old Gate is passable only with an acorn group of at least 2. | One Clearing gate. | `tests/m1-acorns-gate.script`, `tests/m1-gate-refusal.script` |
| 9 | **Split-key forest lock** | The locked Deep Forest branch opens only with 3 flowers across rooms. | Generated 3×2 forest. | `tests/generator_check.py`, `tests/m2-enter-forest.script` |
| 10 | **Searcher rescue** | A lost neighbour adjacent to a searcher leaves the board and raises Reunited. | One Clearing lost folk + searcher. | `tests/m1-carry-rescue.script`, `tests/m2-full-year.script` |
| 11 | **Shy actor movement** | A shy Mossling hops away when the Wayfinder comes close. | Deep Forest generated critter. | `tests/m2-enter-forest.script` |
| 12 | **Forager actor pursuit** | A Forager Mossling steps toward the nearest fallen branch. | Deep Forest generated forager. | `tests/m2-full-year.script` |
| 13 | **Shrine warmth and memory** | An adjacent shrine restores at least the 60-point shrine reserve, remembers its year and grants the Hearth Charm once; M3.7 moved the Hearth Charm to rescue warmth. | Deep Forest generated shrine. | `tests/m2-full-year.script`, `tests/weather_check.py` |
| 14 | **Charm slot modifier** | Equipping a charm swaps the single charm slot and applies its max-track modifier. | Hearth Charm and the 23 bond charms. | `tests/m2-full-year.script`, `tests/m3-collections.script` |
| 15 | **Charm recovery and hub modifiers** | Regen, carrying, year-end, gift, upgrade and ban-slot charms alter play. | 24-item charm catalog. | `tests/m3-collections.script`, `tests/m3-charms.script` |
| 16 | **Charm acquisition by bond** | Neighbours share one charm per bond level 1–4. | Six neighbours, 24 charms. | `tests/m3-collections.script`, `tests/m3-charms.script` |
| 17 | **Shrine checkpoint return** | A warmed shrine records a year/area/entry; a fall returns with the 60-point reserve and weather/carry state to there (or to the village fallback). | Generated shrine entry + `party.defeat` hook. | `tests/m3-checkpoints.script` |
| 18 | **Year rollover and per-year forest** | Year-end closes a year, carries totals, resets per-year counts and selects the next forest instance. | Deep Forest, `year_1`, `year_2`, … | `tests/m3-year-rollover.script`, `tests/m3-full-career.script` |
| 19 | **Bond talk branch** | Talk moves through hello → warm → yearly text as bond grows. | Hearthwood neighbours. | `tests/m3-relationships.script` |
| 20 | **Gift exchange** | Mark or resource gifts spend one, respect once-per-year and raise bond; favourites add bond. | Hearthwood neighbours. | `tests/m3-collections.script` |
| 21 | **Yearly handoff events** | At year-end every bonded neighbour runs their yearly event. | Hearthwood neighbours. | `tests/m3-yearly-events.script` |
| 22 | **Cottage upgrades** | Three Hearth Mark upgrades unlock the hearth, guest bed and Hearthwood Shelf. | Wayfinder's Cottage. | `tests/m3-home-hub.script` |
| 23 | **Hearth Mark economy** | Year-end pays 2 + reunions + 2 per made piece; marks fund gifts and upgrades. | Hub economy. | `tests/m3-charms.script`, `tests/m3-yearly-events.script` |
| 24 | **Resource conversion** | Wood Bundles, Berry Baskets, planted saplings and reunions become Timber, Berries and Herbs at year-end. | `road-rules` currencies and year-end. | `tests/m2-full-year.script`, `tests/m3-collections.script` |
| 25 | **Trophy and object ban** | 31 trophies each map to one ban target; one slot (plus Patient Row) filters banned kinds from Deep Forest visits. | First Stone + 30 neighbour trophies. | `tests/m3-bans.script` |
| 26 | **Almanac discovery** | Codex entries appear through their own year/place/bond/collection conditions. | Book of Secrets / Almanac. | `tests/m3-graveyard.script`, `tests/m3-retire.script` |
| 27 | **Graveyard and retirement** | The graveyard area, `graveyard` and `retire` actions, early retirement and the year-15 epilogue share one record. | Hearthwood Graveyard, `finishCareer`. | `tests/m3-graveyard.script`, `tests/m3-retire.script`, `tests/m3-full-career.script` |
| 28 | **Terrain family rotation** | The generated forest cycles through Hearthwood, Amberfall, Duskwood, Frostmere, Icehollow and Weaver by year; `deep_forest_terrain` selects the family block with `tile_when`. | P4 atlas, six family dials, ambient bank. | `tests/m3-full-career.script` terrain lines; `tests/terrain_check.py`; `road_p4_style_board.png`, `road_p4_audio_board.png` |
| 29 | **Actor stills and motion** | The Wayfinder, lost folk, searchers and Mosslings use pose-major directional stills; lost folk and searchers animate when carried/rescued and appear in P3 as the town cast. | P0/P3 figure sheets, Deep Forest actors. | `tests/m2-enter-forest.script`, `tests/m2-full-year.script`, P0/P3 boards |

## 2. Reference behaviour calibration index

The reference's 29 object-behavior flags are listed here so the parity matrix can be read against the calibration data without copying it. The right column is the closest Hearthwood class in this cover; the cover composes some of these into one class and expresses a few as campaign systems rather than per-object flags.

| Reference behaviour flag | Closest Hearthwood class |
| --- | --- |
| MoveDrop | 2 Fixed-side carry and fling |
| MutateIf | 5 Acorn group recipe |
| Stalker | 12 Forager actor pursuit |
| MutateWhenPushed | 6/7 Branch/berry group recipes |
| Charge | 3 Laden carry cost |
| Potion | 14 Charm slot modifier |
| EatAndPoop | 6/7 Branch/berry group recipes |
| MutateAfter | 18 Year rollover and per-year forest |
| NPC | 19 Bond talk branch |
| SwapOnStalkerMove | 14 Charm slot modifier (equip swap) |
| RandomMove | 11 Shy actor movement |
| PredictableMove | 12 Forager actor pursuit |
| Pusher | 2 Fixed-side carry and fling |
| TeleportSelf | 17 Shrine checkpoint return |
| ViewCredits | 27 Graveyard and retirement |
| ChatterOnEnter | 21 Yearly handoff events |
| FlyAndSnatch | 10 Searcher rescue |
| WalkOnWeb | 8 Group-gated gate |
| Web | 9 Split-key forest lock |
| SwapWhenPushed | 14 Charm slot modifier (equip swap) |
| KidAnimation | 29 Actor stills and motion |
| Grave | 27 Graveyard and retirement |
| NPCGrave | 27 Graveyard and retirement |
| Mayor | 19 Bond talk branch (Hearthkeeper Marlow) |
| Doctor | 19 Bond talk branch (Juniper) |
| Rescue | 10 Searcher rescue |
| Ice | 28 Terrain family rotation (Frostmere/Icehollow; Cold Snap) |
| GrabOne | 1 Adjacent lift |
| DropOneAsFreeMove | 2 Fixed-side carry and fling |

## 3. Terrain families

| Hearthwood family | Years | Tileset family block | Palette remap | Ambient clip |
| --- | --- | --- | --- | --- |
| Hearthwood | 1–2 | block 0 | original | `amb_hearthwood.wav` |
| Amberfall | 3–5 | block 1 | golden autumn | `amb_amberfall.wav` |
| Duskwood | 6–8 | block 2 | blue-violet dusk | `amb_duskwood.wav` |
| Frostmere | 9–11 | block 3 | pale frost / teal | `amb_frostmere.wav` |
| Icehollow | 12–14 | block 4 | blue-grey cave ice | `amb_icehollow.wav` |
| Weaver | 15 | block 5 | berry-violet weave | `amb_weaver.wav` |

- **Art:** `modules/road-art/tiles/road_tiles_p4.png` is a 96-frame, 32×32 atlas generated by `generate_p4.py`; its palette remaps live in `modules/road-art/source/terrain_families.json`. The P4 review board is `road_p4_style_board.png`.
- **Runtime selection:** `tileset_terrain.json` maps the generated forest glyphs to the atlas and uses `tile_when` on `campaign.var.terrain_family` to pick a family block. The forest generator emits `deep_forest_terrain`.
- **Audio:** six deterministic four-second WAV loops are generated by `generate_audio.py`, grouped as `road-art:terrain_ambience` (sound bank) and used as the generated forest's ambient loop. The P4 audio board is `road_p4_audio_board.png`.
- **Proof:** `tests/terrain_check.py` verifies the sheet geometry, all six `tile_when` family conditions, the forest wiring, the bank's six clips, and every WAV's format and four-second length. `m3-full-career` prints the active terrain before each year-end and covers all six families in the 15-year career.

## 4. Validation

`bash scripts/check.sh` runs module validation, workspace build, 19 seeded golden transcripts (including the 15-year terrain run), save/load checks, the 8-seed forest check, the terrain/audio check and the provenance audit. The style profile remains valid and the P4 batch uses the locked thirteen-colour palette. The matrix is rendered as [road_m3_parity_board.png](../modules/road-art/source/generated/road_m3_parity_board.png) by `generate_m3_parity.py`; accepted certification results are in [m3-certification.md](m3-certification.md).
