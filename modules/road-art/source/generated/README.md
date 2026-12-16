# Hearthwood P0 generators

Run from the repository root, in this order:

```bash
python3 modules/road-art/source/generated/generate_p0.py
python3 modules/road-art/source/generated/derive_p0_frames.py
python3 modules/road-art/source/generated/generate_p0_ui.py
```

- `generate_p0.py` draws the original sheets and the review board.
- `derive_p0_frames.py` reorders the figure atlas into pose-major per-character `directional_stills` sheets and crops the individual prop sheets.
- `generate_p0_ui.py` draws the Hearthwood panel, frame, button and Wanderlight icon.

All three use fixed integer hashes/seeds and the locked Hearthwood palette. No reference game media is read.
