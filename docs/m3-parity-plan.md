---
title: M3.7–M3.10 — Post-certification parity plan
type: note
status: active
tags: [m3, parity, roadmap, weather, content, behaviors, npc, audio, m4]
summary: Scope for the post-M3.6 parity path — weather/energy, content breadth, literal behaviors, NPC levels and replaceable SFX — followed by M4.
---

# M3.7–M3.10 — Post-certification parity plan

**Status:** M3.1–M3.6.2 and **M3.7** are complete; M3.8 prep (upstream `7f0280e8` re-pin, `#11808` retirement, `area.entered`, script split, recipe indexing and `read("vars.*")`) is complete; **M3.6.3 hard/timed modes are deliberately deferred** and remain the one open M3.6 task. M3.8–M3.10 are the remaining parity path for gaps 3 and 4 from the feature comparison, plus the limited gap-5 work requested: NPC leveling/awards and simple replaceable generated sound effects. **M4 comes after these milestones.**

The reference counts below are calibration targets only. Every new object, recipe, room, NPC, award, state or sound is authored as original Hearthwood content; no reference config, text, art or audio is copied.

## Target dimensions

| Parity gap | Reference calibration | Hearthwood target |
| --- | --- | --- |
| **2 — Weather and energy** | Four weather types one of which has a special blizzard state; start energy 60, max 400, rescue +15, holding cost 1, annual carryover 50%, freezing fail state | Four original weather states plus a special blizzard, matching the 400 cap, +15 rescue, 1/2/3-per-step carrying and weather costs, 60-point new-year reserve plus 50% carryover, freezing, art/audio hooks and deterministic proofs |
| **3 — Content breadth** | 218 object types (21 placeholders), 91 crafting formulas, 60 custom rooms, 3×3 worlds, 122 secret objects, 42-effect pool | Original catalog coverage at those counts/functional classes: objects, formulas, rooms, 3×3 generated worlds, secrets and effect events, with generator and coverage proofs |
| **4 — Reactive behaviors** | 29 low-level object behavior types plus object traits (grab/carry/step energy/weather values/spawn constraints) | All 29 reference behavior flags implemented literally as object behavior contracts, not cover analogues, with original fixtures and a literal 29/29 proof matrix |
| **5a — NPC leveling/awards** | Six NPC archetypes, 9-level curve, 57 awards | Original Hearthwood neighbour presence, per-room placement, 9 levels and 57 original awards integrated with the relationship/hub systems |
| **5b — Sound effects** | 324 sound entries + 15 variants | Simple generated placeholder SFX wired through sound cues, clearly marked replaceable in provenance so a later Comfy/audio pass can swap them |
| **M4 — Shareable base** | — | Extension guide and examples, final parity ledger, release-ready modules and optional content expansion pass, after the parity milestones |

## M3.7 — Weather and energy parity

1. **M3.7.1 — Weather model.** Implement four weather states plus the special blizzard, weather transitions/scaling, and how weather affects objects, terrain, energy and display. Use original Hearthwood names and art/audio.
2. **M3.7.2 — Energy economy.** Match the calibration economy: cap 400, rescue +15, holding/pickup costs, 50% carryover between years, freezing failure and shrine recovery interactions. Reconcile charms, year-end refill and HUD.
3. **M3.7.3 — Weather/energy proof gate.** Deterministic weather transitions, energy math, freeze/rescue, shrine, save/load and full-career regressions; no reliance on placeholder values.

**Exit:** all weather and energy behaviors above are reachable through the console and `tales play`, and proven by deterministic tests.

**Recorded:** complete. Weather states, carry costs, rescue warmth, 400 cap, shrine reserve, new-year base + 50% carryover, freezing, HUD weather tile, energy meter and weather cue audio are in place. Proofs: [m3-weather-energy.md](m3-weather-energy.md), `tests/weather_check.py`, `m3-checkpoints`, `m3-year-rollover`, `m3-full-career` and `save_load_check.py`.

## M3.8 — Content breadth parity

**Prep complete:** the workspace is pinned to Rusty Tales `7f0280e8`. The `#11808` workaround is retired in favour of post-respawn `party.defeated` restoration with `set_track`; area discovery/pruning is on `area.entered`; campaign scripts are split by responsibility under `modules/road-cover/scripts/`; all three group recipes share one `board_groups("", 2)` query; and hot variable reads use `read("vars.*")`. The `scripts/check.sh` gate set is green. The breadth work below remains to be started.

