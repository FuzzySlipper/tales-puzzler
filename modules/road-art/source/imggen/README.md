# Hearthwood imggen workspace

Reserved for Asset Studio `imggen` workflows, LoRA notes and palette-quantization
recipes for **backdrops, title art and concepts only** (per
`docs/art-direction.md`). Versioned ComfyUI workflows live under
`workflows/`; generated drafts and runs stay ignored
(`source/imggen/*/runs/`, `source/concepts/drafts/`).

P0 tiles, props, figures and the proof board are generated deterministically by
`../generated/generate_p0.py` — no image model is used for 32 px game art.
AI output is never trusted directly at native resolution: it is palette-mapped,
downsampled and reviewed before it can become a runtime asset.

Style prompt prefix/negative and the thirteen-colour Hearthwood palette live in
`../style.json`.
