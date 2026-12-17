# Upstream feedback & gaps

This ledger records Rusty Tales primitives that **Road We Took** needs, the Den task that tracks each one, and the landing commit once it is available. The five candidates below were confirmed against `rusty-tales` at `be8c4141` and filed in Den project `rusty-tales` (`rusty-goldbox`) on 2026-12-15:

| Candidate | Blocker | Task | Landed | Adapted |
| --- | --- | --- | --- | --- |
| A | Grid occupants: move, carry, throw, collide, persist, render | Den **#11790** | `415b626e` | One Clearing board: blocking pieces, `attach_object`/`slide_object`/`destroy_object`/`spawn_object`, TS `lift`/`fling`, save/load check. |
| B | Connected-group predicates, group recipes, group-gated passability | Den **#11792** (depends on #11790) | `5aa28ad3` | Gate cell `passable_when: has_group('acorn', 2)`; 3-acorn group recipe in `turn.after`; refusal when the group is absent. |
| C | Per-action exploration turn clock and hook | Den **#11791** | `415b626e` | `turn_mode: "per_action"`; `turn.after` drives the HUD turn counter and reactions; refusal proof shows no turn spent. |
| D | Turn-based exploration actor behaviors | Den **#11793** (depends on #11790, #11791) | `5aa28ad3` | Deep Forest emits Mossling actors with `movement: "script"`, `acts_every_turns: 2` and `initial_state: "shy"`; `actor.turn` moves them away when the Wayfinder gets close. |
| E | Seeded object placement, budgets, and lock/key world generation | Den **#11794** (depends on #11790, #11792) | `feaf87af` | `forest_world` generator: 3×2 `room_grid`, weighted `populate` pool, 3-flower `key_group` spread across 2 rooms before a locked gate, emitted objects/actors, entry/exit, and an 8-seed playability check. |

`tales.json` is re-pinned to `c7d095f0063a9d42e1951fd374f0324b96c69fe5`, which contains all five tasks, the `#11802` and `#11808` fixes, the M3.8–M3.10 primitives, the console-help/localNav QA fixes, and `campaign.controls` custom keybindings (`#11859`). All earlier filed gaps are adapted; four human-UI/overhead-board follow-up tasks (`#11862`–`#11865`) are tracked below.

## Follow-up gap found during M2

