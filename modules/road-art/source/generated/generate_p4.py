#!/usr/bin/env python3
"""P4 terrain-family art: six 16-tile blocks on one atlas.

Uses the original P0 tile drawings, remapped inside the locked thirteen-colour
Hearthwood palette to six terrain families. The forest's runtime tileset picks
a block with campaign.var.terrain_family. Regenerates byte-for-byte:
  modules/road-art/tiles/road_tiles_p4.png          96 x 32x32 tiles (4 x 24 grid)
  modules/road-art/source/generated/road_p4_style_board.png
"""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw

import generate_p0 as p0

MODULE = p0.MODULE
FAMILY_PATH = MODULE / "source" / "terrain_families.json"
SHEET_PATH = MODULE / "tiles" / "road_tiles_p4.png"
PROOF_PATH = MODULE / "source" / "generated" / "road_p4_style_board.png"

FAMILIES = ["Hearthwood", "Amberfall", "Duskwood", "Frostmere", "Icehollow", "Weaver"]
COLOR_NAMES = ["ink", "plum", "moss_deep", "moss", "meadow", "cream", "ochre",
               "terracotta", "berry", "honey", "teal", "stone", "parchment"]


def load_families() -> dict:
    return json.loads(FAMILY_PATH.read_text())["families"]


def family_sheet(family: str, remap: dict[str, str]) -> Image.Image:
    base = {name: getattr(p0, name.upper()) for name in COLOR_NAMES}
    try:
        for source, target in remap.items():
            setattr(p0, source.upper(), base[target])
        sheet = Image.new("RGBA", (4 * 32, 4 * 32), (0, 0, 0, 0))
        for index, (_name, make) in enumerate(p0.TILE_ORDER):
            x, y = (index % 4) * 32, (index // 4) * 32
            sheet.alpha_composite(make().to_image(), (x, y))
        return sheet
    finally:
        for name, value in base.items():
            setattr(p0, name.upper(), value)


def render_style_board(blocks: list[tuple[str, dict, Image.Image]]) -> Image.Image:
    font_dir = Path("/usr/share/fonts/truetype/dejavu")
    f_title = p0._font(font_dir, "DejaVuSerif-Bold.ttf", 24)
    f_sub = p0._font(font_dir, "DejaVuSans.ttf", 11)
    f_name = p0._font(font_dir, "DejaVuSans-Bold.ttf", 14)
    f_small = p0._font(font_dir, "DejaVuSans.ttf", 9)
    width, height = 1000, 700
    img = Image.new("RGBA", (width, height), p0.PARCHMENT + (255,))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, width - 1, 58], fill=p0.MOSS_DEEP)
    d.text((20, 10), "ROAD WE TOOK — P4 TERRAIN FAMILIES", font=f_title, fill=p0.CREAM)
    d.text((22, 38), "Six terrain blocks · the original P0 16-tile set remapped inside the locked palette · 32 px native · generated", font=f_sub, fill=p0.CREAM)
    for index, (family, info, block) in enumerate(blocks):
        col, row = index % 3, index // 3
        x = 24 + col * 324
        y = 76 + row * 302
        d.text((x, y), family, font=f_name, fill=p0.INK)
        d.text((x, y + 20), f"years {info['years']} · {info['mood']}", font=f_small, fill=p0.PLUM)
        img.alpha_composite(block.resize((256, 256), Image.NEAREST), (x, y + 36))
        d.rectangle([x - 1, y + 35, x + 256, y + 292], outline=p0.INK, width=1)
        if index == 0:
            d.text((x + 5, y + 40), "0", font=f_small, fill=p0.CREAM)
            d.text((x + 5, y + 224), "12", font=f_small, fill=p0.CREAM)
    d.text((22, height - 20), "Tileset: deep_forest_terrain · frame = family block × 16 + P0 tile index · family chosen by campaign.var.terrain_family", font=f_small, fill=p0.INK)
    return img


def main():
    families = load_families()
    blocks = []
    sheet = Image.new("RGBA", (4 * 32, len(FAMILIES) * 4 * 32), (0, 0, 0, 0))
    for index, family in enumerate(FAMILIES):
        info = families[family]
        block = family_sheet(family, info.get("palette_remap", {}))
        sheet.alpha_composite(block, (0, index * 4 * 32))
        blocks.append((family, info, block))
    p0.save_png(sheet, SHEET_PATH)
    print(f"wrote {SHEET_PATH.relative_to(MODULE.parent.parent)}  {sheet.size}")
    board = render_style_board(blocks)
    p0.save_png(board, PROOF_PATH)
    print(f"wrote {PROOF_PATH.relative_to(MODULE.parent.parent)}  {board.size}")


if __name__ == "__main__":
    main()
