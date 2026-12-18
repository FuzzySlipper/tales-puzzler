# Upstream feedback & gaps

This ledger records Rusty Tales primitives that **Road We Took** needs, the Den task that tracks each one, and the landing commit once it is available. The five candidates below were confirmed against `rusty-tales` at `be8c4141` and filed in Den project `rusty-tales` (`rusty-goldbox`) on 2026-12-15:

| Candidate | Blocker | Task | Landed | Adapted |
| --- | --- | --- | --- | --- |
| A | Grid occupants: move, carry, throw, collide, persist, render | Den **#11790** | `415b626e` | One Clearing board: blocking pieces, `attach_object`/`slide_object`/`destroy_object`/`spawn_object`, TS `lift`/`fling`, save/load check. |
| B | Connected-group predicates, group recipes, group-gated passability | Den **#11792** (depends on #11790) | `5aa28ad3` | Gate cell `passable_when: has_group('acorn', 2)`; 3-acorn group recipe in `turn.after`; refusal when the group is absent. |
| C | Per-action exploration turn clock and hook | Den **#11791** | `415b626e` | `turn_mode: "per_action"`; `turn.after` drives the HUD turn counter and reactions; refusal proof shows no turn spent. |
| D | Turn-based exploration actor behaviors | Den **#11793** (depends on #11790, #11791) | `5aa28ad3` | Deep Forest emits Mossling actors with `movement: "script"`, `acts_every_turns: 2` and `initial_state: "shy"`; `actor.turn` moves them away when the Wayfinder gets close. |
| E | Seeded object placement, budgets, and lock/key world generation | Den **#11794** (depends on #11790, #11792) | `feaf87af` | `forest_world` generator: 3×2 `room_grid`, weighted `populate` pool, 3-flower `key_group` spread across 2 rooms before a locked gate, emitted objects/actors, entry/exit, and an 8-seed playability check. |

`tales.json` is re-pinned to `4a4ffab56554fd0540ade5f661e33f747325c589`, which contains all five A–E tasks, `#11802`, `#11808`, M3.8–M3.10 primitives, console-help/localNav QA fixes, `campaign.controls` (`#11859`), the overhead board UX batch (`47500817`, Den **#11862**–**#11865**), and both follow-up fixes (`4a4ffab5`, Den **#11879**–**#11880**). All filed gaps are landed and adapted.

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

## Human playability & overhead board UX gaps (`47500817`, `4a4ffab5`)

Confirmed during human-playability review and filed in Den project `rusty-tales` (`rusty-goldbox`). All four initial tasks landed in `47500817` and both live-verification follow-ups landed in `4a4ffab5`:

| Gap | Task | Landed | Current adaptation in `tales-puzzler` |
| --- | --- | --- | --- |
| `DirectionalStillsFigures` hardcoded `BillboardMode.Cylindrical` instead of honoring `FigureBillboard.Facing`, foreshortening 4-direction characters to ~31% height (`cos 72°`) in overhead view | Den **#11862** | `47500817` | **Adapted & verified.** All 10 character sheets (`*_stills`) in `modules/road-art/assets.json` are restored to `figure.kind: "directional_stills"` (`views: 4`) and render at 100% upright height while dynamically turning N/E/S/W. |
| Default overhead `WorldCamera` centered `10×8` boards behind floating bottom `center_hud` panels in `widescreen_bar` and zoomed out across multi-room `room_grid` areas | Den **#11863** | `47500817` | **Adapted & verified.** `campaign.json` uses `"camera": { "preset": "overhead", "follow": "room" }`, all four manual per-area `camera` overrides are removed, auto `safe_area_bottom: 0.24` clears `center_hud` on every room, and generated `room_grid` forests snap cleanly per room across doorways. |
| Viewport cell clicks logged raw `camera cell` telemetry; attached pieces lacked visual ground indicators/tether; runtime `DynamicWorldObject`s were omitted from `SessionProjection.objects` / `look` | Den **#11864** | `47500817` | **Adapted & verified.** Wired `board.cell_clicked` in `board_actions.ts` so clicking adjacent Neighbours talks, adjacent Shrines warm, and Cottage/Graveyard doors enter, while empty adjacent cells step and other objects inspect cleanly; verified attached ground highlight + tether and dynamic `sapling_1` in `observe`. |
| Focused non-modal HUD `<button>` swallowed `Space`/hotkeys in turn-based play; `{ hidden: true }` script commands appeared in console `help` | Den **#11865** | `47500817` | **Verified.** Non-modal HUD buttons blur on click with hotkey bypass in turn-based play, and `help` omits all `{ hidden: true }` script commands (`npc-trial`, `behavior-garden`, `literal-behaviors`, `literal-behavior`, `object-traits`, `content-world`, `formula-trial`, `toss`). |
| `SceneView.ShowPartyLeader` placed `_partyLeader` at `_glide.To` (camera focus = room center) instead of the party's actual cell when `camera.follow: "room"` was set | Den **#11879** | `4a4ffab5` | **Adapted & verified.** `campaign.json` now uses `"follow": "room"`; the camera stays locked to the active room while the Wayfinder moves cell-by-cell at their real square and connects cleanly to attached-object ground tethers. |
| `BoardObjects.ClickCell` inspected an adjacent `Attached` piece (`obj is not null`) instead of stepping into that passable direction | Den **#11880** | `4a4ffab5` | **Verified.** Clicking an adjacent passable cell occupied by a held piece now steps in that direction (carrying the piece along and running `turn.after` / reunions), while blocked held pieces inspect cleanly. |

## Wave 4 blind-playtest follow-up gaps (`4a4ffab5`)

Surfaced during `rusty-tales.trainer`'s Wave 4 blind playtest (`den-01MA3WARNJBE7FESR19P7XTFV9`, seed 11) and filed in Den project `rusty-tales` (`rusty-goldbox`):

| Gap | Task | Landed | Current adaptation in `tales-puzzler` |
| --- | --- | --- | --- |
| `BoardObjects.CanStepFootprintEdge` rejects all `Edge.Door` edges unconditionally, blocking `CanMovePartyWithAttachments` from carrying pieces through **unlocked** `room_grid` doorways | Den **#11914** | pending | Added `set-down` (`Q`) so players can pull wall-pinned pieces off walls and re-lift from any open side; full in-line carrying through unlocked room gates awaits **#11914**. |
| `command(verb, handler, options?)` only supports `{ hidden?: boolean }`, so `help <module_cmd>` prints generic boilerplate instead of campaign usage/description | Den **#11915** | pending | `guide`, `combine`, and the `Z` Almanac overlay document every command and recipe; `command()` metadata will be wired as soon as **#11915** lands. |
| `talk <object>` does not fall back to `area.object_verb`, and `recipes` prints `"No recipes known."` when a ruleset has no `recipes.json` crafting entries | Den **#11916** | pending | Wired `area.object_verb` for `read`, `pick`, `take`, `grab`, `interact`, `use`, and `talk` (ready for **#11916**), upgraded Deep Forest object descriptions, and added `combine` for board recipes. |
