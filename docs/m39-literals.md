---
title: M3.9 — Literal Object Behaviors
type: note
status: active
tags: [m3, m3.9, behaviors, traits, parity]
summary: The data-first object trait contract and all 29 literal reference behavior flags, original Hearthwood exemplars, dispatcher and deterministic proofs.
---

# M3.9 — Literal Object Behaviors

M3.5 certified the cover's own 29 behavior classes. M3.9 turns the reference's 29 low-level object flags into explicit, data-first Hearthwood object traits and a literal dispatch contract. Each flag has one original exemplar in the behavior garden, and every proof is a deterministic `tales play` transcript rather than a copied reference payload.

## Trait contract

Every catalog object carries a `traits` block generated from `objects.json`:

| Trait | Meaning |
| --- | --- |
| `grab` | Whether `lift` may pick this object up. It defaults to `movable and liftable`; the Grave exemplar deliberately sets it false to prove trait-driven gating. |
| `carry` | Whether a grabbed object may be carried. It defaults to `movable`. |
| `stepEnergy` | Extra Wanderlight spent per step while this object is carried. Default 0; the Charge exemplar sets 1. |
| `weather` | Four per-weather step-energy additions (`Cold Snap`, `Still Air`, `Deep Snow`, `Blizzard`). Default 0; the Charge exemplar sets Cold Snap/Deep Snow/Blizzard values. |
| `behaviors` | Literal flags implemented by this object. Empty for normal objects; exactly one flag for each of the 29 exemplars. |
| `behaviorTarget`, `behaviorProduct`, `behaviorAmount`, `behaviorCondition` | Original parameters for the exemplar's behavior. |

Spawn constraints stay on the existing object `spawn` block (terrain family, year range, weight, per-region cap, placements and footprint). `lift` and the carried-step energy drain read these traits. The behavior garden is a generated 20x17 fixture at [behavior_garden.json](../modules/road-cover/generators/behavior_garden.json); its entry is [1, 1], and its only adjacent object is the grab-blocked Grave exemplar.

## The 29 literal flags

| # | Flag | Family | Hearthwood exemplar | Contract | Proof |
| ---: | --- | --- | --- | --- | --- |
| 1 | MoveDrop | mobility | `m38_stag_drop` | A carried piece slips free when the Wayfinder moves on. | `m39-mobility` |
| 2 | Stalker | mobility | `m38_mossback_otter` | The piece follows the nearest traveller. | `m39-mobility` |
| 3 | RandomMove | mobility | `m38_dusk_hare` | The piece wanders one step in a seeded direction. | `m39-mobility` |
| 4 | PredictableMove | mobility | `m38_copper_squirrel` | The piece walks a repeating clockwise pattern. | `m39-mobility` |
| 5 | Pusher | mobility | `m38_reed_badger` | The piece shoves one loose neighbour a cell away. | `m39-mobility` |
| 6 | SwapOnStalkerMove | mobility | `m38_dusk_owl` | When the piece moves it swaps places with its neighbour. | `m39-mobility` |
| 7 | SwapWhenPushed | mobility | `m38_briar_finch` | The piece swaps places with the piece that pushes it. | `m39-mobility` |
| 8 | TeleportSelf | mobility | `m38_runed_mirror` | The piece blinks to another clear cell in the garden. | `m39-mobility` |
| 9 | FlyAndSnatch | mobility | `m38_hollow_thrush` | The piece flies to a loose token and snatches it. | `m39-mobility` |
| 10 | GrabOne | mobility | `m38_frost_squirrel` | The piece grabs exactly one adjacent loose piece. | `m39-mobility` |
| 11 | DropOneAsFreeMove | mobility | `m38_briar_pearl` | The piece drops one carried item without an extra turn. | `m39-mobility` |
| 12 | MutateIf | mutation | `m38_briar_badge` | After the party has moved, the piece changes kind. | `m39-mutation` |
| 13 | MutateWhenPushed | mutation | `m38_clover_thread` | A shove changes the piece's kind. | `m39-mutation` |
| 14 | MutateAfter | mutation | `m38_copper_mask` | The piece changes kind after its pulse count is reached. | `m39-mutation` |
| 15 | EatAndPoop | mutation | `m38_ember_owl` | The piece eats a berry bush and leaves a mushroom behind. | `m39-mutation` |
| 16 | Potion | environment | `m38_little_bottle` | The phial restores Wanderlight when pulsed. | `m39-mutation` |
| 17 | Charge | environment | `m38_star_lamp` | A charged lamp adds one point to each carried step. | `m39-mutation` |
| 18 | Web | environment | `m38_whispering_stone` | The stone spins a web token into an adjacent cell. | `m39-mutation` |
| 19 | WalkOnWeb | environment | `m38_moon_spoon` | The moon spoon tests the web and costs one Wanderlight. | `m39-mutation` |
| 20 | Ice | environment | `m38_amber_bell` | The bell leaves a cold ice token in an adjacent cell. | `m39-mutation` |
| 21 | NPC | town | `m38_dusk_carter` | A neighbour of the Hearthwood speaks an original line. | `m39-town` |
| 22 | Mayor | town | `m38_wayfaring_keeper` | The keeper of the green pays one Hearth Mark. | `m39-town` |
| 23 | Doctor | town | `m38_wandering_baker` | The wandering baker restores fifteen Wanderlight. | `m39-town` |
| 24 | Rescue | town | `m38_frost_forager` | The forager brings one lost helper home. | `m39-town` |
| 25 | Grave | grave | `m38_pale_woodcutter` | The woodcutter's marker records a grave line. | `m39-town` |
| 26 | NPCGrave | grave | `m38_pale_potter` | The potter's marker records a named grave line. | `m39-town` |
| 27 | ViewCredits | presentation | `m38_bright_spoon` | The spoon turns the Almanac to its closing page. | `m39-town` |
| 28 | ChatterOnEnter | presentation | `m38_wandering_carter` | The carter calls a greeting on entering the garden. | `m39-town` |
| 29 | KidAnimation | presentation | `m38_moss_coat_spinner` | The little spinner plays a two-beat hopping animation. | `m39-town` |

