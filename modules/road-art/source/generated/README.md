# Hearthwood P0 generators

Run from the repository root, in this order:

```bash
python3 modules/road-art/source/generated/generate_p0.py
python3 modules/road-art/source/generated/derive_p0_frames.py
python3 modules/road-art/source/generated/generate_p0_ui.py
python3 modules/road-art/source/generated/generate_p1.py
python3 modules/road-art/source/generated/generate_p2.py
python3 modules/road-art/source/generated/generate_p3.py
python3 modules/road-art/source/generated/generate_p4.py
python3 modules/road-art/source/generated/generate_audio.py
python3 modules/road-art/source/generated/generate_m3_parity.py
```

- `generate_p0.py` draws the original sheets and the review board.
- `derive_p0_frames.py` reorders the figure atlas into pose-major per-character `directional_stills` sheets and crops the individual prop sheets.
- `generate_p0_ui.py` draws the Hearthwood panel, frame, button and Wanderlight icon.
- `generate_p1.py` draws the P1/M2 recipe outputs (wood bundle, berry basket), village hub props (well, bench, cottage), Hearth Charm icon and `road_p1_style_board.png`.
- `generate_p2.py` draws the P2 interior tiles (oak floor, plaster walls, rug, door) and furniture props (bed, hearth, table, shelf), plus the Wayfinder's Cottage mockup on `road_p2_style_board.png`.
- `generate_p3.py` draws the six P3 relationship-neighbour stills from the original P0 searcher silhouette with role palettes, plus the cast board `road_p3_style_board.png`.
- `generate_p4.py` remaps the original P0 tile drawings into six locked-palette terrain blocks on `road_tiles_p4.png` and draws `road_p4_style_board.png`; the remap profile is `source/terrain_families.json`.
- `generate_audio.py` writes six deterministic four-second ambient loops into `audio/` and the waveform review board `road_p4_audio_board.png`.
- `generate_m3_parity.py` renders `docs/m35-parity.md` as the reviewable M3 proof/parity board `road_m3_parity_board.png`.

All generators are deterministic (fixed integer hashes/seeds or deterministic math), art uses the locked Hearthwood palette, and no reference game media is read.

## Later batches

- `generate_weather.py` draws the P5 weather icons and writes the four weather cue clips.
- `generate_m38_objects.py` draws the M3.8 object icons (including the M4.4 expansion curios) and the object-catalog review board.
- `generate_m39_behaviors.py` renders the M3.9 literal-behavior proof board.
- `generate_m310_awards.py` renders the M3.10.2 57-award review board.
- `generate_sfx_placeholders.py` writes the 15 UI/action/object cue clips and the replaceable-cue manifest; the M4.4 pass refreshes those clips and the four weather cues.
