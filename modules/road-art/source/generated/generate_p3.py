#!/usr/bin/env python3
"""P3 Hearthwood neighbours: six original relationship-NPC still sheets.

The six townsfolk reuse the original P0 searcher silhouette (our own artwork)
with role-specific shirt/hat palettes and names, so the cast stays inside the
locked thirteen-colour Hearthwood style. Each output is a 4-view, 2-pose
directional_stills sheet (32x48 frames) plus a review board.

Regenerates byte-for-byte:
  modules/road-art/sprites/{marlow,tansy,bram,elowen,rowan,juniper}_stills.png
  modules/road-art/source/generated/road_p3_style_board.png
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

import generate_p0 as p0

MODULE = p0.MODULE
OUT_DIR = MODULE / "sprites"
PROOF_PATH = MODULE / "source" / "generated" / "road_p3_style_board.png"

NPCS = [
    {"id": "marlow", "name": "Hearthkeeper Marlow", "role": "Keeper of the well and green", "shirt": "PLUM", "hat": "HONEY"},
    {"id": "tansy", "name": "Tansy", "role": "Baker", "shirt": "BERRY", "hat": "PARCHMENT"},
    {"id": "bram", "name": "Bram", "role": "Cooper", "shirt": "OCHRE", "hat": "MOSS_DEEP"},
    {"id": "elowen", "name": "Elowen", "role": "Weaver", "shirt": "TEAL", "hat": "STONE"},
    {"id": "rowan", "name": "Rowan", "role": "Seed-keeper", "shirt": "MOSS", "hat": "OCHRE"},
    {"id": "juniper", "name": "Juniper", "role": "Herbalist", "shirt": "STONE", "hat": "BERRY"},
]


def npc_sheet(npc: dict) -> Image.Image:
    """Build a pose-major 4x2 directional_stills sheet from the searcher base."""
    original_teal, original_ochre = p0.TEAL, p0.OCHRE
    p0.TEAL = getattr(p0, npc["shirt"])
    p0.OCHRE = getattr(p0, npc["hat"])
    try:
        frames = p0._character_frames(p0._searcher_south, p0._searcher_east, p0._searcher_north)
    finally:
        p0.TEAL = original_teal
        p0.OCHRE = original_ochre
    # p0._character_frames returns S idle/step, E idle/step, N idle/step, W idle/step.
    # The engine asset wants idle views S,E,N,W followed by step views S,E,N,W.
    ordered = [frames[0], frames[2], frames[4], frames[6], frames[1], frames[3], frames[5], frames[7]]
    sheet = Image.new("RGBA", (32 * 4, 48 * 2), (0, 0, 0, 0))
    for index, frame in enumerate(ordered):
        sheet.alpha_composite(frame.to_image(), ((index % 4) * 32, (index // 4) * 48))
    return sheet


def render_style_board(sheets: list[tuple[dict, Image.Image]]) -> Image.Image:
    font_dir = Path("/usr/share/fonts/truetype/dejavu")
    f_title = p0._font(font_dir, "DejaVuSerif-Bold.ttf", 24)
    f_sub = p0._font(font_dir, "DejaVuSans.ttf", 11)
    f_name = p0._font(font_dir, "DejaVuSans-Bold.ttf", 13)
    f_role = p0._font(font_dir, "DejaVuSans.ttf", 10)
    f_small = p0._font(font_dir, "DejaVuSans.ttf", 9)
    width, height = 980, 760
    img = Image.new("RGBA", (width, height), p0.PARCHMENT + (255,))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, width - 1, 58], fill=p0.MOSS_DEEP)
    d.text((22, 11), "ROAD WE TOOK — P3 HEARTHWOOD NEIGHBOURS", font=f_title, fill=p0.CREAM)
    d.text((24, 38), "Six relationship NPCs · original P0 searcher silhouette with role palettes · 32×48 frames · 8 frames each · shown at 2×", font=f_sub, fill=p0.CREAM)
    for row, (npc, sheet) in enumerate(sheets):
        y = 76 + row * 108
        d.text((22, y + 4), npc["name"], font=f_name, fill=p0.INK)
        d.text((22, y + 24), npc["role"], font=f_role, fill=p0.PLUM)
        d.text((22, y + 42), f"shirt {npc['shirt']} / hat {npc['hat']}", font=f_small, fill=p0.PLUM)
        x = 290
        for yy in range(0, 96, 16):
            for xx in range(0, 512, 16):
                d.rectangle([x + xx, y + yy, x + xx + 15, y + yy + 15],
                            fill=p0.CREAM if ((xx // 16 + yy // 16) % 2 == 0) else p0.PARCHMENT)
        strip = Image.new("RGBA", (8 * 32, 48), (0, 0, 0, 0))
        for i in range(4):
            strip.alpha_composite(sheet.crop((i * 32, 0, (i + 1) * 32, 48)), (i * 32, 0))
            strip.alpha_composite(sheet.crop((i * 32, 48, (i + 1) * 32, 96)), ((i + 4) * 32, 0))
        img.alpha_composite(strip.resize((512, 96), Image.NEAREST), (x, y))
        d.rectangle([x - 1, y - 1, x + 512, y + 96], outline=p0.INK, width=1)
        # The board shows the 8 frames at 2x; annotate the pose-major order.
        d.text((x, y + 100), "frames: S idle / step, E idle / step, N idle / step, W idle / step · 32×48 native", font=f_small, fill=p0.INK)
    d.text((22, height - 20), "Review gates: locked palette · readable silhouettes · no copied material · deterministic rerun · names and writing original", font=f_small, fill=p0.INK)
    return img


def main():
    sheets = []
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for npc in NPCS:
        sheet = npc_sheet(npc)
        path = OUT_DIR / f"{npc['id']}_stills.png"
        p0.save_png(sheet, path)
        sheets.append((npc, sheet))
        print(f"wrote {path.relative_to(MODULE.parent.parent)}  {sheet.size}")
    board = render_style_board(sheets)
    p0.save_png(board, PROOF_PATH)
    print(f"wrote {PROOF_PATH.relative_to(MODULE.parent.parent)}  {board.size}")


if __name__ == "__main__":
    main()
