# Upstream feedback & gaps

This ledger records Rusty Tales primitives that **Road We Took** needs, the Den task that tracks each one, and the landing commit once it is available. The five candidates below were confirmed against `rusty-tales` at `be8c4141` and filed in Den project `rusty-tales` (`rusty-goldbox`) on 2026-12-15:

| Candidate | Blocker | Task | Landed | Adapted |
| --- | --- | --- | --- | --- |
| A | Grid occupants: move, carry, throw, collide, persist, render | Den **#11790** | `415b626e` | One Clearing board: blocking pieces, `attach_object`/`slide_object`/`destroy_object`/`spawn_object`, TS `lift`/`fling`, save/load check. |
| B | Connected-group predicates, group recipes, group-gated passability | Den **#11792** (depends on #11790) | `5aa28ad3` | Gate cell `passable_when: has_group('acorn', 2)`; 3-acorn group recipe in `turn.after`; refusal when the group is absent. |
| C | Per-action exploration turn clock and hook | Den **#11791** | `415b626e` | `turn_mode: "per_action"`; `turn.after` drives the HUD turn counter and reactions; refusal proof shows no turn spent. |
| D | Turn-based exploration actor behaviors | Den **#11793** (depends on #11790, #11791) | `5aa28ad3` | Deep Forest emits Mossling actors with `movement: "script"`, `acts_every_turns: 2` and `initial_state: "shy"`; `actor.turn` moves them away when the Wayfinder gets close. |
| E | Seeded object placement, budgets, and lock/key world generation | Den **#11794** (depends on #11790, #11792) | `feaf87af` | `forest_world` generator: 3×2 `room_grid`, weighted `populate` pool, 3-flower `key_group` spread across 2 rooms before a locked gate, emitted objects/actors, entry/exit, and an 8-seed playability check. Runtime `teleport` is temporarily baked while #11802 is open. |

`tales.json` is re-pinned to `37428c6af71898dc135cb6868bec6d59415fe79f`, which contains all five tasks (plus the following #11796/#11797 commits). All filed gaps are now adapted; new gaps should be filed as they are found. M1 and the first generated-forest entry script pass against the pinned pair.

## Follow-up gap found during M2

| Gap | Task | Landed | Current adaptation |
| --- | --- | --- | --- |
| After the first runtime generator teleport, module script commands and hooks stop working for the rest of the run (a generated area rebuilds the campaign's ruleset without its `Scripts` set) | Den **#11802** | — | M2 bakes the seed-1 `forest_world` output into `modules/road-cover/areas/deep_forest.json` and teleports to it, while `forest_world` and `tests/generator_check.py` keep exercising generation. Switch back to the generator-backed event when #11802 lands. |
