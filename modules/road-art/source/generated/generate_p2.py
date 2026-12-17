#!/usr/bin/env python3
"""P2 Hearthwood interior batch: Wayfinder cottage tiles, props and home mockup.

Regenerates byte-for-byte:
  modules/road-art/tiles/road_interior_p2.png       6 x 32x32 interior tiles (3x2)
  modules/road-art/objects/props/bed.png
  modules/road-art/objects/props/hearth.png
  modules/road-art/objects/props/table.png
  modules/road-art/objects/props/shelf.png
  modules/road-art/source/generated/road_p2_style_board.png

Same locked thirteen-colour palette, hard alpha, 32 px native grid and
deterministic drawing as P0/P1. No reference assets are read.
"""
from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw

import generate_p0 as p0

MODULE = p0.MODULE
TILE_PATH = MODULE / "tiles" / "road_interior_p2.png"
OUT_PROPS = MODULE / "objects" / "props"
PROOF_PATH = MODULE / "source" / "generated" / "road_p2_style_board.png"

INK = p0.INK
PLUM = p0.PLUM
MOSS_DEEP = p0.MOSS_DEEP
MOSS = p0.MOSS
MEADOW = p0.MEADOW
CREAM = p0.CREAM
OCHRE = p0.OCHRE
TERRACOTTA = p0.TERRACOTTA
BERRY = p0.BERRY
HONEY = p0.HONEY
TEAL = p0.TEAL
STONE = p0.STONE
PARCHMENT = p0.PARCHMENT


def tile_wood_floor(variant: int) -> p0.Canvas:
    c = p0.Canvas(32, 32)
    c.rect(0, 0, 31, 31, OCHRE)
    # Broad hearthwood planks with ink seams and honey-lit top edges.
    for y in (7, 15, 23, 31):
        c.rect(0, y, 31, y, PLUM)
    for y in (0, 8, 16, 24):
        c.rect(0, y, 31, y, HONEY)
    # Shifted nails and grain for the second variant.
    offset = 0 if variant == 0 else 7
    for y in (3, 11, 19, 27):
        for x in (4 + offset, 18 + offset, 29 - offset):
            c.put(x % 32, y, TERRACOTTA)
    for (x0, x1, y) in ((2, 8, 4 + offset), (15, 24, 12 - offset), (6, 14, 20 + offset), (21, 28, 27 - offset)):
        c.rect(x0, y % 32, x1, y % 32, HONEY)
        c.rect(x0 + 2, (y + 1) % 32, x1 - 1, (y + 1) % 32, TERRACOTTA)
    p0.board_cell_border(c, PLUM, HONEY)
    return c


def tile_plaster_wall(variant: int) -> p0.Canvas:
    c = p0.Canvas(32, 32)
    c.rect(0, 0, 31, 31, PARCHMENT)
    c.rect(1, 1, 30, 30, CREAM)
    # Timber frame; the second variant moves the crossbeam.
    c.rect(0, 0, 3, 31, OCHRE)
    c.rect(28, 0, 31, 31, OCHRE)
    c.rect(0, 27, 31, 31, TERRACOTTA)
    c.rect(0, 0, 31, 2, HONEY)
    if variant == 0:
        c.rect(14, 3, 17, 26, OCHRE)
        c.rect(17, 3, 17, 26, TERRACOTTA)
    else:
        c.rect(9, 9, 22, 12, OCHRE)
        c.rect(9, 12, 22, 12, TERRACOTTA)
    for (x, y) in ((5, 7), (25, 18), (6, 21)):
        c.put(x, y, PARCHMENT)
    # Ink silhouettes at the inside edge read as a wall in overhead view.
    c.rect(0, 0, 31, 0, INK)
    c.rect(0, 31, 31, 31, INK)
    c.rect(0, 0, 0, 31, INK)
    c.rect(31, 0, 31, 31, INK)
    return c


def tile_rug() -> p0.Canvas:
    c = p0.Canvas(32, 32)
    c.rect(0, 0, 31, 31, TERRACOTTA)
    # Repeating weave, intentionally borderless so a larger rug is seamless.
    for y in range(0, 32, 4):
        c.rect(0, y, 31, y, HONEY)
        c.rect(0, y + 2, 31, y + 2, BERRY)
    for x in range(0, 32, 8):
        c.rect(x, 0, x, 31, PARCHMENT)
    for y in range(1, 32, 8):
        for x in range(2, 32, 8):
            c.put(x, y, CREAM)
            c.put(x + 2, y + 3, HONEY)
    return c