1. **M3.8.1 — Coverage ledger.** Map the reference calibration counts/functional classes to original Hearthwood equivalents: 218 object types (including 21 placeholder equivalents), 91 formula classes, 60 authored room equivalents, 122 secret/discovery entries, 42 effect entries and 3×3 generated worlds.
2. **M3.8.2 — Objects and crafting.** Author/complete the original object catalog and all 91 formula classes, with data-first definitions and bounded scripts only where needed.
3. **M3.8.3 — World and rooms.** Deliver 3×3 generated worlds, the 60-room authored catalog/equivalents, difficulty budgets, object persistence across years and the reference-sized starting/discovered content.
4. **M3.8.4 — Secrets and effects.** Deliver 122 original secret/discovery entries and the 42-effect pool with yearly caps and discovery rules.
5. **M3.8.5 — Breadth proof gate.** Coverage ledger checks, generator seeds, reachability and budget checks, save/load and full-career regressions; no reference payloads.

**Exit:** the coverage ledger is green at reference-size counts/classes and every family has original art/data/proof as appropriate.

## M3.9 — Reactive behavior parity

1. **M3.9.1 — Object trait and behavior contract.** Define the object trait model (grab/carry/step energy/weather values/spawn constraints) and the behavior dispatch that drives literal reference flags.
2. **M3.9.2 — Mobility, pushing and swapping.** MoveDrop, Stalker, RandomMove, PredictableMove, Pusher, SwapOnStalkerMove, SwapWhenPushed, TeleportSelf, FlyAndSnatch, GrabOne and DropOneAsFreeMove.
3. **M3.9.3 — Mutation, consumption and environment.** MutateIf, MutateWhenPushed, MutateAfter, EatAndPoop, Potion, Charge, Web, WalkOnWeb and Ice.
4. **M3.9.4 — Town, grave and presentation.** NPC, Mayor, Doctor, Rescue, Grave, NPCGrave, ViewCredits, ChatterOnEnter and KidAnimation get literal behavior fixtures rather than only campaign analogues.
5. **M3.9.5 — Literal 29/29 proof gate.** Replace the M3.5 cover-class mapping with a literal 29/29 behavior matrix, original fixtures and deterministic proofs; retire the “closest class” wording where it no longer applies.

**Exit:** all 29 reference behavior flags are literal object behaviors with original exemplars and proofs; the M3.5 calibration index becomes a legacy design note.

## M3.10 — Meta essentials: NPC levels and replaceable SFX

**Deliberately out of scope:** achievements, leaderboards, ghost-child/Twitch features, additional basement tiers and a large sound/music library. These are not required for this pass.

1. **M3.10.1 — NPC presence and leveling.** Give the six Hearthwood neighbours the reference-equivalent archetype roles, per-room presence/placement rules and 9-level progression curve, with gift/mission limits integrated with bonds.
2. **M3.10.2 — NPC award pool.** Add 57 original level-up awards (items, resources, charms, trophies, relationships or house effects) and the text/UI paths to inspect and earn them.
3. **M3.10.3 — Replaceable generated SFX.** Generate simple placeholder sound effects as needed in Comfy (or a deterministic fallback if Comfy is unavailable), wire them through sound cues for UI, actions, weather and objects, and record them in provenance as temporary/replaceable.
4. **M3.10.4 — Meta proof gate.** Save/load, full-career, NPC progression and SFX wiring regressions; confirmed replacement path for every placeholder clip.

**Exit:** NPC leveling and awards are playable and proven; placeholder SFX are wired and documented as replaceable; the excluded meta systems remain intentionally absent.

## M4 — Shareable base

M4 starts only after M3.7–M3.10. Its tasks are the plan’s M4 items: extension guide and example spins, final parity ledger/docs, release-ready modules and distribution, and an optional content expansion pass. M3.6.3 hard/timed modes remain separately deferred and are not a prerequisite for M4 unless revisited.

## Tracker order

Asset Studio milestone order: **M3.7 → M3.8 → M3.9 → M3.10 → M4**, with M4 tasks depending on the parity milestones. M3.6 remains open solely for the deferred M3.6.3 stretch task.
