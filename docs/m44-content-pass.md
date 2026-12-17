---
title: M4.4 — Optional Content Expansion Pass
type: note
status: active
tags: [m4, content, expansion, sfx, spin, placeholder]
summary: The optional M4.4 pass replaces the 21 placeholder-equivalent objects with original expansion curios, refreshes the replaceable SFX cues and adds the Orchard Watch second spin.
---

# M4.4 — Optional Content Expansion Pass

M4.4 is the optional post-parity content pass. It does not change the M3 systems contract; it replaces the remaining content placeholders, refreshes the replaceable audio cues and adds a second worked spin.

## What changed

### 21 placeholder-equivalents replaced with expansion curios

The 21 `Placeholder 01`–`Placeholder 21` catalog entries are gone. In their place are **21 original expansion curios** in the `expansion_curios` family: Hearthlight Compass, Wayfarer's Kettle, Seed-Swap Box, Moss-Covered Bell, Rain-Catching Cup, Pinecone Garland, Clover Pin, Ember Whistle, Pebble Rune, Mothwing Charm, Hearth Loaf, Winterberry Jam, Copper Dipper, Linen Apron, Garden Trowel, Quiet Windchime, Briar Basket, Star-Seed Pouch, Silver Thread, Old Orchard Key and Traveler's Map.

They are catalog-only extras: non-secret, no spawn weight and no placement, so the generated forest, the 3×3 content world, the 60 room plans and all gameplay goldens remain stable. The object catalog still holds **218** entries with **194** generated icons and **24** reused accepted sprites; the icon generator now draws the expansion family and prunes the old `placeholder_XX` assets. The generated object-catalog board is [road_m38_object_catalog.png](../modules/road-art/source/generated/road_m38_object_catalog.png).

`tests/m38_check.py` now requires **0** placeholder-equivalents, **21** expansion entries, and no expansion entries in formulas or room features. The coverage ledger keeps the reference calibration at 21 placeholder-equivalents while recording the Hearthwood replacement.

### SFX refreshed

The 19 SFX cue clips (15 UI/action/object and 4 weather) were regenerated as longer, layered M4.4 cues. They remain original deterministic synthesis and remain replaceable through [sfx_replacement_manifest.json](../modules/road-art/source/generated/sfx_replacement_manifest.json); the manifest now marks every clip `temporary: false`, `replaceable: true`. `docs/sfx-replacement.md` records the replacement path, and `tests/m310_sfx_check.py` checks the non-temporary replaceable state, WAV format, cue wiring and replacement manifest.

### Orchard Watch second spin

The second worked spin is [examples/orchard_watch/README.md](../examples/orchard_watch/README.md). It requires only `road-rules ^1.0.0` and `road-art ^1.0.0`, and adds an original 10×8 orchard with apple trees, berry bushes, a bench and a sign; a `baskets` variable and HUD readout; a guarded `harvest` action (set-event counter, stops at six) and a `rest` action. It shares no data or map with `road-cover` or River Spin.

`tests/example_spin_check.py` now validates and plays both River Spin and Orchard Watch.

## Final M4.4 state

- **Goldens:** 29/29.
- **Tracked files:** 490.
- **Runtime assets:** 264 (21 old placeholder icons removed, 21 expansion icons added; 19 audio files refreshed in place).
- **Proof boards:** 12.
- **Campaign variables:** 96; **items:** 43; **sound banks:** 4.
- **Placeholder-equivalent objects:** 0; **expansion curios:** 21; **secrets:** 122.
- **Full-career:** 2,484 lines, SHA-256 `c8fe02ba673d5031e5f89bf3f501daf6c181972ff4876a4b1ea1ec78c2d99ae3`.
- **Module graph:** 4 areas, 31 events, 0 issues.
- **Release gate:** `bash scripts/check.sh` passes all checks, including release packaging/clean-install and both extension examples.

The M3.6.3 hard/timed modes remain deliberately deferred; the out-of-scope meta systems remain absent. M4 shareable base is complete, including the optional content pass.