def tile_home_door() -> p0.Canvas:
    c = p0.Canvas(32, 32)
    c.rect(0, 0, 31, 31, STONE)
    c.rect(2, 2, 29, 31, OCHRE)
    c.rect(4, 3, 27, 30, OCHRE)
    c.rect(4, 3, 27, 6, HONEY)
    for x in (9, 15, 21):
        c.rect(x, 5, x, 29, TERRACOTTA)
    c.rect(24, 15, 26, 18, HONEY)
    c.put(25, 16, CREAM)
    c.ascii(4, 8, ("i....i", "......", "i....i", "......", "i....i", "......", "i....i", "......", "i....i", "......", "i....i", "......", "i....i", "......", "i....i", "......", "i....i", "......", "i....i"))
    c.outline(INK)
    return c


TILES = [
    ("wood_floor_a", lambda: tile_wood_floor(0)),
    ("wood_floor_b", lambda: tile_wood_floor(1)),
    ("plaster_wall_a", lambda: tile_plaster_wall(0)),
    ("plaster_wall_b", lambda: tile_plaster_wall(1)),
    ("woven_rug", tile_rug),
    ("home_door", tile_home_door),
]


def prop_bed() -> p0.Canvas:
    c = p0.Canvas(32, 32)
    # Headboard, mattress, berry quilt and pillow.
    c.rect(5, 7, 26, 29, OCHRE)
    c.rect(6, 5, 25, 9, HONEY)
    c.rect(4, 9, 27, 12, OCHRE)
    c.rect(7, 9, 24, 10, TERRACOTTA)
    c.rect(7, 12, 24, 27, CREAM)
    c.rect(8, 14, 23, 26, BERRY)
    c.rect(9, 15, 22, 16, HONEY)
    c.rect(9, 21, 22, 22, TERRACOTTA)
    c.rect(8, 13, 15, 16, PARCHMENT)
    c.rect(9, 14, 14, 15, CREAM)
    c.rect(5, 27, 26, 29, OCHRE)
    c.rect(6, 29, 25, 30, TERRACOTTA)
    c.rect(27, 13, 28, 29, TERRACOTTA)
    c.ascii(17, 17, (".c.", "cbc", ".c."))
    c.ascii(17, 23, (".h.", "hoh", ".h."))
    c.rect(10, 25, 12, 26, HONEY)
    c.rect(22, 23, 24, 24, PARCHMENT)
    c.outline(INK)
    c.put(7, 8, CREAM)
    c.put(20, 13, CREAM)
    return c


def prop_hearth() -> p0.Canvas:
    c = p0.Canvas(32, 32)
    # Chimney, stone breast, mantel and firebox.
    c.rect(10, 3, 21, 12, STONE)
    c.rect(11, 4, 20, 7, PARCHMENT)
    c.rect(13, 5, 18, 10, PLUM)
    c.rect(6, 10, 26, 29, STONE)
    c.rect(5, 12, 27, 14, OCHRE)
    c.rect(5, 12, 27, 13, HONEY)
    c.rect(8, 16, 23, 29, PLUM)
    c.rect(9, 17, 22, 28, INK)
    c.ascii(11, 18, (
        "....h....",
        "...hhh...",
        "..hhthh..",
        "..hhtth..",
        ".hhhttth.",
        ".hhtttth.",
        "..hhtth..",
        "...hhh...",
        "....h....",
    ))
    c.ascii(13, 26, ("tththt", ".tttt."))
    c.rect(7, 27, 24, 30, PLUM)
    c.rect(8, 26, 23, 27, TERRACOTTA)
    c.ascii(24, 4, ("..i", ".i.", "i.."))
    c.ascii(8, 8, ("ii.", "..i"))
    c.put(8, 11, CREAM)
    c.put(25, 15, HONEY)
    c.outline(INK)
    c.put(10, 16, CREAM)
    c.put(14, 20, CREAM)
    return c


