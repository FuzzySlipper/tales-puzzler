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

## Fixed board framing & puzzle readability

- **Unobstructed fixed board framing & per-room snapping:** `campaign.json` sets `"camera": { "preset": "overhead", "follow": "room" }` and relies on upstream `safe_area_bottom` (auto `0.24` in `widescreen_bar`, Den **#11863** / `47500817`) plus independent party-leader placement (Den **#11879** / `4a4ffab5`) so all `10×8` boards (`m1_clearing`, `hearthwood_village`, `wayfinder_home`, `hearthwood_graveyard`) clear the bottom HUD with zero per-area camera overrides, and generated `room_grid` forests lock cleanly to one room at a time and snap across doorways without Journal `WorldCameraFact` noise.
- **Clear puzzle grid & decoy-free floor tiles:** Walkable meadow, forest, path, and cottage floor tiles draw subtle 1px inlaid cell borders in the locked Hearthwood palette, and empty floor variants exclude decoy mushroom/flower/log sprites so every visible prop on the grid is a real puzzle piece.
- **Full-height directional Wayfinder (with Wanderlight wand) & cast:** The Wayfinder sprite carries a glowing Wanderlight wand/staff, and all 10 character sprite sheets (`*_stills`) use 4-direction `directional_stills`, which now honor `FigureBillboard.Facing` (`BillboardMode.Spherical`, Den **#11862** / `47500817`) to stand upright at 100% height while dynamically turning N/E/S/W.
- **Board click, hover tooltip & held-piece tether (Den #11864 / #11880):** Hovering any board piece or actor shows a live `[x, y]` tooltip; held pieces display a golden 4-edge ground highlight frame + tether linking back to the Wayfinder; clicking empty adjacent squares (or an adjacent passable cell occupied by a held piece, Den **#11880**) steps 1 square, clicking unattached objects inspects them, and `board.cell_clicked` lets clicking adjacent Neighbours talk, Shrines warm, and Cottage/Graveyard doors enter.

## Custom center HUD, digital controls & Almanac overlay

The center HUD is the declarative panel `road-cover:wayfinder_board_hud` in [panels.json](../modules/road-cover/panels.json), paired with rebindable `campaign.controls.extra` hotkeys in [campaign.json](../modules/road-cover/campaign.json) and the `Z` overlay `road-cover:wayfinder_almanac_overlay`:

- `placement: hud`, `dock: center_hud`, source `scripts`; the title bar summarizes core controls (`WASD Step · Space Wand · 1–4 Fling Dir · R Act · Z Almanac`).
- A single-line row of live values: Year, weather, terrain, Carrying (with held sides), Reunited, Planted, Bonds, Charms, Trophies, Falls, and available Awards.
- **Row 1 digital controls:** dynamic **Weather** tile (`weather`), 1-square step pad (**←** **↑** **↓** **→** -> `west`/`north`/`south`/`east`, matching `WASD`/Arrows), **Wand (Space)** (`wand`: lifts adjacent loose pieces when empty, flings carried pieces when holding), **Lift (E)** (`lift`), **Fling (F)** (`fling`), **Act (R)** (`here`: warms an adjacent Shrine, talks to an adjacent Neighbour, enters/upgrades the Cottage, enters/reads the Graveyard, or inspects adjacent pieces), **Gift (G)** (`gift-near`: gifts an adjacent Neighbour without typing their name), and **Guide** (`guide`).
- **Row 2 directional flings & meta:** **↑N (1)**, **→E (2)**, **↓S (3)**, **←W (4)** (`fling north/east/south/west`), **Survey**, **Friends**, **Charms**, **Trophies**, **Awards**, and **End Year** (`year-end` with double-click confirmation). Every button dispatches a standard text command, preserving full text-command parity across `tales play`, the console, and `tales live`.
- **Wayfinder's Almanac & Board Map (`Z` overlay):** `road-cover:wayfinder_almanac_overlay` (`source: board`, `placement: overlay`, `key: Z`) opens a 3-tab player guide and live spatial inspector: *How to Play & Recipes* (controls, recipes, weather costs), *Live Board Inspector* (held pieces with quick-fling buttons, active connected groups, nearby actors, and all board pieces including dynamic spawns with `[x, y]`, Held/Loose/Fixed badges, and `Inspect` buttons), and *Career & Village*.
- `road-cover:wayfinder_vitality_hud` is docked at `bottom_hotbar` and sourced from `party`, showing live Wanderlight (`current/max`).
- `turns` remains the only top HUD readout, keeping the bottom-right status strip compact.

The HUD state fields (`ui_*`, including `ui_weather` and `ui_weather_icon`) are event-driven script state: they are written only when a value actually changes (shrine warmth, group recipe, reunion, gift, fall or year-end weather), so the custom panel stays live without per-turn state noise. The weather tile and energy meter are bound to the live projection, so paid movement updates the meter immediately.

## Live screenshots

Captured from the campaign’s live playtest host at 1440×900 with `tales live screenshot`:

![One Clearing with the board HUD, weather tile and Wanderlight meter](../modules/road-art/source/live/live_clearing_board.png)

![Deep Forest shrine with the Hearth Charm and 60/400 Wanderlight](../modules/road-art/source/live/live_deep_forest_shrine.png)

![Hearthwood Village in Year 2 after gifts, with the weather HUD tile and energy meter](../modules/road-art/source/live/live_hearthwood_village_year2.png)

The refreshed upstream-verification proof batch (`4a4ffab5` / `#11862`–`#11865`, `#11879`–`#11880`) is on the Asset Studio Hub feed: [Road We Took — Verified Per-Room Snapping & Held-Piece Click](https://asset-studio.dragonden.stream/?p=tales-puzzler&tab=feed&batch=fd-20261217-164945-c71d320e).

## Reproduce and check

```bash
tales playtest spawn --instance rwt-ui --workspace . --campaign road-cover --seed 1 --json
tales live screenshot /tmp/clearing.png --instance rwt-ui --width 1440 --height 900 --settle-ms 1500
python3 tests/ui_check.py
```

`tests/ui_check.py` runs inside `scripts/check.sh`; it verifies the board skin’s hidden-panel flags, the campaign’s selected skin, the top-turn layout, the weather-tile binding and the custom HUD actions/energy meter. The full gate set was rerun after the UI and M3.7 changes.