| Gap | Task | Landed | Current adaptation |
| --- | --- | --- | --- |
| After the first runtime generator teleport, module script commands and hooks stop working for the rest of the run (a generated area rebuilds the campaign's ruleset without its `Scripts` set) | Den **#11802** | `5ca46115` | Fixed. The baked fallback was removed; `enter_forest` is generator-backed again and the golden suite plus the eight-seed generator check pass. |

## Follow-up gap found during M3.4

| Gap | Task | Landed | Current adaptation |
| --- | --- | --- | --- |
| A `party.defeat` respawn triggered by an `each_step`/`each_turn` damage operation is restored by `PartyStatus.TryRespawn` and then overwritten to 0 by the trailing `Sync(character, creature)` in `SceneOperations.Apply`; the party remains at 0 at the checkpoint. | Den **#11808** | `be1002ef` | Fixed. The campaign restores the 60-point reserve, weather marker and carrying conditions from the post-respawn `party.defeated` event with `set_track`; `pending_restore` and its `turn.after` workaround are gone. `m3-checkpoints` still proves freeze, shrine return, weather and continued movement. |

## QA follow-up: console help and localNav fixes (acce7cf8)

| Upstream change | Landing | Use in `tales-puzzler` |
| --- | --- | --- |
| `help` and `observe --section commands` list module script commands; `help <topic>` forwards to the campaign | `7f2ac948`, `acce7cf8` | Makes `lift`, `fling` and the other `road-cover` commands discoverable from the live console. |
| `localNav` respects blocking `BoardObject`s; wording is `objects (move adjacent)` | `7f2ac948`, `acce7cf8` | Clearing directions now show blocked-by-object readouts instead of false `open` directions. |

Re-pinned to `acce7cf8`. As module-side follow-ups for the blind-playtest reports, the One Clearing signpost, acorn and Lost Folk look descriptions mention `lift`/`fling` and explain that Lost Folk are carried, not spoken to. A second re-test added a live `Carrying` HUD readout (with the side of each carried piece), carrying-aware `lift` refusal text, gate directions in the signpost and a `Clearing Gates` Almanac entry shown after the first clearing is complete, and a Mossling look hint. A third re-test added direction-typed `fling` (no direction keeps the pickup-side slide), mirrored `Carrying` into the standard campaign HUD for CLI `journal`/`observe`, moved blocking formula spawns off clearing gate approaches (with lift-aside guidance), and clarified the north gate as a two-acorn dead end.

## M3.8 prep: primitives adopted or queued from 7f0280e8

| Primitive | Use in `tales-puzzler` |
| --- | --- |
| `set_track` | `setWanderlight` now sets the track directly; it replaces the manual heal/damage delta branch and automatically participates in non-combat defeat checks. |
| `party.defeated` + `#11808` fix | Checkpoint energy and weather/carry restoration run after the upstream respawn, so the old `pending_restore`/`turn.after` completion hook is retired. |
| `area.entered` | Deep Forest/village/graveyard discovery flags and banned-object pruning run once on entry instead of every turn; ban changes prune the current forest immediately. |
| `read("vars.*")` | Static and dynamic campaign-variable reads in the campaign scripts use the typed direct reader instead of repeated expression parsing; only the `rescue_warmth` derived-stat expression remains. |
| `board.object_slid`, in-place `set_object_state`, `script_state`/`script_number`/`script_flag`, signals, `play_sound`/`spawn_fx`, area-object verbs | Queued for M3.8–M3.10. Existing `ui_*` mirrors stay for now because the custom board panel reads script state while campaign variables remain the canonical rules/event state; new award/secret state will use compact script-state fields once those systems exist. |

## Human playability & overhead board UX gaps (c7d095f0)

Confirmed during human-playability review on `c7d095f0` and filed in Den project `rusty-tales` (`rusty-goldbox`):

| Gap | Task | Current adaptation in `tales-puzzler` |
| --- | --- | --- |
| `DirectionalStillsFigures` hardcodes `BillboardMode.Cylindrical` instead of honoring `FigureBillboard.Facing`, foreshortening 4-direction characters to ~31% height (`cos 72°`) next to full-height spherical props in overhead view | Den **#11862** | Adapted module-side: character sprite sheets (`*_stills`) in `modules/road-art/assets.json` now use 2-frame `BillboardFigure` sheets (`frames: [0, 4]`), which honor `FigureBillboard.Facing` (`BillboardMode.Spherical`) and render at 100% upright height. Can switch back to 4-direction `directional_stills` once `#11862` lands. |
| Default overhead `WorldCamera` centers `10×8` boards behind floating bottom `center_hud` panels in `widescreen_bar` and zooms out across multi-room `room_grid` generated areas instead of snapping per room | Den **#11863** | Adapted module-side: fixed `10×8` board areas declare `"camera": { "preset": "overhead", "ortho_size": 10.7, "target": [5.0, 0.0, 5.45] }` so every row clears the bottom HUD, and `campaign.camera` sets single-room overhead zoom (`ortho_size: 9.8`) for generated forests without emitting Journal `WorldCameraFact` noise. |
| Clicking an overhead board cell logs raw `camera cell` debug telemetry instead of stepping/inspecting; party-attached pieces lack a visual tether/ring in `SceneView`; runtime `DynamicWorldObject`s are omitted from `SessionProjection.objects` / `look` | Den **#11864** | Adapted module-side: added on-screen 1-square step buttons (`← ↑ ↓ →`), smart `wand` (`Space`), `lift` (`E`), `fling` (`F`), directional flings (`1`–`4`), universal context action `here` (`R`), `gift-near` (`G`), `guide` (`H`), and the `Z` **Wayfinder's Almanac & Board Map** overlay (`source: "board"`), which lists live held pieces, connected groups, actors, and all board pieces (including dynamic spawns) with `[x, y]` and `Inspect` buttons. |
| Clicking a non-modal HUD panel action button leaves `<button>` focused so `Space` re-clicks the button in turn-based play; `{ hidden: true }` module script commands still appear in console `help` | Den **#11865** | Marked internal fixture/catalog commands (`npc-trial`, `behavior-garden`, `literal-behaviors`, `literal-behavior`, `object-traits`) with `{ hidden: true }` ready for upstream `help` filtering; exposed both keyboard hotkeys (`Space`, `E`, `F`, `1`–`4`, `R`, `G`, `Z`) and matching HUD buttons. |
