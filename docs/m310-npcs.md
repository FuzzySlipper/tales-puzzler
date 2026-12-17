---
title: M3.10.1 — Neighbour Archetypes and Nine-Level Progression
type: note
status: active
tags: [m3, m3.10, npcs, progression, presence]
summary: Six original Hearthwood neighbour archetypes, a bond-integrated nine-level curve, level-gated gift and errand limits, and schedule-driven room presence.
---

# M3.10.1 — Neighbour Archetypes and Nine-Level Progression

M3.10.1 turns the six Hearthwood neighbours into progression characters. Each has an original archetype, a nine-level bond curve, level-gated gift and errand limits, a per-year errand, and a room-presence schedule. Everything is data under `source/content/npcs.json`; the bounded script only reads that data and manages campaign state.

## The six archetypes

| Neighbour | Archetype | Role | Errand condition | Low-level room | Higher-level room |
| --- | --- | --- | --- | --- | --- |
| Hearthkeeper Marlow | Hearthkeeper | Keeper of the well and the green. | `reunited >= 1` | Green — well, village [4, 5] | Cottage — fireside, home [3, 3] from level 7 |
| Tansy | Baker | Keeper of grain and the warm hearth. | `berries >= 1` | Green — market, village [4, 3] | Cottage — kitchen, home [4, 1] from level 6 |
| Bram | Cooper | Mender of barrels, gates and frames. | `wood_bundles >= 1` | Green — workshop, village [2, 5] | Clearing — north gate [3, 1] from level 6 |
| Elowen | Weaver | Keeper of thread and pattern. | `berry_baskets >= 1` | Green — loom, village [8, 2] | Cottage — loom corner, home [5, 1] from level 7 |
| Rowan | Seedkeeper | Tender of rows and saplings. | `planted >= 1` | Green — seed stall, village [8, 5] | Clearing — north rows [5, 1] from level 6 |
| Juniper | Herbalist | Keeper of leaves and remedies. | `herbs >= 1` | Green — herb bench, village [1, 4] | Clearing — herb path [3, 2] from level 6 |

Each higher-level room is a real actor schedule slot in `areas/hearthwood_village.json`. The engine moves the neighbour into the target area, removes them from the green, and restores them when the bond falls or the area changes. The low-level placement is the actor's declared base position, so existing year-one play is unchanged.

## Nine-level curve

`bond_<neighbour>` runs from 0 to 8. Level is `min(9, bond + 1)`, so every neighbour starts at level 1 and can reach level 9 in a 15-year career.

| Level | Title | Minimum bond | Gifts per year | Errands per year |
| ---: | --- | ---: | ---: | ---: |
| 1 | New Neighbour | 0 | 1 | 1 |
| 2 | Green Friend | 1 | 1 | 1 |
| 3 | Trusted Hand | 2 | 1 | 1 |
| 4 | Hearthbound | 3 | 2 | 2 |
| 5 | Story-Keeper | 4 | 2 | 2 |
| 6 | Road Companion | 5 | 2 | 2 |
| 7 | Elder Voice | 6 | 3 | 3 |
| 8 | Lantern-Kin | 7 | 3 | 3 |
| 9 | Hearthwood Legend | 8 | 3 | 3 |

Gifts and errands both raise bond, and the number allowed each year rises with the current level. The existing bond rewards at bonds 1–5 still grant their original charms and trophies; bonds 6–8 raise the level and its limits without inventing duplicate charm grants. The existing `gift_<neighbour>` variable still records the last year and `gift_count_<neighbour>` records the year's count; `mission_<neighbour>` and `mission_count_<neighbour>` do the same for errands.

## Commands

| Command | Purpose |
| --- | --- |
| `neighbours` | Lists all six neighbours with archetype, level, title, bond, gift/errand use, limits and current room. |
| `neighbours <name-or-archetype>` | Shows role, next level, presence rules, mission condition and limits. |
| `mission <neighbour>` | Completes that neighbour's errand if their condition is met and the level limit is not used up. |
| `gift <neighbour> [timber\|berries\|herbs]` | Existing gift path, now capped by the level limit and the eight-bond maximum. |
| `npc-trial <neighbour> <bond> [supply]` (hidden) | Deterministic fixture for tests: sets bond, resets yearly counters, and optionally supplies marks, timber, berries and herbs. |

## Proofs

- `tests/m310-npcs.script` starts Tansy at bond 3, completes two real errands, follows her as she moves from the green to the cottage, gives real gifts to raise her further, and finishes at level 9 with `gifts 2/3 · missions 3/3`.
- `tests/m310-npcs-refusal.script` starts Tansy at bond 0 and proves both yearly limits: a second gift is refused and a second errand is refused.
- `tests/m310_check.py` validates all six archetypes, the nine-level curve, the 18 presence slots, every target cell's passability and reachability, the generated actor schedules, the 18 new progression variables and the expected transcript lines.
- `tests/save_load_check.py` saves the final level-9 Tansy state, loads it, and checks that bond, level, gift/errand counts and her cottage presence survive the round trip.

## State record

- Six neighbour archetypes; nine levels; 18 presence slots; 18 new campaign variables (`gift_count_*`, `mission_*`, `mission_count_*`), bringing the campaign to 89 variables.
- Two new seeded transcripts (28 total); module graph remains 4 areas, 31 events, 24 items, 249 assets, 0 issues.
- M3.10.1 does not add awards, sound effects, or leaderboards. The 57-award pool is M3.10.2; placeholder SFX is M3.10.3; the meta certification is M3.10.4.
