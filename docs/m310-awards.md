---
title: M3.10.2 — The 57-Award Neighbour Pool
type: note
status: active
tags: [m3, m3.10, awards, npcs, hud]
summary: Fifty-seven original level-up awards with keepsakes, resources, charms, trophies, relationship and house rewards, inspectable and claimable by text and HUD.
---

# M3.10.2 — The 57-Award Neighbour Pool

M3.10.2 gives the six neighbours a full award ledger: **54 level awards** (one for every neighbour at levels 1–9) plus **three shared awards** when all six reach levels 3, 6 and 9. The authoritative ledger is `modules/road-cover/source/content/awards.json`; the generated 57-row review board is [road_m310_awards.png](../modules/road-art/source/generated/road_m310_awards.png).

## Breakdown

| Type | Count | What it grants |
| --- | ---: | --- |
| Keepsake item | 7 | A new original item in the pack: six neighbour keepsakes and The Hearthwood Almanac. |
| Resource | 13 | Hearth Marks, Timber, Berries or Herbs. |
| Charm | 12 | One new award charm per neighbour at levels 4 and 9, each a collectible charm with +1 rescue warmth. |
| Trophy | 7 | One new award trophy per neighbour at level 5 plus The Long Green at all-neighbours level 9. |
| Relationship | 12 | +1 bond with the awarding neighbour at levels 1 and 7. |
| House | 6 | One free improvement to the Wayfinder's Cottage at level 6; if the cottage is already complete, the award pays 2 Hearth Marks instead. |

The six neighbours each follow the same fixed order: relationship at level 1, resource at 2, keepsake at 3, charm at 4, trophy at 5, house at 6, relationship at 7, resource at 8 and charm at 9. The three shared awards are The Threefold Green (resource, all neighbours level 3), The Hearthwood Almanac (keepsake, all level 6) and The Long Green (trophy, all level 9).

The pool adds **19 new items** to `modules/road-cover/items.json` (7 keepsakes and 12 charms), brings the Hearthwood charm catalog to **36**, adds **7 trophies** (bringing the collection to **38**) and adds **7 trophy variables** (the campaign now has **96 variables**). The existing 24 bond charms and 31 trophies are unchanged; all 24 bond charms remain granted at bond levels 1–4 and all 30 bond trophies at bond levels 1–5.

## Ledger and HUD

The ledger is seven module-state bitmasks: `awards_marlow`, `awards_tansy`, `awards_bram`, `awards_elowen`, `awards_rowan`, `awards_juniper` and `awards_all`. Each bit is one claimed award. `ui_awards` holds the number of currently available unclaimed awards and starts at **6** (the six level-1 relationship awards). `ui_awards` is refreshed by gifts, errands, `npc-trial` and every claim, so the HUD **Awards** readout tracks availability. The HUD also has an **Awards** action that runs `awards`.

## Commands

| Command | Purpose |
| --- | --- |
| `awards` | Summary plus the currently available awards with IDs. |
| `awards all` | All 57 awards with `[available]`, `[claimed]` or `[locked]` status. |
| `awards <neighbour>` | That neighbour's nine awards. |
| `awards <type>` | All awards of one type (`item`, `resource`, `charm`, `trophy`, `relationship`, `house`). |
| `awards available` | Available awards only. |
| `award <id-or-name>` | Detail for one award: owner, level, status, description and reward. |
| `claim <id-or-name>` | Claim an available award and apply its reward. |

## Proofs

- `tests/m310-awards.script` starts Marlow at bond 0, inspects the ledger, claims the first relationship award (raising him to level 2), sets all six neighbours to bond 8 with the hidden `npc-trial` fixture, lists all 57 awards, claims every remaining award, and finishes with `Charms 13/36`, `Trophies 9/38` and `Awards — 57 total · 57 claimed · 0 available`.
- `tests/m310_awards_check.py` validates the 57 records, unique IDs and names, the 6×9 and global coverage, all six reward types, the 19 new items, 36 charms, 38 trophies, HUD wiring, award state and the claim transcript.
- `tests/save_load_check.py` saves a claimed Marlow award, loads it and proves the claimed/available ledger survives.
- `bash scripts/check.sh` runs the full gate and includes the new award check.

## Fixture

`npc-trial <neighbour> <bond> [supply]` is hidden and test-only. It sets one bond and resets that neighbour's yearly counters; the award transcript uses it to reach high levels quickly while still exercising every real `award`, `awards` and `claim` command.
