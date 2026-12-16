#!/usr/bin/env python3
"""Slice the P0 atlases into engine-ready assets.

The style board's figure atlas is ordered character -> direction -> frame, which
is convenient for review but not for Rusty Tales' `directional_stills` sheets
(pose -> view). This script reorders each character into its own pose-major
sheet and exports every prop as a single-frame sheet for billboard rendering.
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[2]
FRAME_W = 32
FRAME_H = 48

CHARACTERS = [
    "wayfinder",
    "lost_folk",
    "searcher",
    "critter",
]

PROPS = [
    "sapling",
    "boulder",
    "berry_bush",
    "flower",
    "mushroom",
    "lantern",
    "waystone",
    "signpost",
    "gate_post_closed",
    "gate_post_open",
    "fallen_branch",
    "acorn",
]


def main() -> None:
    figures = Image.open(ROOT / "sprites/road_figures_p0.png").convert("RGBA")
    if figures.size != (FRAME_W * 8, FRAME_H * 4):
        raise SystemExit(f"unexpected figure atlas size {figures.size}")

    out_dir = ROOT / "sprites"
    out_dir.mkdir(parents=True, exist_ok=True)
    # Original columns per character are S idle, S step, E idle, E step,
    # N idle, N step, W idle, W step. The new sheet is pose-major with the
    # four compass views S, E, N, W per pose.
    view_columns = [0, 2, 4, 6]
    step_columns = [1, 3, 5, 7]
    for row, name in enumerate(CHARACTERS):
        sheet = Image.new("RGBA", (FRAME_W * 4, FRAME_H * 2), (0, 0, 0, 0))
        for pose, columns in enumerate((view_columns, step_columns)):
            for view, column in enumerate(columns):
                frame = figures.crop(
                    (
                        column * FRAME_W,
                        row * FRAME_H,
                        (column + 1) * FRAME_W,
                        (row + 1) * FRAME_H,
                    )
                )
                sheet.paste(frame, (view * FRAME_W, pose * FRAME_H))
        destination = out_dir / f"{name}_stills.png"
        sheet.save(destination)
        print(f"wrote {destination.relative_to(ROOT)}  ({sheet.width}x{sheet.height})")

    props = Image.open(ROOT / "objects/road_props_p0.png").convert("RGBA")
    if props.size != (FRAME_W * 4, FRAME_W * 3):
        raise SystemExit(f"unexpected prop atlas size {props.size}")
    prop_dir = ROOT / "objects/props"
    prop_dir.mkdir(parents=True, exist_ok=True)
    for index, name in enumerate(PROPS):
        column = index % 4
        row = index // 4
        frame = props.crop(
            (
                column * FRAME_W,
                row * FRAME_W,
                (column + 1) * FRAME_W,
                (row + 1) * FRAME_W,
            )
        )
        destination = prop_dir / f"{name}.png"
        frame.save(destination)
        print(f"wrote {destination.relative_to(ROOT)}  ({frame.width}x{frame.height})")


if __name__ == "__main__":
    main()
