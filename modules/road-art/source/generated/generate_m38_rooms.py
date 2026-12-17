#!/usr/bin/env python3
"""Render the M3.8 room-plan pool as an art/review proof board."""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw

import generate_p0 as p0

ROOT = Path(__file__).resolve().parents[4]
ROOMS = ROOT / "modules" / "road-cover" / "source" / "content" / "rooms.json"
OUT = ROOT / "modules" / "road-art" / "source" / "generated" / "road_m38_room_plans.png"
FAMILIES = ["Hearthwood", "Amberfall", "Duskwood", "Frostmere", "Icehollow", "Weaver"]
CELL = 8
TILE_W, TILE_H = 6 * CELL, 8 * CELL
COL_W = 94
ROW_H = TILE_H + 40


def main() -> None:
    document = json.loads(ROOMS.read_text())
    rooms = document["rooms"]
    font_dir = Path("/usr/share/fonts/truetype/dejavu")
    f_title = p0._font(font_dir, "DejaVuSerif-Bold.ttf", 24)
    f_sub = p0._font(font_dir, "DejaVuSans.ttf", 10)
    f_family = p0._font(font_dir, "DejaVuSans-Bold.ttf", 13)
    f_name = p0._font(font_dir, "DejaVuSans.ttf", 8)
    f_small = p0._font(font_dir, "DejaVuSans.ttf", 8)
    width = 24 + 116 + 10 * COL_W + 24
    height = 82 + 6 * ROW_H + 56
    img = Image.new("RGBA", (width, height), p0.PARCHMENT + (255,))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, width - 1, 66), fill=p0.MOSS_DEEP)
    d.text((24, 12), "ROAD WE TOOK — M3.8 ROOM PLAN POOL", font=f_title, fill=p0.CREAM)
    d.text((24, 44), "60 original 6×8 interiors · 10 per terrain family · 40 year-one plans · 43 closed sides · 3 lockless", font=f_sub, fill=p0.CREAM)
    colors = {"f": p0.MOSS, "p": p0.OCHRE, "#": p0.INK, "w": p0.TEAL}
    for family_index, family in enumerate(FAMILIES):
        y0 = 84 + family_index * ROW_H
        d.text((24, y0 + 8), family, font=f_family, fill=p0.MOSS_DEEP)
        items = [room for room in rooms if room["family"] == family]
        for column, room in enumerate(items):
            x = 24 + 116 + column * COL_W
            for row_index, row in enumerate(room["grid"]):
                for column_index, glyph in enumerate(row):
                    color = colors.get(glyph, p0.BERRY)
                    x0 = x + (COL_W - TILE_W) // 2 + column_index * CELL
                    y1 = y0 + row_index * CELL
                    d.rectangle((x0, y1, x0 + CELL - 1, y1 + CELL - 1), fill=color)
            label = room["name"]
            if len(label) > 18:
                label = label[:17] + "…"
            d.text((x + 4, y0 + TILE_H + 3), room["id"].replace("m38_room_", "Room "), font=f_name, fill=p0.INK)
            d.text((x + 4, y0 + TILE_H + 13), label, font=f_name, fill=p0.PLUM)
            d.text((x + 4, y0 + TILE_H + 24), "year " + str(room["min_year"]) + " · diff " + str(room["difficulty"]), font=f_small, fill=p0.STONE)
    d.text((24, height - 38), "legend: floor  path  hedge  stream  object (berry)  ·  room ids match source/content/rooms.json", font=f_small, fill=p0.INK)
    img.save(OUT)
    print(f"wrote {OUT} ({width}x{height})")


if __name__ == "__main__":
    main()
