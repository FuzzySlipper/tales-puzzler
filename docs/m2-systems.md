# M2 — One Year: systems and proof map

M2 closes the one-year loop on top of the M1 board. The goal is systems parity: every load-bearing mechanic has an exemplar and a deterministic proof before content breadth grows. This page is the checklist for that milestone.

## Milestone checklist

| M2 item | Where it lives | Proof |
| --- | --- | --- |
| Generated 3×2 forest | `modules/road-cover/generators/forest_world.json`; baked seed 1 in `areas/deep_forest.json` | `tales gen sample` / `gen run` in `tests/generator_check.py` |
| Four lost folk and two searchers | Generator `populate` pool and emitted objects | `generator_check.py`; `m2-full-year.script` |
| Locks and split keys across rooms | `locked_door_fields.open_when: has_group('flower', 3)`; `require.key_group` requires 3 flowers across 2 regions before the locked exit | `generator_check.py` checks actual blocking-object reachability and that the exit is behind the lock; M1 `m1-gate-refusal`/`m1-acorns-gate` proves the same group-gate primitive |
| 8–12 piece types and 8+ behaviors | Generated object kinds plus `clearing.ts` hooks | Table below |
| Several recipes | Acorns → Sapling, branches → Wood Bundle, berries → Berry Basket | `m1-full-loop.script`, `m2-full-year.script` |
| Shrine | `shrine` command; generated `shrine` object | `m2-full-year.script` |
| Town/hub stub | `areas/hearthwood_village.json`, `events/village.json`, Hearthkeeper Marlow | `m2-village.script` |
| Almanac entries | Campaign `codex` entries gated by campaign variables | `m2-full-year.script`, `m2-village.script` |
| One charm | `road-rules/items.json` Hearth Charm; `Charm` slot; max Wanderlight +5 | `m2-full-year.script` (grant, `equip`, journal 60/65) |
| Partial-year HUD and summary | Campaign HUD Year/Weather/Reunited/Turns/Planted; `year-end` summary | `m1-full-loop.script`, `m2-full-year.script` |
| P1/M2 art reviewed | `generate_p1.py`, six sprites, `road_p1_style_board.png`; palette/style deterministic | `tales style validate`; generator hash rerun |

## Behavior matrix

The milestone asks for at least eight behavior exemplars. These are the concrete behaviors the current engine data plus bounded scripts exercise:

1. **Grab-all / fixed-side carry / fling** — `lift` attaches every adjacent liftable piece; `fling` slides each along the pickup side until a blocker, edge or wall. Proof: `m1-acorns-gate.script`.
2. **Carry energy** — the `road-rules:laden` condition costs one Wanderlight per step while carrying. Proof: `m1-carry-rescue.script`.
3. **Weather energy** — `road-rules:cold_snap` costs one Wanderlight per step. Proof: M1 transcripts and all M2 walks.
4. **Group recipe** — connected pieces transform: 3 acorns → sapling, 2 branches → Wood Bundle, 2 berry bushes → Berry Basket. Proof: `m1-full-loop.script`, `m2-full-year.script`.
5. **Group-gated lock** — M1's Old Gate uses `passable_when`; the Deep Forest's locked branch uses `has_group('flower', 3)`. Proof: `m1-gate-refusal.script`, `m1-acorns-gate.script`, `generator_check.py`.
6. **Rescue** — a lifted lost neighbour next to a searcher leaves the board and increments `Reunited`. Proof: `m1-carry-rescue.script`, `m2-full-year.script`.
7. **Shy actor movement** — `actor.turn` makes a Mossling with state `shy` hop away when the party is within two cells. Proof: `m2-enter-forest.script` / `m2-full-year.script` (actors generated with `movement: "script"`).
8. **Forager actor pursuit** — a Forager Mossling steps toward the nearest fallen branch within six cells, respecting walls, doors, occupancy and bounds. Proof: `m2-full-year.script` can be extended with a proximity observation; `generator_check.py` ensures the actor exists each seed.
9. **Shrine** — adjacent `shrine` command refills Wanderlight, records the year and grants the charm once. Proof: `m2-full-year.script`.
10. **Charm modifier** — equipping the Hearth Charm raises maximum Wanderlight by five. Proof: `m2-full-year.script` journal (60/65).
11. **NPC conversation** — Hearthkeeper Marlow runs the `village_greeting` event via the actor talk path. Proof: `m2-village.script`.
12. **Area teleport / hub loop** — clearing ↔ village ↔ Deep Forest, with the exit cell returning from the forest. Proof: `m2-village.script`, `m2-enter-forest.script`.

This is deliberately a behavior spread, not the reference's full 29-class catalogue; M3 expands that matrix.

## Known blocker outside M2's content

After the first runtime generator teleport, Rusty Tales currently drops module script commands and hooks for the rest of the run. The cause and acceptance are filed as Den **#11802**. Until it is fixed, `events/forest.json` teleports to the seed-1 bake `areas/deep_forest.json`; `forest_world` and `tests/generator_check.py` still exercise runtime generation. The bake is a generated artifact, not hand-copied data, and will be replaced by the generator event when the upstream fix lands.
