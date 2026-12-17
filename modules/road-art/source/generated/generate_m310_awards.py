#!/usr/bin/env python3
"""Render the M3.10.2 57-award proof board from the campaign award ledger."""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw

import generate_p0 as p0

ROOT = Path(__file__).resolve().parents[4]
CONTENT = ROOT / "modules" / "road-cover" / "source" / "content"
OUT = ROOT / "modules" / "road-art" / "source" / "generated" / "road_m310_awards.png"
WIDTH, HEIGHT = 1600, 815
ROW_H = 22


def reward_text(award: dict) -> str:
    reward = award["reward"]
    if reward["kind"] == "relationship":
        return "bond +" + str(reward.get("amount", 1))
    if reward["kind"] == "resource":
        names = {"hearth_mark": "Hearth Mark", "timber": "Timber", "berries": "Berries", "herbs": "Herbs"}
        return str(reward.get("amount", 1)) + " " + names.get(reward["currency"], reward["currency"])
    if reward["kind"] == "item":
        return "keepsake"
    if reward["kind"] == "charm":
        return "award charm"
    if reward["kind"] == "trophy":
        return "award trophy"
    if reward["kind"] == "house":
        return "cottage +" + str(reward.get("levels", 1))
    return reward["kind"]


def main() -> None:
    awards = json.loads((CONTENT / "awards.json").read_text())["awards"]
    assert len(awards) == 57
    font_dir = Path("/usr/share/fonts/truetype/dejavu")
    f_title = p0._font(font_dir, "DejaVuSerif-Bold.ttf", 23)
    f_sub = p0._font(font_dir, "DejaVuSans.ttf", 10)
    f_head = p0._font(font_dir, "DejaVuSans-Bold.ttf", 9)
    f_row = p0._font(font_dir, "DejaVuSans.ttf", 9)
    f_bold = p0._font(font_dir, "DejaVuSans-Bold.ttf", 9)
    img = Image.new("RGBA", (WIDTH, HEIGHT), p0.PARCHMENT + (255,))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, WIDTH - 1, 78), fill=p0.MOSS_DEEP)
    d.text((26, 9), "ROAD WE TOOK — M3.10.2 57 NEIGHBOUR AWARDS", font=f_title, fill=p0.CREAM)
    d.text((28, 48), "six neighbours x nine levels + three shared milestones · 7 keepsake · 13 resource · 12 charm · 7 trophy · 12 relationship · 6 house", font=f_sub, fill=p0.CREAM)
    type_color = {
        "relationship": p0.BERRY, "resource": p0.HONEY, "item": p0.MOSS,
        "charm": p0.PLUM, "trophy": p0.TEAL, "house": p0.STONE,
    }
    owner_short = {
        "marlow": "Marlow", "tansy": "Tansy", "bram": "Bram",
        "elowen": "Elowen", "rowan": "Rowan", "juniper": "Juniper", "all": "All",
    }
    col_widths = [(28, "#"), (56, "OWNER"), (132, "LVL"), (166, "TYPE"),
                  (252, "AWARD"), (522, "REWARD")]
    for column, (x, label) in enumerate([(24, "left"), (812, "right")]):
        base = 24 if column == 0 else 812
        y = 92
        for offset, label in col_widths:
            d.text((base + offset, y), label, font=f_head, fill=p0.MOSS_DEEP)
        y += 20
        for row_index in range(29):
            index = row_index + (0 if column == 0 else 29)
            if index >= len(awards):
                continue
            award = awards[index]
            top = y + row_index * ROW_H
            if row_index % 2 == 0:
                d.rectangle((base + 2, top - 2, base + 754, top + ROW_H - 3), fill=p0.CREAM)
            d.text((base + 28, top), str(index + 1), font=f_bold, fill=p0.PLUM)
            d.text((base + 56, top), owner_short.get(award["owner"], award["owner"]), font=f_row, fill=p0.INK)
            d.text((base + 132, top), "L" + str(award["level"]), font=f_row, fill=p0.INK)
            d.rectangle((base + 166, top + 2, base + 176, top + 12), fill=type_color.get(award["type"], p0.STONE))
            d.text((base + 182, top), award["type"], font=f_row, fill=p0.INK)
            name = award["name"]
            if len(name) > 30:
                name = name[:29] + "…"
            d.text((base + 252, top), name, font=f_bold, fill=p0.INK)
            d.text((base + 522, top), reward_text(award), font=f_row, fill=p0.PLUM)
    footer = "Award ledger source: modules/road-cover/source/content/awards.json · claims prove 57/57 in tests/m310-awards.script · HUD: Awards count + action · no reference payloads"
    d.line((24, HEIGHT - 26, WIDTH - 24, HEIGHT - 26), fill=p0.MOSS_DEEP, width=1)
    d.text((24, HEIGHT - 20), footer, font=f_sub, fill=p0.INK)
    img.save(OUT)
    print(f"wrote {OUT} ({WIDTH}x{HEIGHT})")


if __name__ == "__main__":
    main()