def prop_table() -> p0.Canvas:
    c = p0.Canvas(32, 32)
    c.rect(3, 12, 28, 18, OCHRE)
    c.rect(3, 12, 28, 13, HONEY)
    c.rect(3, 18, 28, 19, TERRACOTTA)
    for x in (6, 23):
        c.rect(x, 19, x + 2, 28, OCHRE)
        c.rect(x + 2, 19, x + 2, 28, TERRACOTTA)
    c.rect(5, 26, 9, 28, OCHRE)
    c.rect(22, 26, 26, 28, OCHRE)
    # Plate, cup and a little loaf.
    c.ellipse(11.0, 14.5, 3.1, 1.6, PARCHMENT)
    c.ellipse(11.0, 14.3, 2.2, 1.0, CREAM)
    c.rect(13, 10, 16, 15, PARCHMENT)
    c.rect(13, 10, 16, 11, CREAM)
    c.put(15, 10, TEAL)
    c.ellipse(21.0, 15.0, 3.6, 2.3, HONEY)
    c.ellipse(20.0, 14.0, 1.7, 1.0, CREAM)
    c.ascii(18, 10, ("..i", ".ii", "ii."))
    c.outline(INK)
    c.put(5, 13, CREAM)
    c.put(26, 20, PLUM)
    return c


def prop_shelf() -> p0.Canvas:
    c = p0.Canvas(32, 32)
    c.rect(4, 5, 27, 30, OCHRE)
    c.rect(4, 5, 27, 7, HONEY)
    c.rect(4, 17, 27, 18, HONEY)
    c.rect(4, 25, 27, 26, HONEY)
    c.rect(4, 29, 27, 30, TERRACOTTA)
    for x in (5, 25):
        c.rect(x, 5, x + 1, 30, OCHRE)
    # Books and jars on three shelves.
    books = [
        (6, 8, 2, 7, BERRY), (9, 9, 2, 6, TEAL), (12, 8, 3, 8, HONEY),
        (16, 10, 2, 6, CREAM), (19, 8, 2, 8, TERRACOTTA), (22, 9, 3, 7, MOSS),
        (6, 19, 3, 6, CREAM), (10, 19, 2, 6, BERRY), (13, 20, 2, 5, TEAL),
        (17, 18, 3, 7, HONEY), (21, 20, 2, 5, OCHRE),
        (7, 27, 4, 3, TERRACOTTA), (19, 27, 4, 3, OCHRE),
    ]
    for (x, y, w, h, color) in books:
        c.rect(x, y, x + w - 1, y + h - 1, color)
        c.rect(x, y, x + w - 1, y, CREAM if color != CREAM else HONEY)
    c.rect(11, 26, 15, 29, TEAL)
    c.ascii(14, 22, (".me", "mme"))
    c.ascii(21, 10, (".m", "me"))
    c.outline(INK)
    c.put(6, 6, CREAM)
    c.put(16, 19, CREAM)
    return c


P2_PROPS = [
    ("prop_bed", "bed.png", prop_bed),
    ("prop_hearth", "hearth.png", prop_hearth),
    ("prop_table", "table.png", prop_table),
    ("prop_shelf", "shelf.png", prop_shelf),
]

# The review mockup uses the same 10x8 home shape and object anchors as the area.
HOME_ROWS = [
    "##########",
    "#........#",
    "#........#",
    "#........#",
    "#..rrrr..#",
    "#..rrrr..#",
    "#........#",
    "####g#####",
]
HOME_PROPS = [
    (2, 2, prop_bed, 0),
    (6, 2, prop_table, 0),
    (4, 2, None, 0),
    (2, 4, prop_bed, 0),
    (7, 4, prop_hearth, 0),
    (7, 1, prop_shelf, 0),
]


