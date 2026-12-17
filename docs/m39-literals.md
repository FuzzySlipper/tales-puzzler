---
title: M3.9 — Literal Object Behaviors
type: note
status: active
tags: [m3, m3.9, behaviors, traits, parity]
summary: The data-first object trait contract and the 29 literal reference behavior flags with original Hearthwood exemplars.
---

# M3.9 — Literal Object Behaviors

M3.5 certified the cover's own 29 behavior classes. M3.9 turns the reference's 29 low-level object flags into explicit, data-first Hearthwood object traits and a literal dispatch contract. Each flag has one original exemplar in the behavior garden, and the proof is a seeded `tales play` transcript rather than a copied reference payload.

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

Spawn constraints stay on the existing object `spawn` block (terrain family, year range, weight, per-region cap, placements and footprint). The behavior garden fixture is accessed through the hidden `behavior-garden` command; `literal-behaviors`, `literal-behavior`, `object-traits` and the trait-gated `lift` refusal are the first M3.9 proof.

## The 29 literal flags

| # | Flag | Family | Hearthwood exemplar | Contract |
| ---: | --- | --- | --- | --- |
| 1 | MoveDrop | mobility | `m38_stag_drop` | A carried piece slips free when the Wayfinder moves on. |
| 2 | Stalker | mobility | `m38_mossback_otter` | The piece follows the nearest traveller. |
| 3 | RandomMove | mobility | `m38_dusk_hare` | The piece wanders one step in a seeded direction. |
| 4 | PredictableMove | mobility | `m38_copper_squirrel` | The piece walks a repeating clockwise pattern. |
| 5 | Pusher | mobility | `m38_reed_badger` | The piece shoves one loose neighbour a cell away. |
| 6 | SwapOnStalkerMove | mobility | `m38_dusk_owl` | When the piece moves it swaps places with its neighbour. |
| 7 | SwapWhenPushed | mobility | `m38_briar_finch` | The piece swaps places with the piece that pushes it. |
| 8 | TeleportSelf | mobility | `m38_runed_mirror` | The piece blinks to another clear cell in the garden. |
| 9 | FlyAndSnatch | mobility | `m38_hollow_thrush` | The piece flies to a loose token and snatches it. |
| 10 | GrabOne | mobility | `m38_frost_squirrel` | The piece grabs exactly one adjacent loose piece. |
| 11 | DropOneAsFreeMove | mobility | `m38_briar_pearl` | The piece drops one carried item without an extra turn. |
| 12 | MutateIf | mutation | `m38_briar_badge` | After the party has moved, the piece changes kind. |
| 13 | MutateWhenPushed | mutation | `m38_clover_thread` | A shove changes the piece's kind. |
| 14 | MutateAfter | mutation | `m38_copper_mask` | The piece changes kind after its pulse count is reached. |
| 15 | EatAndPoop | mutation | `m38_ember_owl` | The piece eats a berry bush and leaves a mushroom behind. |
| 16 | Potion | environment | `m38_little_bottle` | The phial restores Wanderlight when pulsed. |
| 17 | Charge | environment | `m38_star_lamp` | A charged lamp adds one point to each carried step. |
| 18 | Web | environment | `m38_whispering_stone` | The stone spins a web token into an adjacent cell. |
| 19 | WalkOnWeb | environment | `m38_moon_spoon` | The moon spoon tests the web and costs one Wanderlight. |
| 20 | Ice | environment | `m38_amber_bell` | The bell leaves a cold ice token in an adjacent cell. |
| 21 | NPC | town | `m38_dusk_carter` | A neighbour of the Hearthwood speaks an original line. |
| 22 | Mayor | town | `m38_wayfaring_keeper` | The keeper of the green pays one Hearth Mark. |
| 23 | Doctor | town | `m38_wandering_baker` | The wandering baker restores fifteen Wanderlight. |
| 24 | Rescue | town | `m38_frost_forager` | The forager brings one lost helper home. |
| 25 | Grave | grave | `m38_pale_woodcutter` | The woodcutter's marker records a grave line. |
| 26 | NPCGrave | grave | `m38_pale_potter` | The potter's marker records a named grave line. |
| 27 | ViewCredits | presentation | `m38_bright_spoon` | The spoon turns the Almanac to its closing page. |
| 28 | ChatterOnEnter | presentation | `m38_wandering_carter` | The carter calls a greeting on entering the garden. |
| 29 | KidAnimation | presentation | `m38_moss_coat_spinner` | The little spinner plays a two-beat hopping animation. |

## Fixtures and implementation status

- **M3.9.1 — trait contract and fixture:** complete. Every object has generated traits; `lift` and carried-step drain read them; `tests/m39_check.py` validates all 29 flags, the 218 trait sets and the behavior garden; `tests/m39-traits-refusal.script` (golden `tests/golden/m39-traits-refusal.txt`) proves a grab/ carry-gated object cannot be lifted at the garden entry while a Charge exemplar exposes step/weather traits.
- **M3.9.2 — mobility and swapping:** complete. `behave` now dispatches all 11 mobility flags in the garden: MoveDrop detaches a carried Stag Drop, DropOneAsFreeMove sets a carried piece down, Stalker/RandomMove/PredictableMove move one step, Pusher shoves Fallen Branch, SwapOnStalkerMove/SwapWhenPushed exchange cells with their helpers, TeleportSelf blinks to [4, 15], FlyAndSnatch takes Silver Ring and GrabOne takes one Acorn. The `m39-mobility.script` golden exercises all 11.
- **M3.9.3 — mutation and environment:** complete. `behave mutation` and `behave environment` dispatch 9 more flags: MutateIf is conditional on the party having moved, MutateWhenPushed moves and mutates, MutateAfter pulses twice before changing kind, EatAndPoop consumes a berry bush and leaves a mushroom, Potion restores 20 Wanderlight and is consumed, Charge marks its carried-step charge, Web spins a web token, WalkOnWeb spends 1 Wanderlight to step onto a web, and Ice leaves a cold token. The `m39-mutation.script` golden exercises all nine, including the failing MutateIf condition before the party moves.
- **M3.9.4 — town, grave and presentation:** complete. `ChatterOnEnter` now fires from the real `area.entered` hook when the Wandering Carter is present, and the remaining eight flags are dispatched by `behave town`, `behave grave` and `behave presentation`: NPC, Mayor, Doctor, Rescue (with Reunited and warmth), Grave, NPCGrave, ViewCredits and KidAnimation. The `m39-town.script` golden proves all nine and the four dated journal entries.
- **M3.9.5 — certification:** pending final 29/29 matrix, transcript and parity-board update.
