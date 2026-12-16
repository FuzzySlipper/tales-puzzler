#!/usr/bin/env python3
"""Render the M3 parity matrix as a reviewable proof board."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

import generate_p0 as p0

MODULE = p0.MODULE
ROOT = MODULE.parent.parent
MATRIX = ROOT / "docs" / "m35-parity.md"
BOARD = MODULE / "source" / "generated" / "road_m3_parity_board.png"

FAMILIES = [
    ("Hearthwood", p0.MOSS),
    ("Amberfall", p0.OCHRE),
    ("Duskwood", p0.PLUM),
    ("Frostmere", p0.TEAL),
    ("Icehollow", p0.STONE),
    ("Weaver", p0.BERRY),
]


def matrix_rows() -> list[tuple[int, str, str]]:
    rows: list[tuple[int, str, str]] = []
    for line in MATRIX.read_text().splitlines():
        if not line.startswith("|") or line.startswith("| ---") or "Proof" in line:
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) == 5 and cells[0].isdigit():
            rows.append((int(cells[0]), cells[1].replace("**", ""), cells[4].replace("`", "")))
    if len(rows) != 29:
        raise SystemExit(f"expected 29 matrix rows, found {len(rows)}")
    return rows


def main() -> None:
    rows = matrix_rows()
    font_dir = Path("/usr/share/fonts/truetype/dejavu")
    f_title = p0._font(font_dir, "DejaVuSerif-Bold.ttf", 25)
    f_sub = p0._font(font_dir, "DejaVuSans.ttf", 10)
    f_num = p0._font(font_dir, "DejaVuSans-Bold.ttf", 13)
    f_class = p0._font(font_dir, "DejaVuSans-Bold.ttf", 12)
    f_proof = p0._font(font_dir, "DejaVuSans.ttf", 9)
    f_footer = p0._font(font_dir, "DejaVuSans.ttf", 9)
    f_family = p0._font(font_dir, "DejaVuSans-Bold.ttf", 9)
    width, height = 1600, 980
    img = Image.new("RGBA", (width, height), p0.PARCHMENT + (255,))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, width - 1, 78], fill=p0.MOSS_DEEP)
    d.text((26, 10), "ROAD WE TOOK — M3 PROOF AND PARITY INDEX", font=f_title, fill=p0.CREAM)
    d.text((28, 49), "29 original Hearthwood behaviour classes · 15-year full-career run · six terrain families · proofs and fixtures tracked in docs/m35-parity.md", font=f_sub, fill=p0.CREAM)
    columns = [(28, rows[:15]), (820, rows[15:])]
    for x, group in columns:
        for index, (number, name, proof) in enumerate(group):
            y = 96 + index * 52
            if index % 2 == 1:
                d.rectangle([x - 4, y, x + 736, y + 48], fill=p0.CREAM)
            d.text((x, y + 5), f"{number:02d}", font=f_num, fill=p0.MOSS_DEEP)
            d.text((x + 38, y + 4), name, font=f_class, fill=p0.INK)
            d.text((x + 38, y + 25), "Proof: " + proof, font=f_proof, fill=p0.PLUM)
    # Family swatch strip
    for index, (family, colour) in enumerate(FAMILIES):
        x = 28 + index * 255
        d.rectangle([x, 900, x + 230, 914], fill=colour, outline=p0.INK)
        d.text((x, 919), family, font=f_family, fill=p0.INK)
    d.text((28, height - 28), "Board generated from docs/m35-parity.md by generate_m3_parity.py · paired boards: P2 interior, P3 cast, P4 terrain, P4 ambience", font=f_footer, fill=p0.INK)
    p0.save_png(img, BOARD)
    print(f"wrote {BOARD.relative_to(ROOT)}  {img.size}")


if __name__ == "__main__":
    main()
