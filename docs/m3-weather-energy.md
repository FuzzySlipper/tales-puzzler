---
title: M3.7 — Weather and energy parity
type: note
status: complete
tags: [m3, weather, energy, wanderlight, hud, audio, proofs]
summary: The four Hearthwood weather states, the 400-cap Wanderlight economy, HUD/audio hooks and deterministic proofs.
---

# M3.7 — Weather and energy parity

**Status:** complete. This is the gap-2 half of the post-certification parity path in [m3-parity-plan.md](m3-parity-plan.md). M3.8–M3.10 and M4 remain planned. All names, art and audio here are original Hearthwood material; the reference calibration only supplied the four-state shape and the energy numbers.

## Weather states

Weather advances with the Deep Forest's year/terrain face at `year-end`. The `weather` command is the text-command source of truth and reports the current step/carry costs and the next year's turn.

| Hearthwood weather | Years / terrain | Walk cost | Carry cost | Marker condition |
| --- | --- | ---: | ---: | --- |
| Cold Snap (normal) | years 1–2, Hearthwood | 0 | 1 | `road-rules:cold_snap` |
| Still Air (peaceful) | years 3–5, Amberfall | 0 | 0 | `road-rules:still_air` |
| Deep Snow | years 6–8 Duskwood; 12–14 Icehollow | 0 | 2 | `road-rules:deep_snow` |
| Blizzard (special) | years 9–11 Frostmere; year 15 Weaver | 1 | 2 | `road-rules:blizzard` |

- The weather marker conditions have no step damage of their own; they drive display and condition-audio cues.
- Energy conditions implement the table: `laden` (1), `heavy_load` (1 more) and `blizzard_step` (1 while not carrying). Normal carrying uses `laden`; Deep Snow and Blizzard carrying use `laden` + `heavy_load`; a walking Blizzard uses `blizzard_step`.
- The `bent_stave` charm removes carrying cost; a Blizzard still charges its walking point.
- The HUD's dynamic weather tile in `wayfinder_board_hud` uses `ui_weather_icon`; the tile's `weather` command matches the console and `tales play`.
- Four 32×32 original icons live under `modules/road-art/ui/weather_*.png`; the review board is [road_p5_weather_board.png](../modules/road-art/source/generated/road_p5_weather_board.png).
- Four 0.9-second generated cue clips live under `modules/road-art/audio/sfx_weather_*.wav` and are bound to the weather conditions by `modules/road-cover/weather_audio.json` sound cues.

## Wanderlight economy

- **Start / cap:** the Wayfinder begins at 60/400. The base maximum is 400; the six bond-1 charms were moved from max bonuses to `rescue_warmth`, so no charm raises the 400 cap.
- **Weather walking/carrying costs:** as in the table above.
- **Rescue:** a reunion restores 15 Wanderlight plus the equipped charm's `rescue_warmth` (Hearth Charm +5, Warm Roll +10, Sturdy Hoop +15, Bright Thread +20, Acorn Cap +25, Mint Sprig +30).
- **Shrine:** warming a shrine restores at least the 60-point shrine reserve. A fall returns the Wayfinder with the 60-point reserve, clears carrying cost conditions and reapplies the current weather and its energy conditions. The earlier upstream respawn overwrite **#11808** is fixed at `be1002ef`; restoration now runs from the post-respawn `party.defeated` event with `set_track`, not a per-turn workaround.
- **Year-end:** the new year opens in Hearthwood Village with a 60-point village reserve plus half of unspent Wanderlight (rounded down). Closing energy is read after the year's work; the year-15 finale does not open a further year.
- **Freezing:** reaching 0 Wanderlight is the failure state. The existing party-defeat flow returns to the last shrine (or the village), charges a Hearth Mark when one is available, increments Falls and reapplies weather/carry state.

## Interface

- `wayfinder_board_hud` keeps Year/Weather/Terrain and progression stats and adds the weather tile.
- `wayfinder_vitality_hud` is a party-sourced meter docked at `bottom_hotbar`, showing live `wanderlight current/max` under the center HUD. This was added because the board layout hides the stock party strip.
- The `ui_weather` and `ui_weather_icon` script states are updated when the year's weather turns; the energy meter reads the live party projection, so it also updates on every paid step without adding per-step script-state facts.
- The weather cue audio is hooked through condition `apply` cues, so a year-end weather change plays the incoming weather cue.

## Proofs

- `tests/weather_check.py` — static asset/cue/charm checks plus save fixtures for all four weather states. Each fixture exercises `weather`, walking without a load, lifting a piece, then walking while carrying; it asserts the displayed costs, final energy and conditions. It also loads a low-energy shrine save and proves the 20 → 60 restoration, and a 1-energy Blizzard save to prove the upstream #11808 fix, post-respawn 60/400 and weather/energy reapplication.
- `tests/golden/m3-full-career.txt` — calls `weather` before every `year-end` and traverses Cold Snap, Still Air, Deep Snow and Blizzard; it reaches the year-15 finale.
- `tests/golden/m3-checkpoints.txt` — warms the year-1 shrine, carries a Lost Folk for 60 normal-weather steps, freezes at 0, and returns to the shrine at 60/400 with Cold Snap reapplied.
- `tests/golden/m1-carry-rescue.txt` — proves the normal-weather carry cost (60 → 59) and the +15 rescue (→ 74) without a rescue charm.
- `tests/golden/m2-full-year.txt` — equips the Hearth Charm and proves a 20-point rescue (15 + 5) and the new-year 60 + half carryover (99 after 39 unspent).
- `tests/golden/m3-year-rollover.txt` — shows the same new-year rule in a second-year save/rollover, 97 after 37 unspent.
- `tests/save_load_check.py` — resumes into year 3 with Still Air and the carried energy (107/400).
- `tests/ui_check.py` — checks the weather tile binding, icon state, vitality meter and bottom-hotbar dock.
- `tests/provenance_check.py` — checks every new runtime asset is declared; the weather art and audio family is recorded in [PROVENANCE.md](../PROVENANCE.md).

## Scope boundary

Per-object `weather_improver` traits and the full trait-driven weather-value model belong to M3.9's literal object-trait pass, as planned. M3.7 fixes the four states, their year/terrain progression, their energy effects on carrying, their display and audio hooks, and the economy they sit in.
