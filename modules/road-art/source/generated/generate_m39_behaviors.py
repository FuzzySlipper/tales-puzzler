#!/usr/bin/env python3
"""Render the M3.9 literal 29-behavior proof board from the campaign source."""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw

import generate_p0 as p0

ROOT = Path(__file__).resolve().parents[4]
CONTENT = ROOT / "modules" / "road-cover" / "source" / "content"
OUT = ROOT / "modules" / "road-art" / "source" / "generated" / "road_m39_behaviors.png"
WIDTH, HEIGHT = 1600, 920
ROWS = 29
ROW_H = 26


def main() -> None:
    contract = json.loads((CONTENT / "behaviors.json").read_text())["flags"]
    objects = {entry["id"]: entry for entry in json.loads((CONTENT / "objects.json").read_text())["objects"]}
    assert len(contract) == ROWS
    font_dir = Path("/usr/share/fonts/truetype/dejavu")
    f_title = p0._font(font_dir, "DejaVuSerif-Bold.ttf", 24)
    f_sub = p0._font(font_dir, "DejaVuSans.ttf", 10)
    f_head = p0._font(font_dir, "DejaVuSans-Bold.ttf", 11)
    f_row = p0._font(font_dir, "DejaVuSans.ttf", 10)
    f_bold = p0._font(font_dir, "DejaVuSans-Bold.ttf", 10)
    f_footer = p0._font(font_dir, "DejaVuSans.ttf", 9)
    img = Image.new("RGBA", (WIDTH, HEIGHT), p0.PARCHMENT + (255,))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, WIDTH - 1, 78), fill=p0.MOSS_DEEP)
    d.text((26, 10), "ROAD WE TOOK — M3.9 LITERAL OBJECT BEHAVIORS", font=f_title, fill=p0.CREAM)
    d.text((28, 50), "29/29 reference behavior flags · 218 trait sets · original Hearthwood exemplars · deterministic seeded transcripts", font=f_sub, fill=p0.CREAM)
    family_color = {
        "mobility": p0.MOSS, "mutation": p0.BERRY, "environment": p0.TEAL,
        "town": p0.HONEY, "grave": p0.STONE, "presentation": p0.PLUM,
    }
    columns = [
        (26, "#"), (58, "FLAG"), (236, "FAMILY"), (344, "EXEMPLAR"),
        (704, "TRAITS"), (880, "PROOF"), (1112, "CONTRACT"),
    ]
    y = 90
    for x, label in columns:
        d.text((x, y), label, font=f_head, fill=p0.MOSS_DEEP)
    y += 23
    for index, entry in enumerate(contract, 1):
        top = y + (index - 1) * ROW_H
        if index % 2 == 0:
            d.rectangle((22, top - 2, WIDTH - 22, top + ROW_H - 3), fill=p0.CREAM)
        obj = objects[entry["exemplar"]]
        traits = obj["traits"]
        d.text((28, top), str(index), font=f_bold, fill=p0.PLUM)
        d.text((58, top), entry["flag"], font=f_bold, fill=p0.INK)
        d.rectangle((238, top + 2, 248, top + 12), fill=family_color.get(entry["family"], p0.STONE))
        d.text((254, top), entry["family"], font=f_row, fill=p0.INK)
        d.text((344, top), obj["name"] + "  [" + entry["exemplar"] + "]", font=f_row, fill=p0.INK)
        trait_text = ("grab " + ("T" if traits["grab"] else "F")
                      + " · carry " + ("T" if traits["carry"] else "F")
                      + " · step " + str(traits["stepEnergy"]))
        d.text((704, top), trait_text, font=f_row, fill=p0.PLUM)
        d.text((880, top), "tests/" + entry["proof"] + ".script", font=f_row, fill=p0.INK)
        summary = entry["summary"]
        if len(summary) > 64:
            summary = summary[:63] + "…"
        d.text((1112, top), summary, font=f_row, fill=p0.INK)
    footer_y = y + ROWS * ROW_H + 8
    d.line((26, footer_y - 8, WIDTH - 26, footer_y - 8), fill=p0.MOSS_DEEP, width=1)
    d.text((26, footer_y), "behavior garden fixture: hidden behavior-garden command · trait-gated lift, mobility, mutation/environment, town/grave/presentation transcripts · no reference payloads", font=f_footer, fill=p0.INK)
    img.save(OUT)
    print(f"wrote {OUT} ({WIDTH}x{HEIGHT})")


if __name__ == "__main__":
    main()