## Proofs and implementation status

- **M3.9.1 — trait contract and fixture:** complete. `tests/m39_check.py` validates all 29 flags and 218 trait sets; `tests/m39-traits-refusal.script` proves the grab/carry-gated Grave object cannot be lifted while the Charge exemplar exposes step and weather traits.
- **M3.9.2 — mobility and swapping:** complete. `m39-mobility` exercises MoveDrop, DropOneAsFreeMove, Stalker, RandomMove, PredictableMove, Pusher, SwapOnStalkerMove, SwapWhenPushed, TeleportSelf, FlyAndSnatch and GrabOne with real detach, move, swap and snatch operations.
- **M3.9.3 — mutation and environment:** complete. `m39-mutation` proves the conditional MutateIf, MutateWhenPushed, two-pulse MutateAfter, EatAndPoop, Potion, Charge, Web, WalkOnWeb and Ice.
- **M3.9.4 — town, grave and presentation:** complete. `m39-town` proves NPC, Mayor, Doctor, Rescue, Grave, NPCGrave, ViewCredits, ChatterOnEnter and KidAnimation; ChatterOnEnter fires from the real `area.entered` hook when the Wandering Carter is present.
- **M3.9.5 — certification:** complete. `tests/m39_check.py` proves all 29/29 flags from the four seeded transcripts; `bash scripts/check.sh` is green.

## Commands and fixture access

| Command | Purpose |
| --- | --- |
| `literal-behaviors [family|flag]` | Lists the 29-flag contract. |
| `literal-behavior <flag-or-exemplar>` | Shows an exemplar's trait, target, product, amount, condition and proof. |
| `object-traits <name-or-id>` | Shows any catalog object's generated grab/carry/step/weather/behavior traits. |
| `behave [all|family|flag]` | Pulses the implemented literal handlers in the current area. |
| `behavior-garden` (hidden) | Opens the generated fixed behavior garden fixture through an inline teleport. |

## Proof board

[road_m39_behaviors.png](../modules/road-art/source/generated/road_m39_behaviors.png) is the generated 29-row proof board showing the flag, family, exemplar, traits, transcript and contract summary.

![Hearthwood M3.9 literal 29-behavior proof board](../modules/road-art/source/generated/road_m39_behaviors.png)
