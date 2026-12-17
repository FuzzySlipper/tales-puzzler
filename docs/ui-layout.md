---
title: Board UI — Hearthwood custom layout
type: note
status: active
tags: [ui, layout, hearthwood, skin, live-play]
summary: The board-cutout skin, hidden generic game panels, custom center HUD and live-play screenshots for Road We Took.
---

# Board UI — Hearthwood custom layout

Road We Took is a one-character, turn-based board game. The stock game layout spends space on a party strip, a per-character hotbar and a movement/context pad that this game does not use. The campaign now uses a dedicated **board-cutout** layout that keeps only what the game needs: the board, the journal/console, a compact minimap and a compact status strip.

## Skin and layout

- **Skin:** `road-art:hearthwood_board` in [skin_board.json](../modules/road-art/skin_board.json), extending the original `road-art:hearthwood` colours, panel, frame and button.
- **Layout:** `widescreen_bar`, with `right_stack: status_bottom`, `right_map_side: right`, `show_controls: false`, `show_hotbar: false`, `show_portraits: false`, `map_scale: 0.78`, `text_scale: 1.05`, `log_text_scale: 1.0` and `hud_backdrop_opacity: 0.92`.
- **Hidden:** party portrait strip, per-character hotbar, bottom-right movement/context controls and the generic context HUD chips.
- **Kept:** the full-bleed board, the collapsible journal/console on the left, the small minimap on the right, and a compact status strip with location, Day, the turn counter and Menu.
- **Fallback:** the original `road-art:hearthwood` skin remains available as a classic sidebar skin in the player’s skin chooser.

## Custom center HUD

The center HUD is the declarative panel `road-cover:wayfinder_board_hud` in [panels.json](../modules/road-cover/panels.json):

- `placement: hud`, `dock: center_hud`, source `scripts`; the title is **Road We Took**.
- A compact row of live values: Year, weather, terrain, Reunited, Planted, Bonds, Charms, Trophies and Falls.
- A dynamic **weather tile** (icon bound to `ui_weather_icon`, label `Weather`, command `weather`) followed by quick action buttons **Lift**, **Fling**, **Survey**, **Friends**, **Charms** and **Trophies**. They send the same command strings as the console and `tales play`, so the text-command parity rule holds.
- `road-cover:wayfinder_vitality_hud` is a second panel sourced from the live party and docked at `bottom_hotbar`; its meter shows Wanderlight current/max without per-step script-state facts. It was added because the board layout hides the stock party strip.
- `turns` remains the only top HUD readout, so the status strip does not stretch the layout.

The HUD state fields (`ui_*`, including `ui_weather` and `ui_weather_icon`) are event-driven script state: they are written only when a value actually changes (shrine warmth, group recipe, reunion, gift, fall or year-end weather), so the custom panel stays live without per-turn state noise. The weather tile and energy meter are bound to the live projection, so paid movement updates the meter immediately.

## Live screenshots

Captured from the campaign’s live playtest host at 1440×900 with `tales live screenshot`:

![One Clearing with the board HUD, weather tile and Wanderlight meter](../modules/road-art/source/live/live_clearing_board.png)

![Deep Forest shrine with the Hearth Charm and 60/400 Wanderlight](../modules/road-art/source/live/live_deep_forest_shrine.png)

![Hearthwood Village in Year 2 after gifts, with the weather HUD tile and energy meter](../modules/road-art/source/live/live_hearthwood_village_year2.png)

The refreshed M3.7 batch is on the Workbench feed: [Road We Took — M3.7 weather/energy HUD](http://192.168.1.10:8960/feed/feed-20261217023654967-87ad2116).

## Reproduce and check

```bash
tales playtest spawn --instance rwt-ui --workspace . --campaign road-cover --seed 1 --json
tales live screenshot /tmp/clearing.png --instance rwt-ui --width 1440 --height 900 --settle-ms 1500
python3 tests/ui_check.py
```

`tests/ui_check.py` runs inside `scripts/check.sh`; it verifies the board skin’s hidden-panel flags, the campaign’s selected skin, the top-turn layout, the weather-tile binding and the custom HUD actions/energy meter. The full gate set was rerun after the UI and M3.7 changes.
