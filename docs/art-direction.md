---
title: Road We Took — Art & Audio Direction
type: guide
status: active
tags: [road-we-took, art-direction, asset-studio, pixel-art, audio]
summary: Original Hearthwood Storybook look for the Road We Took cover, its asset families, and the Asset Studio production pipeline.
pinned: true
---

# Road We Took — art & audio direction

## 1. The look: Hearthwood Storybook

Sun-dappled woodland commons: mossy greens, honey light, berry reds, plum shadows, round shapes, lantern-lit cottages. It should feel like a warm illustrated fable—the opposite of a grim frost-bitten survival story—while staying readable as a turn-based board game. All designs are original; only mechanics are covered. No Road Not Taken art, logos, lettering, interface layouts, or audio.

**Working labels:** the Wayfinder, Hearthwood, Wanderlight (energy), the Wayfinder's Almanac (discoveries). These live in the cover's text and can change without touching the ruleset or art IDs.

**Master palette** (no pure black or white): ink `#3B2A2A`, plum `#4B3A52`, moss-deep `#355C46`, moss `#6E9B66`, meadow `#A9C97E`, cream `#F6E5B4`, ochre `#D9A45B`, terracotta `#C96F4A`, berry `#D6585C`, honey `#F2B84B`, teal `#7EC8C4`, stone `#8B98A6`, parchment `#F3E2C0`. Build four-stop ramps for foliage, wood, and the teal→gold lock-glow.

**Scale and style conventions:**

- 32×32 native cells, 3/4 overhead, integer 2× display (the reference board comfortably fits the same 10×8 layout).
- Figures 32×48 frames, anchor `[16, 47]`, height 1.0–1.4 cells, four directions, four-frame idle and walk loops.
- One-pixel dark-ink outline at native resolution, two to three value steps, hard alpha, nearest sampling, no anti-aliasing; translucent plum ellipse shadows; ordered dither only on backdrops.
- Whatever the object, its silhouette and role must read at 32 px before detail is added.
- Warm seasonal backdrops and weather overlays, not just tint swaps; time-of-day and weather should be visible at a glance.

## 2. Asset families

**P0 — the One Clearing slice**

- Tiles: a compact terrain set with 4-bit transitions—meadow, forest floor, path, stream/pond edge, hedge/wall, stone edge—plus detail variants and one backdrop.
- Figures: Wayfinder (all four directions, idle/walk/carry), one lost-folk, one searcher, one small critter, one carryable lantern, one gate with locked/unlocked states, two pieces (sapling, boulder), a waystone shrine, a signpost.
- Interface: 9-slice panel/frame/button, skin palette, Wanderlight bar (normal/low), held-piece slots, lock badge, Almanac panel, four icons.
- FX/audio: fireflies/petals, unlock sparkle, energy puff; 8–10 SFX (footsteps, pick-up, throw/land, energy spend/low, lock, gate, rescue, UI), one short music loop and one ambience loop.

**P1 — the first year**

- Forest floor families for all six terrain kinds; cottage/town cobble, wood floor, cellar stone; four-bit path/water autotiles and wall-top sets.
- Lost folk/searcher variations, the relationship-NPC cast, 2–3 creatures, a piece family large enough for recipes and locks, trees at two growth stages, flowers, mushrooms, stumps, signs, mailboxes, benches, wells, stalls, fences, windows, chimney smoke.
- Full HUD (year, hour/weather, rescued counter, resources, charm slots), Almanac page, gift/relationship panels, title card; town/house prop set.
- Footsteps per surface, pick-up/put-down, push/swap, eat/poop, mutate, potion, door, shrine, rescue, town and house ambiences; three stinger/loop cues.

**P2 — breadth and polish**

- Remaining terrain/weather overlays and seasonal variants; additional creature and piece sets; animated water/weather; portraits and illustrated Almanac entries; additional music loops; controller/UI iconography and accessibility states.

Do not start P1 breadth before the P0 room reads and plays well. Portraits, cutscenes, custom fonts, and LoRA fine-tuning are explicitly deferred.

## 3. Module and Asset Studio layout

```text
modules/road-art/
  module.json              kind: assets, id: road-art
  assets.json              asset ids, media, frame sizes, anchors, figures, animations
  audio.json               sound assets and sound banks
  skin.json                Hearthwood interface skin
  fx.json                  declarative weather/FX recipes (when supported)
  tiles/ objects/ sprites/ ui/ audio/
  source/
    style.json             the style profile above (palette, sampling, scale, generation prefix/negative)
    generated/             deterministic Python/Pillow tile, UI, and sheet generators
    audio/                 deterministic audio synthesis scripts
    imggen/workflows/      versioned ComfyUI workflows for backdrops/concepts only
    concepts/drafts/       ignored review drafts
  .rusty-exclude           source/**, generated scratch, platform noise
```

- Runtime art and audio under `modules/road-art/` are tracked; `source/` is authored but excluded from `.rpak` bundles. `asset-studio.json` will mount `road-art` (runtime + source, writable), `road-rules` (read-only), and `road-cover` (read-only), plus the catalog categories for tiles, figures, interface, FX, audio, and concepts.
- `source/style.json` is the single source of truth for palette, sampling, outline, shadow, texel density, and generation guidance. Style validation is a gate before any batch is reviewed.
- **Tools:** deterministic Python generation is primary for tiles, autotile transitions, 9-slices, palette swaps, and pixel sheets; Asset Studio `imgops` handles cutout/montage/tight-union; `asset-studio imggen` on the ComfyUI hosts is for backdrops, title art, and concepts, then quantized/downsampled to the palette; audio uses Python synthesis and is auditioned in Asset Studio. AI output at 32 px is not trusted directly—it is reference or painted over.
- **Review gates:** palette audit, tile seam test, contact sheet in the art-proof viewer, 32 px readability check, module validation, and provenance entry. Every accepted batch records its generator version or workflow link.

## 4. Production order

1. Style profile and palette proof; lock `style.json`.
2. P0 tiles, backdrop, and UI skin; seam/readability review.
3. P0 figures and pieces with consistent anchors and shadow treatment.
4. P0 FX/SFX/music; wire the M1 room and inspect it at native and 2× scale.
5. P1 families in the order the cover needs them (year-one pieces, lost folk/searchers, town/house, weather); never ahead of the mechanic they support.
6. P2 breadth after M2 is playable.

## 5. Provenance rule

No Road Not Taken pixels, sounds, fonts, names, or UI layouts enter the repository. The palette and mood are inspired by the genre of warm woodland fables; the designs are ours. Every accepted asset family is recorded in [PROVENANCE.md](../PROVENANCE.md) with its source workflow and a no-copy check.