def build_tile_sheet() -> Image.Image:
    sheet = Image.new("RGBA", (3 * 32, 2 * 32), (0, 0, 0, 0))
    for index, (_name, make) in enumerate(TILES):
        x, y = (index % 3) * 32, (index // 3) * 32
        sheet.alpha_composite(make().to_image(), (x, y))
    return sheet


def render_style_board(tile_sheet: Image.Image) -> Image.Image:
    font_dir = Path("/usr/share/fonts/truetype/dejavu")
    f_title = p0._font(font_dir, "DejaVuSerif-Bold.ttf", 24)
    f_sub = p0._font(font_dir, "DejaVuSans.ttf", 11)
    f_section = p0._font(font_dir, "DejaVuSans-Bold.ttf", 12)
    f_small = p0._font(font_dir, "DejaVuSans.ttf", 9)
    f_name = p0._font(font_dir, "DejaVuSans-Bold.ttf", 10)
    width, height = 900, 610
    img = Image.new("RGBA", (width, height), PARCHMENT + (255,))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, width - 1, 58], fill=MOSS_DEEP)
    d.text((20, 11), "ROAD WE TOOK — P2 HEARTHWOOD INTERIOR BATCH", font=f_title, fill=CREAM)
    d.text((22, 38), "Wayfinder's cottage tiles, bed, hearth, table and shelf · 32 px native · generated from the locked palette", font=f_sub, fill=CREAM)

    # 10x8 cottage mockup with base and upgraded furniture.
    d.text((20, 72), "WAYFINDER'S COTTAGE — 10×8 HOME MOCKUP", font=f_section, fill=INK)
    mx, my = 20, 94
    for row, row_tiles in enumerate(HOME_ROWS):
        for col, ch in enumerate(row_tiles):
            idx = {"#": 2, ".": 0, "r": 4, "g": 5}[ch]
            tx, ty = (idx % 3) * 32, (idx // 3) * 32
            img.alpha_composite(tile_sheet.crop((tx, ty, tx + 32, ty + 32)), (mx + col * 32, my + row * 32))
    for (col, row, prop_fn, _frame) in HOME_PROPS:
        if prop_fn is None:
            continue
        img.alpha_composite(prop_fn().to_image(), (mx + col * 32, my + row * 32))
    d.rectangle([mx - 1, my - 1, mx + 320, my + 256], outline=INK, width=2)
    d.text((mx, my + 264), "Upgrades shown: guest bed, hearth, table, shelf. Rug and timber walls are tiles.", font=f_small, fill=PLUM)

    # Tile sheet review.
    tx0 = 380
    d.text((tx0, 72), "INTERIOR TILE SHEET — 6 × 32×32 (INDEX)", font=f_section, fill=INK)
    ts2 = tile_sheet.resize((3 * 64, 2 * 64), Image.NEAREST)
    img.alpha_composite(ts2, (tx0, 96))
    d.rectangle([tx0 - 1, 95, tx0 + 192, 96 + 128], outline=INK, width=1)
    for i, (name, _fn) in enumerate(TILES):
        col, row = i % 3, i // 3
        d.text((tx0 + col * 64 + 4, 96 + row * 64 + 4), str(i), font=f_small, fill=CREAM)
        d.text((tx0 + 210, 96 + i * 18), f"{i}  {name}", font=f_small, fill=INK)
    d.text((tx0 + 210, 96 + 6 * 18 + 6), "Tileset glyphs:", font=f_name, fill=INK)
    d.text((tx0 + 210, 96 + 6 * 18 + 22), ".  floor (0/1 variants)", font=f_small, fill=PLUM)
    d.text((tx0 + 210, 96 + 6 * 18 + 36), "#  plaster wall (2/3)", font=f_small, fill=PLUM)
    d.text((tx0 + 210, 96 + 6 * 18 + 50), "r  rug (4)   g  door (5)", font=f_small, fill=PLUM)

    # Props.
    px0, py0 = 20, 390
    d.text((px0, py0), "INTERIOR PROPS — 4 × 32×32 SPRITES", font=f_section, fill=INK)
    for i, (name, fname, fn) in enumerate(P2_PROPS):
        x = px0 + i * 128
        y = py0 + 24
        for yy in range(0, 96, 16):
            for xx in range(0, 96, 16):
                d.rectangle([x + xx, y + yy, x + xx + 15, y + yy + 15], fill=CREAM if ((xx // 16 + yy // 16) % 2 == 0) else PARCHMENT)
        img.alpha_composite(fn().to_image().resize((96, 96), Image.NEAREST), (x, y))
        d.rectangle([x - 1, y - 1, x + 96, y + 96], outline=INK, width=1)
        d.text((x, y + 102), name, font=f_name, fill=INK)
        d.text((x, y + 118), f"{fname}  · 32×32", font=f_small, fill=PLUM)
    d.text((px0, 560), "Review gates: 13-colour palette · readable at 32 px · hard alpha · one-pixel ink · deterministic rerun · original housing only", font=f_small, fill=INK)
    return img


def main():
    sheet = build_tile_sheet()
    p0.save_png(sheet, TILE_PATH)
    print(f"wrote {TILE_PATH.relative_to(MODULE.parent.parent)}  {sheet.size}")
    for (name, fname, fn) in P2_PROPS:
        path = OUT_PROPS / fname
        p0.save_png(fn().to_image(), path)
        print(f"wrote {path.relative_to(MODULE.parent.parent)}")
    board = render_style_board(sheet)
    p0.save_png(board, PROOF_PATH)
    print(f"wrote {PROOF_PATH.relative_to(MODULE.parent.parent)}  {board.size}")


if __name__ == "__main__":
    main()
