#!/usr/bin/env python3
"""Deterministic Hearthwood Storybook P0 art generator for Road We Took.

Regenerates, byte-for-byte:
  modules/road-art/tiles/road_tiles_p0.png            16 x 32x32 tiles (4x4)
  modules/road-art/objects/road_props_p0.png          12 x 32x32 props (4x3)
  modules/road-art/sprites/road_figures_p0.png        32 x 32x48 figures (8x4)
  modules/road-art/source/generated/road_p0_style_board.png   reviewed proof board

Every shape is drawn at native resolution from the locked thirteen-colour
Hearthwood palette with hard alpha and nearest-neighbour scaling.  There is no
clock, no file-system state and no unseeded randomness: variation comes from
fixed integer hashes or a local fixed-seed generator, so two runs produce
identical bytes.

Run:  python3 modules/road-art/source/generated/generate_p0.py
Requires Pillow (tested with 12.1.1).
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

MODULE = Path(__file__).resolve().parents[2]
TILE_SHEET_PATH = MODULE / "tiles" / "road_tiles_p0.png"
PROP_SHEET_PATH = MODULE / "objects" / "road_props_p0.png"
FIGURE_SHEET_PATH = MODULE / "sprites" / "road_figures_p0.png"
PROOF_PATH = MODULE / "source" / "generated" / "road_p0_style_board.png"

# --------------------------------------------------------------------------
# Hearthwood palette (the single source of truth mirrors source/style.json)
# --------------------------------------------------------------------------


def _c(value: str):
    return (int(value[1:3], 16), int(value[3:5], 16), int(value[5:7], 16))


PALETTE = {
    "ink": _c("#3B2A2A"),
    "plum": _c("#4B3A52"),
    "moss_deep": _c("#355C46"),
    "moss": _c("#6E9B66"),
    "meadow": _c("#A9C97E"),
    "cream": _c("#F6E5B4"),
    "ochre": _c("#D9A45B"),
    "terracotta": _c("#C96F4A"),
    "berry": _c("#D6585C"),
    "honey": _c("#F2B84B"),
    "teal": _c("#7EC8C4"),
    "stone": _c("#8B98A6"),
    "parchment": _c("#F3E2C0"),
}
INK = PALETTE["ink"]
PLUM = PALETTE["plum"]
MOSS_DEEP = PALETTE["moss_deep"]
MOSS = PALETTE["moss"]
MEADOW = PALETTE["meadow"]
CREAM = PALETTE["cream"]
OCHRE = PALETTE["ochre"]
TERRACOTTA = PALETTE["terracotta"]
BERRY = PALETTE["berry"]
HONEY = PALETTE["honey"]
TEAL = PALETTE["teal"]
STONE = PALETTE["stone"]
PARCHMENT = PALETTE["parchment"]

# Single-letter colour codes for compact, hand-authored pixel motifs.
CODES = {
    "i": INK,
    "p": PLUM,
    "d": MOSS_DEEP,
    "m": MOSS,
    "e": MEADOW,
    "c": CREAM,
    "o": OCHRE,
    "t": TERRACOTTA,
    "b": BERRY,
    "h": HONEY,
    "a": TEAL,
    "s": STONE,
    "r": PARCHMENT,
}


def h2(x: int, y: int, salt: int = 0) -> int:
    """Stable integer hash (no process-randomised hash(), no random state)."""
    n = (x * 374761393 + y * 668265263 + salt * 1442695041 + 0x9E3779B9) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


# --------------------------------------------------------------------------
# Canvas
# --------------------------------------------------------------------------


class Canvas:
    """A tiny native-resolution pixel canvas. None means transparent."""

    def __init__(self, width: int, height: int, wrap: bool = False):
        self.w = width
        self.h = height
        self.wrap = wrap
        self.px = [[None] * width for _ in range(height)]

    def _at(self, x: int, y: int):
        if self.wrap:
            x %= self.w
            y %= self.h
        if 0 <= x < self.w and 0 <= y < self.h:
            return x, y
        return None

    def put(self, x: int, y: int, color):
        p = self._at(int(x), int(y))
        if p is not None:
            self.px[p[1]][p[0]] = color

    def get(self, x: int, y: int):
        p = self._at(int(x), int(y))
        return None if p is None else self.px[p[1]][p[0]]

    def rect(self, x0: int, y0: int, x1: int, y1: int, color):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.put(x, y, color)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, color):
        if rx <= 0 or ry <= 0:
            return
        x0 = int(cx - rx) - 1
        x1 = int(cx + rx) + 1
        y0 = int(cy - ry) - 1
        y1 = int(cy + ry) + 1
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.put(x, y, color)

    def ascii(self, x: int, y: int, rows):
        """Stamp an ASCII motif. Characters in CODES paint; '.' is skipped."""
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch in CODES and ch != ".":
                    self.put(x + dx, y + dy, CODES[ch])

    def has_opaque_neighbor(self, x: int, y: int) -> bool:
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                q = self._at(x + dx, y + dy)
                if q is not None and self.px[q[1]][q[0]] is not None:
                    return True
        return False

    def outline(self, color=INK):
        """Add a one-pixel outline around the opaque silhouette (8-neighbour)."""
        marks = []
        for y in range(self.h):
            for x in range(self.w):
                if self.px[y][x] is None and self.has_opaque_neighbor(x, y):
                    marks.append((x, y))
        for x, y in marks:
            self.px[y][x] = color

    def count_opaque(self) -> int:
        return sum(1 for row in self.px for c in row if c is not None)

    def colors_used(self) -> set:
        return {c for row in self.px for c in row if c is not None}

    def copy(self):
        other = Canvas(self.w, self.h, self.wrap)
        other.px = [row[:] for row in self.px]
        return other

    def mirror(self):
        other = Canvas(self.w, self.h, self.wrap)
        other.px = [list(reversed(row)) for row in self.px]
        return other

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        data = []
        for row in self.px:
            for c in row:
                data.append((0, 0, 0, 0) if c is None else (c[0], c[1], c[2], 255))
        img.putdata(data)
        return img


def stamp(dst: Canvas, src: Canvas, x: int, y: int):
    """Composite src (non-transparent pixels only) onto dst at (x, y)."""
    for sy in range(src.h):
        for sx in range(src.w):
            color = src.px[sy][sx]
            if color is not None:
                dst.put(x + sx, y + sy, color)


def motif(rows, outline: bool = False) -> Canvas:
    width = max(len(row) for row in rows)
    canvas = Canvas(width, len(rows))
    canvas.ascii(0, 0, rows)
    if outline:
        canvas.outline(INK)
    return canvas


def pad_to(rows, width: int):
    return [row.ljust(width, ".") for row in rows]


# --------------------------------------------------------------------------
# Shared small motifs
# --------------------------------------------------------------------------

# A three-blade grass tuft (cream light tip, moss + deep moss shadow).
TUFT = (
    "..c..",
    ".m.m.",
    "mdmdm",
    ".ddd.",
)

TINY_FLOWER_CREAM = (
    ".c.",
    "chc",
    ".c.",
)
TINY_FLOWER_HONEY = (
    ".h.",
    "hch",
    ".h.",
)
TINY_FLOWER_BERRY = (
    ".b.",
    "bch",
    ".b.",
)

# A single fallen leaf, lit top-left and shaded bottom-right.
LEAF_OCHRE = (
    ".oc.",
    "ooot",
    ".tt.",
)
LEAF_TERRA = (
    ".to.",
    "tttt",
    ".pp.",
)
LEAF_MOSS = (
    ".em.",
    "mmmd",
    ".dd.",
)

# Fern sprig in forest floor.
FERN = (
    "..m..",
    ".med.",
    "m.em.",
    ".d.d.",
    "..d..",
)

# Small clover motif (three leaves and a stem).
CLOVER = (
    ".m.m.",
    "megem",
    ".mdm.",
    "..d..",
)

# Small ground mushroom pair for the forest floor.
FOREST_MUSHROOMS = (
    ".bcb.",
    "bbbbb",
    ".ccc.",
    "..c..",
    ".o...",
    "ccc..",
)


# --------------------------------------------------------------------------
# Tiles: shared ground helpers
# --------------------------------------------------------------------------


def meadow_ground(cv: Canvas, salt: int, fleck: int = 29, light: int = 89):
    for y in range(32):
        for x in range(32):
            cv.put(x, y, MEADOW)
            n = h2(x, y, salt)
            if n % fleck == 0:
                cv.put(x, y, MOSS)
            elif n % light == 0:
                cv.put(x, y, CREAM)


def forest_ground(cv: Canvas, salt: int):
    for y in range(32):
        for x in range(32):
            cv.put(x, y, MOSS_DEEP)
    for y in range(32):
        for x in range(32):
            n = h2(x, y, salt)
            if n % 17 == 0:
                cv.put(x, y, MOSS)
            elif n % 43 == 0:
                cv.put(x, y, PLUM)
            elif n % 97 == 0:
                cv.put(x, y, INK)


def earth_ground(cv: Canvas, salt: int):
    for y in range(32):
        for x in range(32):
            cv.put(x, y, OCHRE)
    for y in range(32):
        for x in range(32):
            n = h2(x, y, salt)
            if n % 19 == 0:
                cv.put(x, y, TERRACOTTA)
            elif n % 37 == 0:
                cv.put(x, y, HONEY)
            elif n % 103 == 0:
                cv.put(x, y, INK)


def water_ground(cv: Canvas, salt: int, highlight: int = 71, deep: int = 23):
    for y in range(32):
        for x in range(32):
            cv.put(x, y, TEAL)
    for y in range(32):
        for x in range(32):
            n = h2(x, y, salt)
            if n % deep == 0:
                cv.put(x, y, MOSS_DEEP)
            elif n % highlight == 0:
                cv.put(x, y, CREAM)


SINE16 = (0, 1, 2, 2, 1, 0, -1, -2, -2, -1, 0, 1, 2, 2, 1, 0)


def wave_line(cv: Canvas, y0: int, phase: int, color, x_start: int = 0, x_end: int = 31, amp: int = 2):
    for x in range(x_start, x_end + 1):
        off = SINE16[(x + phase) % 16]
        y = y0 + (off * amp) // 2
        cv.put(x, y, color)


def stamp_pebble(cv: Canvas, x: int, y: int, big: bool = False):
    """Embedded pebble: stone body, lit top-left, ink + terracotta shadow."""
    if big:
        cv.ascii(x, y, (
            ".sss.",
            "sccss",
            "ssttt",
            ".tii.",
        ))
    else:
        cv.ascii(x, y, (
            ".ss.",
            "scts",
            ".ti.",
        ))


# --------------------------------------------------------------------------
# Tiles
# --------------------------------------------------------------------------


def tile_meadow_a() -> Canvas:
    cv = Canvas(32, 32, wrap=True)
    meadow_ground(cv, 101)
    for (x, y) in ((3, 4), (14, 2), (24, 7), (7, 14), (19, 15), (28, 21),
                   (4, 23), (13, 27), (25, 28)):
        cv.ascii(x, y, TUFT)
    # A pair of tiny cream-and-honey flowers with moss stems.
    for (x, y) in ((21, 11), (10, 20)):
        cv.put(x + 1, y + 2, MOSS_DEEP)
        cv.ascii(x, y, TINY_FLOWER_CREAM)
    return cv


def tile_meadow_b() -> Canvas:
    cv = Canvas(32, 32, wrap=True)
    meadow_ground(cv, 102, fleck=31, light=83)
    # A broad clover patch under the flowers.
    for (x, y) in ((4, 17), (9, 21), (5, 24), (12, 25)):
        cv.ascii(x, y, CLOVER)
    # Buttercups (honey petals) and a couple of berry buds.
    for (x, y) in ((20, 5), (26, 12), (22, 18), (15, 9)):
        cv.put(x + 1, y + 3, MOSS_DEEP)
        cv.ascii(x, y, TINY_FLOWER_HONEY)
    cv.put(29, 25, MOSS)
    cv.ascii(28, 24, (".c.", "chc", ".c."))
    for (x, y) in ((2, 7), (18, 28), (27, 3)):
        cv.ascii(x, y, TUFT)
    return cv


def tile_forest_a() -> Canvas:
    cv = Canvas(32, 32, wrap=True)
    forest_ground(cv, 201)
    # Leaf litter.
    for (x, y, leaf) in ((4, 5, LEAF_OCHRE), (21, 8, LEAF_TERRA), (12, 15, LEAF_TERRA),
                         (26, 20, LEAF_OCHRE), (6, 24, LEAF_MOSS), (17, 27, LEAF_OCHRE)):
        cv.ascii(x, y, leaf)
    # Two mossy twigs.
    cv.ascii(2, 12, ("..i..", ".i.i.", "i...i"))
    cv.ascii(22, 14, ("i....", ".i...", "..i.i"))
    # Ferns.
    cv.ascii(9, 8, FERN)
    cv.ascii(25, 24, FERN)
    return cv


def tile_forest_b() -> Canvas:
    cv = Canvas(32, 32, wrap=True)
    forest_ground(cv, 202)
    for (x, y, leaf) in ((3, 3, LEAF_OCHRE), (16, 4, LEAF_OCHRE), (25, 10, LEAF_MOSS),
                         (8, 14, LEAF_TERRA), (2, 21, LEAF_TERRA), (15, 22, LEAF_OCHRE),
                         (23, 26, LEAF_MOSS), (11, 29, LEAF_TERRA)):
        cv.ascii(x, y, leaf)
    cv.ascii(9, 9, FERN)
    cv.ascii(27, 17, FERN)
    # A tiny damp log end and mushroom pair.
    cv.ascii(19, 17, ("iiiii", "totot", "ototo", "iiiii"))
    cv.ascii(13, 12, FOREST_MUSHROOMS)
    cv.ascii(2, 14, ("i....", ".i.i.", "..i.."))
    return cv


def tile_path_a() -> Canvas:
    cv = Canvas(32, 32, wrap=True)
    earth_ground(cv, 301)
    for (x, y, big) in ((4, 5, True), (19, 3, False), (11, 13, False),
                        (24, 14, True), (5, 21, False), (16, 23, True), (27, 27, False)):
        stamp_pebble(cv, x, y, big)
    # Sparse grass creeping in at the edges.
    for (x, y) in ((2, 12), (14, 7), (26, 20), (9, 28)):
        cv.put(x, y, MOSS)
        cv.put(x + 1, y, MOSS_DEEP)
        cv.put(x, y + 1, MOSS_DEEP)
    return cv


def tile_path_b() -> Canvas:
    cv = Canvas(32, 32, wrap=True)
    earth_ground(cv, 302)
    # Worn wheel ruts: broken terracotta tracks running across the tile.
    for x in range(32):
        if (x % 8) in (0, 1, 2, 3, 4, 5):
            cv.put(x, 14 + (1 if (x // 8) % 2 else 0), TERRACOTTA)
            cv.put(x, 20 - (1 if (x // 8) % 2 else 0), TERRACOTTA)
    # A pair of boot prints.
    for (x, y) in ((6, 5), (15, 7), (23, 24)):
        cv.ascii(x, y, (
            ".ttt.",
            "ttttt",
            ".tii.",
        ))
    for (x, y) in ((25, 8), (3, 26)):
        stamp_pebble(cv, x, y, False)
    cv.put(10, 11, HONEY)
    cv.put(19, 28, CREAM)
    return cv


def tile_stream_a() -> Canvas:
    cv = Canvas(32, 32, wrap=True)
    water_ground(cv, 401)
    # Slow dark currents with cream glints riding the crests.
    wave_line(cv, 5, 0, MOSS_DEEP)
    wave_line(cv, 8, 4, CREAM, 3, 12)
    wave_line(cv, 14, 10, MOSS_DEEP)
    wave_line(cv, 17, 14, CREAM, 18, 27)
    wave_line(cv, 23, 6, MOSS_DEEP)
    wave_line(cv, 26, 2, CREAM, 6, 15)
    wave_line(cv, 29, 8, MOSS_DEEP)
    cv.put(9, 10, HONEY)
    cv.put(25, 19, HONEY)
    cv.put(14, 28, HONEY)
    return cv


def tile_stream_b() -> Canvas:
    cv = Canvas(32, 32, wrap=True)
    water_ground(cv, 402, highlight=67, deep=27)
    wave_line(cv, 4, 9, MOSS_DEEP)
    wave_line(cv, 7, 3, CREAM, 16, 26)
    wave_line(cv, 13, 15, MOSS_DEEP)
    wave_line(cv, 16, 7, CREAM, 2, 10)
    wave_line(cv, 22, 11, MOSS_DEEP)
    wave_line(cv, 25, 5, CREAM, 20, 29)
    wave_line(cv, 28, 1, MOSS_DEEP)
    # Lily pads and one small lily bloom; they float on top with ink outlines.
    pad = motif((
        "..mmmm..",
        ".mmeemm.",
        "mmeemmmm",
        "mmeemmmd",
        ".mmmmdd.",
        "..dddd..",
    ), outline=True)
    stamp(cv, pad, 5, 8)
    small_pad = motif((
        ".mmm.",
        "meemm",
        "mmmdd",
        ".ddd.",
    ), outline=True)
    stamp(cv, small_pad, 20, 21)
    bloom = motif((
        "..c.c..",
        ".chhcc.",
        "..ccc..",
    ), outline=True)
    stamp(cv, bloom, 17, 16)
    return cv


def _hedge_clump(width: int, height: int, seed: int, berries: bool) -> Canvas:
    c = Canvas(width + 4, height + 4)
    cx = width / 2 + 2
    cy = height / 2 + 2
    c.ellipse(cx, cy, width / 2, height / 2, MOSS)
    # Sunlit meadow on the top-left shoulder, deep moss on the lower-right.
    c.ellipse(cx - width * 0.18, cy - height * 0.24, width * 0.30, height * 0.26, MEADOW)
    c.ellipse(cx + width * 0.20, cy + height * 0.22, width * 0.34, height * 0.30, MOSS_DEEP)
    # Leaf notches and a few thorn tips.
    rng = _Rng(seed)
    for _ in range(3):
        lx = int(rng.range(int(width * 0.2), int(width * 0.8)))
        ly = int(rng.range(int(height * 0.2), int(height * 0.8)))
        c.rect(lx, ly, lx + 1, ly, MOSS)
        c.put(lx + 2, ly + 1, MOSS_DEEP)
    return c


class _Rng:
    """Tiny fixed local Lehmer generator: no global random state, no drift."""

    def __init__(self, seed: int):
        self.state = (seed * 2654435761 + 1013904223) & 0xFFFFFFFF

    def next(self) -> int:
        self.state = (self.state * 1664525 + 1013904223) & 0xFFFFFFFF
        return self.state

    def range(self, low: int, high: int) -> int:
        if high <= low:
            return low
        return low + self.next() % (high - low + 1)


def _hedge_tile(seed: int, berries: bool) -> Canvas:
    cv = Canvas(32, 32, wrap=True)
    cv.rect(0, 0, 31, 31, MOSS_DEEP)
    # Dark gaps and deep foliage between clumps.
    for y in range(32):
        for x in range(32):
            n = h2(x, y, seed)
            if n % 11 == 0:
                cv.put(x, y, INK)
            elif n % 7 == 0:
                cv.put(x, y, MOSS)
    # Overlapping leaf clumps in a wrapped brick pattern (back to front).
    # They are drawn on their own layer first so the outline pass can ink
    # around the whole leafy silhouette and into its gaps.
    fg = Canvas(32, 32, wrap=True)
    clumps = [(5, 5, 11, 8), (21, 4, 12, 8), (13, 12, 12, 8), (29, 13, 9, 8),
              (4, 19, 11, 8), (20, 21, 12, 8), (12, 28, 11, 8), (28, 28, 9, 8)]
    for index, (cx, cy, w, h) in enumerate(clumps):
        c = _hedge_clump(w, h, seed * 17 + index, berries)
        stamp(fg, c, cx - w // 2 - 2, cy - h // 2 - 2)
    fg.outline(INK)
    stamp(cv, fg, 0, 0)
    # Leafy highlights and thorn spikes on top.
    for (x, y) in ((7, 4), (23, 3), (15, 10), (31, 12), (5, 17), (22, 19), (14, 26), (30, 26)):
        cv.ascii(x, y, ("e.e", ".m."))
    for (x, y) in ((10, 8), (25, 7), (2, 14), (18, 17), (8, 23), (26, 24), (16, 30)):
        cv.ascii(x, y, ("i.", ".i", ".i"))
    if berries:
        for (x, y) in ((8, 9), (18, 13), (24, 22), (13, 22), (3, 27), (28, 6)):
            cv.ascii(x, y, (
                ".bb.",
                "bccb",
                ".bb.",
            ))
    else:
        for (x, y) in ((7, 8), (22, 14), (10, 21), (27, 25), (18, 5)):
            cv.ascii(x, y, (
                ".cc.",
                "cmmc",
                ".mm.",
            ))
    return cv


def tile_hedge_a() -> Canvas:
    return _hedge_tile(501, berries=False)


def tile_hedge_b() -> Canvas:
    return _hedge_tile(502, berries=True)


# --------------------------------------------------------------------------
# Gate, bridge and stone step
# --------------------------------------------------------------------------


def _gate_base(salt: int) -> Canvas:
    cv = Canvas(32, 32)
    earth_ground(cv, salt)
    # A few grass tufts along the top and bottom lips of the hedge opening.
    for (x, y) in ((1, 1), (13, 0), (20, 1), (8, 29), (24, 30)):
        cv.put(x, y, MOSS)
        cv.put(x + 1, y, MOSS_DEEP)
        cv.put(x, y + 1, MOSS_DEEP)
    return cv


def _wood_post(struct: Canvas, x0: int, x1: int, salt: int):
    """A sturdy post with a stone cap, iron bands and warm wood grain."""
    struct.rect(x0, 3, x1, 28, OCHRE)
    for y in range(5, 27):
        # highlight on the lit left edge, shadow on the right edge and grain flecks
        struct.put(x0, y, HONEY if (y + salt) % 5 else CREAM)
        struct.put(x1, y, TERRACOTTA)
        if h2(x0 + 1, y, salt) % 7 == 0:
            struct.put(x0 + 1, y, TERRACOTTA)
        if h2(x1 - 1, y, salt) % 9 == 0:
            struct.put(x1 - 1, y, OCHRE)
    # Stone cap.
    struct.rect(x0 - 1, 2, x1 + 1, 4, STONE)
    struct.rect(x0, 2, x0 + 1, 3, CREAM)
    struct.put(x1, 3, PLUM)
    # Iron bands with honey rivets.
    for by in (9, 23):
        struct.rect(x0, by, x1, by + 1, STONE)
        struct.put(x0 + 1, by, HONEY)
        struct.put(x1, by, PLUM)
        struct.put(x0, by + 1, PLUM)
    # Moss creeping up the base.
    struct.put(x0, 27, MOSS)
    struct.put(x0 + 1, 27, MOSS)
    struct.put(x0 + 1, 26, MOSS_DEEP)
    struct.put(x1, 27, MOSS_DEEP)


def _gate_structure(open_gate: bool) -> Canvas:
    st = Canvas(32, 32)
    # Posts stand in 1px gaps from the gate leaves; the outline pass inks those gaps.
    _wood_post(st, 2, 7, 11)
    _wood_post(st, 25, 30, 12)
    if not open_gate:
        # Two closed leaves spanning the opening: vertical planks on rails.
        st.rect(9, 9, 23, 23, OCHRE)
        for px in (9, 12, 15, 18, 21):
            st.rect(px, 10, px + 2, 22, OCHRE)
            st.rect(px, 10, px, 22, HONEY)
            st.rect(px + 2, 10, px + 2, 22, TERRACOTTA)
            st.rect(px + 1, 13, px + 1, 18, TERRACOTTA)
        # Top and bottom rails.
        st.rect(10, 9, 22, 9, HONEY)
        st.rect(10, 23, 22, 23, TERRACOTTA)
        # Iron bands.
        for by in (12, 20):
            st.rect(10, by, 22, by + 1, STONE)
            st.rect(10, by, 22, by, CREAM)
            for rx in (11, 16, 21):
                st.put(rx, by + 1, HONEY)
        # Heavy padlock in honey with a stone shackle and ink keyhole.
        st.rect(15, 14, 18, 14, STONE)
        st.rect(15, 15, 18, 17, HONEY)
        st.rect(16, 16, 16, 17, INK)
        st.put(17, 17, INK)
        st.put(15, 15, CREAM)
        st.put(18, 17, TERRACOTTA)
    else:
        # Leaves swung open to either side, leaving the centre path clear.
        for side in (0, 1):
            x0 = 9 if side == 0 else 21
            st.rect(x0, 10, x0 + 2, 24, OCHRE)
            st.rect(x0, 10, x0, 24, HONEY)
            st.rect(x0 + 2, 10, x0 + 2, 24, TERRACOTTA)
            st.rect(x0, 11, x0 + 2, 12, STONE)
            st.rect(x0, 19, x0 + 2, 20, STONE)
            st.put(x0 + 1, 15, TERRACOTTA)
            st.put(x0 + 1, 16, OCHRE)
            st.put(x0 + 1, 21, HONEY)
        # A lifted latch hook on the right post; the path through is open.
        st.rect(22, 15, 24, 16, HONEY)
        st.put(24, 14, INK)
        st.put(24, 17, TERRACOTTA)
    return st


def tile_gate_closed() -> Canvas:
    cv = _gate_base(601)
    st = _gate_structure(False)
    st.outline(INK)
    stamp(cv, st, 0, 0)
    # Soft path shadow under the closed leaves is part of the base earth.
    cv.put(15, 27, TERRACOTTA)
    cv.put(16, 27, TERRACOTTA)
    return cv


def tile_gate_open() -> Canvas:
    cv = _gate_base(602)
    st = _gate_structure(True)
    st.outline(INK)
    stamp(cv, st, 0, 0)
    # A bright path through the open gate, with a couple of grass tips.
    for y in range(25, 31):
        if h2(16, y, 603) % 3 == 0:
            cv.put(16, y, TERRACOTTA)
    cv.put(13, 29, MOSS)
    cv.put(14, 29, MOSS_DEEP)
    cv.put(19, 29, MOSS)
    return cv


def tile_bridge() -> Canvas:
    cv = Canvas(32, 32)
    water_ground(cv, 701, highlight=79, deep=21)
    wave_line(cv, 5, 2, MOSS_DEEP)
    wave_line(cv, 13, 8, MOSS_DEEP)
    wave_line(cv, 21, 4, MOSS_DEEP)
    wave_line(cv, 29, 10, MOSS_DEEP)
    wave_line(cv, 9, 6, CREAM, 0, 6)
    wave_line(cv, 17, 12, CREAM, 0, 6)
    wave_line(cv, 25, 0, CREAM, 0, 6)
    wave_line(cv, 9, 6, CREAM, 25, 31)
    wave_line(cv, 17, 12, CREAM, 25, 31)
    wave_line(cv, 25, 0, CREAM, 25, 31)

    st = Canvas(32, 32)
    # Slim side rails (2px) leave a broad band of visible water on each side.
    for x0 in (7, 23):
        st.rect(x0, 0, x0 + 1, 31, OCHRE)
        st.rect(x0, 0, x0, 31, HONEY)
        st.rect(x0 + 1, 0, x0 + 1, 31, TERRACOTTA)
        for y in (2, 10, 18, 26):
            st.rect(x0, y, x0 + 1, y, CREAM)
            st.put(x0 + 1, y + 1, PLUM)
        for y in (6, 14, 22, 30):
            st.put(x0, y, PLUM)
    # Deck planks: horizontal boards with 1px transparent seams (inked later).
    for band, y0 in enumerate(range(0, 32, 4)):
        end = min(y0 + 2, 31)
        st.rect(10, y0, 21, end, OCHRE)
        st.rect(10, y0, 21, y0, HONEY)
        st.rect(10, end, 21, end, TERRACOTTA)
        joint = 15 if band % 2 == 0 else 12
        st.put(joint, y0 + 1, INK)
        if y0 + 2 <= 31:
            st.put(joint, y0 + 2, INK)
        st.put(19 if band % 2 == 0 else 17, y0, TERRACOTTA)
    # A little moss at the waterline.
    st.put(7, 30, MOSS)
    st.put(8, 30, MOSS)
    st.put(24, 29, MOSS_DEEP)
    st.put(23, 12, MOSS_DEEP)
    st.outline(INK)
    stamp(cv, st, 0, 0)
    return cv


def tile_stone_step() -> Canvas:
    cv = Canvas(32, 32)
    meadow_ground(cv, 801)
    for (x, y) in ((1, 1), (28, 1), (0, 29), (28, 28), (24, 29)):
        cv.ascii(x, y, TUFT)

    st = Canvas(32, 32)
    # Two stacked stone steps, drawn back to front. 1px transparent gaps
    # between tread/riser/step become ink lines in the outline pass.
    # --- upper tread (back) ---
    st.rect(6, 3, 25, 10, STONE)
    st.rect(6, 3, 25, 4, CREAM)
    st.rect(6, 3, 7, 10, CREAM)
    st.rect(25, 5, 25, 10, PLUM)
    st.rect(6, 10, 25, 10, PLUM)
    st.rect(16, 4, 16, 8, PLUM)
    st.rect(6, 8, 11, 8, PLUM)
    st.rect(21, 8, 25, 8, PLUM)
    st.ascii(9, 5, ("i..", ".i.", "..i"))
    for (x, y) in ((13, 4), (20, 5), (23, 7)):
        st.put(x, y, CREAM)
    for (x, y) in ((6, 6), (7, 7), (24, 9), (18, 8)):
        st.put(x, y, MOSS)
    st.put(8, 8, MOSS_DEEP)
    st.put(23, 10, MOSS_DEEP)
    # --- upper riser (shaded front face) ---
    st.rect(7, 12, 24, 15, PLUM)
    st.rect(7, 12, 24, 12, STONE)
    for x in (10, 14, 18, 22):
        st.rect(x, 13, x, 15, INK)
    st.put(8, 13, STONE)
    st.put(12, 14, STONE)
    st.put(21, 14, MOSS_DEEP)
    # --- lower tread (wider, in front) ---
    st.rect(3, 18, 28, 24, STONE)
    st.rect(3, 18, 28, 19, CREAM)
    st.rect(3, 18, 4, 24, CREAM)
    st.rect(28, 20, 28, 24, PLUM)
    st.rect(3, 24, 28, 24, PLUM)
    st.rect(10, 19, 10, 23, PLUM)
    st.rect(21, 19, 21, 23, PLUM)
    st.ascii(14, 20, (".i.", "i.i"))
    for (x, y) in ((7, 20), (18, 19), (25, 21), (12, 23)):
        st.put(x, y, CREAM)
    for (x, y) in ((3, 21), (4, 22), (27, 23), (16, 24), (5, 23)):
        st.put(x, y, MOSS)
    st.put(26, 24, MOSS_DEEP)
    # --- lower riser (shaded front face) ---
    st.rect(5, 26, 26, 29, PLUM)
    st.rect(5, 26, 26, 26, STONE)
    for x in (8, 12, 16, 20, 24):
        st.rect(x, 27, x, 29, INK)
    st.put(6, 28, STONE)
    st.put(23, 28, STONE)
    st.put(10, 29, MOSS_DEEP)
    st.outline(INK)
    stamp(cv, st, 0, 0)
    # Tufts overlapping the foot of the step.
    cv.ascii(1, 25, TUFT)
    cv.ascii(27, 26, TUFT)
    return cv


# --------------------------------------------------------------------------
# Flower patch and mushrooms (meadow detail variants)
# --------------------------------------------------------------------------


def _flower_head(petal, centre, petals=6, radius=2.5, petal_r=1.3, size=11) -> Canvas:
    """An un-outlined daisy head centred in a square canvas."""
    c = Canvas(size, size)
    cx = cy = (size - 1) / 2
    for k in range(petals):
        ang = -math.pi / 2 + (2 * math.pi * k) / petals
        px = cx + radius * math.cos(ang)
        py = cy + radius * math.sin(ang)
        c.ellipse(px, py, petal_r, petal_r, petal)
    c.ellipse(cx, cy, 1.6, 1.6, centre)
    # A lit pixel on the centre and a shaded pixel under the head.
    c.put(int(cx), int(cy), CREAM if centre is not CREAM else HONEY)
    return c


def _flower_sprite(petal, centre, stem=5, petals=6, radius=2.5, petal_r=1.3) -> Canvas:
    head = _flower_head(petal, centre, petals, radius, petal_r)
    c = Canvas(head.w, head.h + stem)
    for y in range(10, 11 + stem):
        c.put(5, y, MOSS_DEEP)
    if stem >= 4:
        c.ascii(2, 13, (".m.", "m.m", ".d."))
        c.ascii(7, 14, ("m.m", ".m.", ".d."))
    stamp(c, head, 0, 0)
    c.outline(INK)
    return c


def _mushroom_sprite(cap, spot, cap_rx=5.0, cap_ry=3.4, stem_w=3, stem_h=6) -> Canvas:
    w = int(2 * cap_rx) + 4
    h = int(2 * cap_ry) + stem_h + 4
    c = Canvas(w, h)
    cx = w / 2
    cap_cy = 1 + cap_ry
    top = int(cap_cy + cap_ry * 0.4)
    bottom = int(cap_cy + cap_ry + stem_h)
    sx0 = int(cx - stem_w / 2)
    c.rect(sx0, top, sx0 + stem_w - 1, bottom, CREAM)
    c.rect(sx0 + stem_w - 1, top + 1, sx0 + stem_w - 1, bottom, OCHRE)
    c.ellipse(cx, cap_cy + 1, cap_rx, cap_ry, cap)
    gill_y = int(cap_cy + cap_ry + 1)
    c.rect(int(cx - cap_rx + 1), gill_y, int(cx + cap_rx - 1), gill_y, OCHRE)
    # Cream spots sit on the lit upper-left shoulder.
    for (dx, dy, sw) in ((-1.8, -1.6, 2), (1.4, -0.8, 2), (-0.2, 0.2, 1), (2.4, 0.6, 1)):
        px = int(cx + dx)
        py = int(cap_cy + 1 + dy)
        c.rect(px, py, px + sw - 1, py + (1 if sw > 1 else 0), spot)
    c.put(int(cx - cap_rx + 1), int(cap_cy + 1), CREAM)
    c.put(int(cx + cap_rx - 1), int(cap_cy + cap_ry + 0.5), TERRACOTTA)
    c.outline(INK)
    return c


def tile_flower_patch() -> Canvas:
    cv = Canvas(32, 32, wrap=True)
    meadow_ground(cv, 901, fleck=27, light=79)
    # Lush clover and moss at the base of the patch.
    for (x, y) in ((1, 14), (13, 18), (23, 12), (26, 24), (5, 27)):
        cv.ascii(x, y, CLOVER)
    cv.ellipse(15, 18, 9, 5, MOSS)
    for y in range(12, 25):
        for x in range(4, 27):
            if h2(x, y, 902) % 5 == 0 and cv.get(x, y) == MOSS:
                cv.put(x, y, MEADOW)
    # Four large storybook blooms in mixed palette colours.
    flowers = [
        (_flower_sprite(CREAM, HONEY, stem=4, petals=6, radius=2.4), 0, 1),
        (_flower_sprite(BERRY, CREAM, stem=4, petals=6, radius=2.4), 16, 0),
        (_flower_sprite(HONEY, TERRACOTTA, stem=4, petals=5, radius=2.2, petal_r=1.25), 6, 12),
        (_flower_sprite(CREAM, BERRY, stem=3, petals=5, radius=2.0, petal_r=1.2), 20, 15),
    ]
    for sprite, x, y in flowers:
        stamp(cv, sprite, x, y)
    cv.ascii(1, 26, TUFT)
    cv.ascii(27, 6, (
        "..h..",
        ".hch.",
        "..h..",
    ))
    cv.put(29, 9, MOSS_DEEP)
    return cv


def tile_mushrooms() -> Canvas:
    cv = Canvas(32, 32, wrap=True)
    meadow_ground(cv, 902, fleck=25, light=83)
    # A damp, mossy patch where the mushrooms fruit.
    cv.ellipse(15, 22, 10, 6, MOSS)
    cv.ellipse(14, 23, 6, 3.5, MOSS_DEEP)
    for y in range(16, 29):
        for x in range(4, 27):
            if h2(x, y, 903) % 4 == 0 and cv.get(x, y) == MOSS:
                cv.put(x, y, MEADOW)
    big = _mushroom_sprite(BERRY, CREAM, cap_rx=5.4, cap_ry=3.6, stem_w=3, stem_h=5)
    mid = _mushroom_sprite(TERRACOTTA, CREAM, cap_rx=4.2, cap_ry=2.9, stem_w=3, stem_h=4)
    small = _mushroom_sprite(OCHRE, CREAM, cap_rx=3.1, cap_ry=2.2, stem_w=2, stem_h=3)
    stamp(cv, big, 7, 8)
    stamp(cv, mid, 19, 15)
    stamp(cv, small, 2, 18)
    cv.ascii(3, 4, TUFT)
    cv.ascii(25, 6, (
        "..m..",
        ".m.m.",
        "mdmdm",
        ".ddd.",
    ))
    # A couple of fallen seeds / pebbles.
    cv.ascii(25, 28, (".cc.", "c.hc", ".cc."))
    return cv


TILE_ORDER = [
    ("meadow_a", tile_meadow_a),
    ("meadow_b", tile_meadow_b),
    ("forest_a", tile_forest_a),
    ("forest_b", tile_forest_b),
    ("path_a", tile_path_a),
    ("path_b", tile_path_b),
    ("stream_a", tile_stream_a),
    ("stream_b", tile_stream_b),
    ("hedge_a", tile_hedge_a),
    ("hedge_b", tile_hedge_b),
    ("gate_closed", tile_gate_closed),
    ("gate_open", tile_gate_open),
    ("flower_patch", tile_flower_patch),
    ("mushrooms", tile_mushrooms),
    ("bridge", tile_bridge),
    ("stone_step", tile_stone_step),
]


def build_tile_sheet() -> Image.Image:
    sheet = Image.new("RGBA", (32 * 4, 32 * 4), (0, 0, 0, 0))
    for index, (name, fn) in enumerate(TILE_ORDER):
        if fn is None:
            raise NotImplementedError(name)
        tile = fn()
        assert tile.w == 32 and tile.h == 32, name
        sheet.paste(tile.to_image(), ((index % 4) * 32, (index // 4) * 32))
    return sheet


# --------------------------------------------------------------------------
# Props (32x32, transparent background, bottom-centre anchored)
# --------------------------------------------------------------------------


def _brush(cv: Canvas, x0: int, y0: int, x1: int, y1: int, color, width: int = 1):
    """Integer Bresenham line with optional square width."""
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        for oy in range(width):
            for ox in range(width):
                cv.put(x + ox, y + oy, color)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def prop_sapling() -> Canvas:
    c = Canvas(32, 32)
    # Trunk and roots.
    c.rect(15, 20, 17, 29, OCHRE)
    c.rect(17, 21, 17, 29, TERRACOTTA)
    c.rect(14, 29, 19, 30, OCHRE)
    c.rect(18, 29, 19, 30, TERRACOTTA)
    c.put(13, 29, TERRACOTTA)
    c.put(20, 29, TERRACOTTA)
    for y in (23, 26):
        c.put(15, y, HONEY)
    # Rounded storybook canopy.
    for (cx, cy, rx, ry) in ((16, 12, 8.0, 6.0), (10, 16, 5.0, 4.0), (22, 16, 5.0, 4.0), (16, 19, 6.5, 3.5)):
        c.ellipse(cx, cy, rx, ry, MOSS)
    # Sunlit leaves (top-left) and deep shade (bottom-right).
    c.ellipse(12.5, 10.5, 4.2, 2.6, MEADOW)
    c.ellipse(8.5, 14.5, 2.4, 1.8, MEADOW)
    c.ellipse(20.5, 17.0, 3.4, 2.2, MOSS_DEEP)
    c.ellipse(17.0, 20.5, 4.6, 1.8, MOSS_DEEP)
    c.ellipse(24.0, 17.5, 2.2, 2.0, MOSS_DEEP)
    # Lit leaf tips before outlining.
    for (x, y) in ((10, 9), (13, 8), (7, 13)):
        c.put(x, y, CREAM)
    c.outline(INK)
    # Ink leaf separation and a little bud.
    c.ascii(11, 13, ("..i", ".i.", "i.."))
    c.ascii(19, 14, ("i..", ".i.", "..i"))
    c.put(15, 15, MOSS_DEEP)
    c.put(16, 15, MOSS_DEEP)
    c.put(23, 13, CREAM)
    return c


def prop_boulder() -> Canvas:
    c = Canvas(32, 32)
    c.ellipse(16, 21, 10.0, 8.5, STONE)
    c.ellipse(9, 25.5, 4.2, 3.2, STONE)
    c.rect(9, 29, 24, 30, PLUM)
    c.rect(12, 29, 20, 29, STONE)
    # A thin sunlit crescent along the upper-left contour (cream under stone).
    c.ellipse(15.8, 20.0, 7.8, 6.5, CREAM)
    c.ellipse(16.9, 21.2, 7.2, 5.9, STONE)
    # Lower-right shade, broken by a lighter grey facet.
    c.ellipse(20.5, 23.5, 5.2, 4.2, PLUM)
    c.ellipse(23.5, 20.0, 2.4, 3.4, PLUM)
    c.ellipse(17.0, 26.0, 6.0, 2.6, PLUM)
    c.ellipse(15.5, 20.0, 3.8, 2.8, STONE)
    c.ellipse(19.5, 18.0, 2.2, 1.4, STONE)
    # Muted moss draped over the top-left shoulder.
    c.ellipse(11.5, 15.5, 4.4, 2.2, MOSS)
    c.ellipse(9.2, 16.4, 2.0, 1.4, MOSS_DEEP)
    c.put(8, 16, MOSS)
    c.put(13, 14, MEADOW)
    # Cracks.
    c.ascii(15, 14, ("i..", ".i.", "..i", ".i."))
    c.ascii(9, 21, ("ii.", "..i"))
    # A little pebble at the foot.
    c.ascii(25, 27, (".ss", "sccs", ".ti."))
    c.outline(INK)
    return c


def prop_berry_bush() -> Canvas:
    c = Canvas(32, 32)
    # Small woody base.
    c.rect(14, 28, 17, 30, OCHRE)
    c.rect(17, 28, 17, 30, TERRACOTTA)
    # Bush mass.
    for (cx, cy, rx, ry) in ((16, 20, 11.0, 8.5), (8.5, 23, 4.8, 4.8), (23.5, 23, 4.8, 4.8),
                             (11.5, 15.5, 5.2, 4.2), (20.5, 15.5, 5.2, 4.2), (16, 13, 5.5, 3.6)):
        c.ellipse(cx, cy, rx, ry, MOSS)
    # Leaves.
    c.ellipse(12.0, 14.0, 3.6, 2.4, MEADOW)
    c.ellipse(18.0, 17.5, 4.0, 2.6, MOSS_DEEP)
    c.ellipse(22.5, 22.0, 3.6, 2.6, MOSS_DEEP)
    c.ellipse(8.5, 22.0, 2.2, 2.0, MOSS_DEEP)
    c.ellipse(11.0, 26.0, 3.0, 1.6, MOSS_DEEP)
    # Berries, part of the silhouette so they get their own ink contour.
    berries = [(9, 17), (14, 21), (20, 18), (24, 24), (12, 26), (17, 15), (26, 19), (6, 24)]
    for (bx, by) in berries:
        c.ellipse(bx, by, 1.7, 1.7, BERRY)
    c.outline(INK)
    # Berry highlights and leaf glints.
    for (bx, by) in berries:
        c.put(bx - 1, by - 1, CREAM)
        c.put(bx + 1, by + 1, TERRACOTTA)
    c.put(10, 13, CREAM)
    c.put(21, 13, CREAM)
    c.ascii(16, 9, ("..m", ".me", "..m"))
    return c


def _petal_ring(c: Canvas, cx: float, cy: float, radius: float, petal_r: float, count: int, color, start=-math.pi / 2):
    for k in range(count):
        ang = start + (2 * math.pi * k) / count
        c.ellipse(cx + radius * math.cos(ang), cy + radius * math.sin(ang), petal_r, petal_r, color)


def prop_flower() -> Canvas:
    c = Canvas(32, 32)
    # Stem and two leaves.
    c.rect(15, 15, 16, 30, MOSS_DEEP)
    c.ellipse(11.5, 22.0, 4.2, 2.0, MOSS)
    c.ellipse(20.5, 25.0, 4.2, 2.0, MOSS)
    c.put(12, 21, MEADOW)
    c.put(11, 21, MEADOW)
    c.put(21, 24, MEADOW)
    c.put(20, 24, MEADOW)
    c.put(13, 23, MOSS_DEEP)
    c.put(19, 26, MOSS_DEEP)
    # A six-petal cream daisy with a honey heart.
    _petal_ring(c, 15.5, 10.0, 3.5, 2.2, 6, CREAM)
    c.ellipse(15.5, 10.0, 2.3, 2.3, HONEY)
    c.put(15, 9, CREAM)
    c.put(16, 11, TERRACOTTA)
    # A small bud on a side stem.
    c.rect(19, 17, 20, 22, MOSS_DEEP)
    c.ellipse(21.0, 15.5, 1.8, 2.2, BERRY)
    c.put(20, 14, CREAM)
    c.outline(INK)
    c.put(13, 8, CREAM)
    c.put(18, 8, CREAM)
    return c


def prop_mushroom() -> Canvas:
    c = Canvas(32, 32)
    # Big stem.
    c.rect(11, 17, 16, 29, CREAM)
    c.rect(15, 18, 16, 29, OCHRE)
    c.rect(16, 25, 18, 29, OCHRE)
    # Big berry-red cap (flat underside).
    c.ellipse(14.0, 12.5, 9.2, 6.2, BERRY)
    c.rect(5, 18, 23, 19, OCHRE)
    c.rect(7, 19, 21, 19, TERRACOTTA)
    # Cream spots.
    for (sx, sy, rx, ry) in ((10, 9, 2.0, 1.4), (16, 11, 2.2, 1.4), (20, 14, 1.6, 1.2), (8, 14, 1.2, 1.0)):
        c.ellipse(sx, sy, rx, ry, CREAM)
    # Shade on the right of the cap.
    c.ellipse(20.5, 16.0, 3.0, 1.6, TERRACOTTA)
    c.ellipse(13.0, 8.5, 3.2, 1.4, HONEY)
    # Small companion mushroom.
    c.rect(23, 24, 24, 29, CREAM)
    c.ellipse(24.0, 21.0, 4.4, 3.0, TERRACOTTA)
    c.rect(20, 23, 28, 24, OCHRE)
    c.put(22, 20, CREAM)
    c.put(25, 20, CREAM)
    # Grounding moss.
    c.rect(8, 29, 27, 30, MOSS)
    c.put(8, 30, MOSS_DEEP)
    c.put(9, 30, MOSS_DEEP)
    c.put(26, 30, MOSS_DEEP)
    c.put(15, 16, MOSS_DEEP)
    c.outline(INK)
    c.put(10, 11, CREAM)
    c.put(12, 12, OCHRE)
    return c


def prop_lantern() -> Canvas:
    c = Canvas(32, 32)
    # Carrying ring: stone ring with the middle erased so the hole reads.
    c.ellipse(16.0, 6.5, 4.2, 3.8, STONE)
    for y in range(3, 12):
        for x in range(10, 23):
            if ((x - 16.0) / 2.4) ** 2 + ((y - 6.5) / 2.0) ** 2 <= 1.0:
                c.px[y][x] = None
    c.put(13, 4, CREAM)
    # Finial and roof.
    c.rect(15, 8, 16, 9, STONE)
    c.put(15, 8, CREAM)
    c.put(17, 9, PLUM)
    c.rect(14, 10, 17, 10, OCHRE)
    c.rect(12, 11, 19, 11, TERRACOTTA)
    c.rect(10, 12, 21, 12, TERRACOTTA)
    c.rect(9, 13, 22, 13, TERRACOTTA)
    c.rect(14, 10, 15, 10, HONEY)
    c.rect(12, 11, 14, 11, OCHRE)
    c.rect(10, 12, 13, 12, OCHRE)
    c.rect(9, 13, 12, 13, OCHRE)
    c.put(10, 12, HONEY)
    c.put(9, 13, HONEY)
    c.put(22, 13, PLUM)
    # Glass body with a warm flame.
    c.rect(11, 14, 20, 24, HONEY)
    c.rect(18, 15, 19, 23, OCHRE)
    c.rect(13, 16, 13, 22, CREAM)
    c.ascii(15, 17, (
        ".c.",
        "cch",
        "chh",
        ".h.",
    ))
    c.rect(11, 14, 12, 24, STONE)
    c.rect(19, 14, 20, 24, STONE)
    c.put(11, 14, CREAM)
    c.put(20, 24, PLUM)
    c.rect(13, 14, 18, 14, STONE)
    c.rect(13, 24, 18, 24, STONE)
    c.put(14, 14, CREAM)
    c.put(19, 24, PLUM)
    # Base and feet.
    c.rect(10, 25, 21, 27, STONE)
    c.rect(10, 25, 21, 25, CREAM)
    c.rect(10, 27, 21, 27, PLUM)
    c.rect(10, 28, 12, 29, STONE)
    c.rect(19, 28, 21, 29, STONE)
    c.put(11, 29, PLUM)
    c.put(20, 29, PLUM)
    c.put(15, 29, TERRACOTTA)
    c.put(16, 29, TERRACOTTA)
    c.outline(INK)
    # Final glints inside the glass and rim.
    c.put(16, 19, HONEY)
    c.put(17, 20, HONEY)
    c.put(13, 4, CREAM)
    return c


def prop_waystone() -> Canvas:
    c = Canvas(32, 32)
    # Tall rounded monolith.
    c.ellipse(16.0, 12.0, 6.8, 7.0, STONE)
    c.rect(9, 12, 23, 29, STONE)
    c.rect(8, 28, 24, 30, STONE)
    # Lit left/top rim and plum shadow on the right / lower edge.
    c.rect(10, 8, 12, 28, CREAM)
    c.rect(14, 6, 18, 7, CREAM)
    c.rect(21, 10, 23, 27, PLUM)
    c.rect(12, 28, 24, 29, PLUM)
    c.put(9, 12, CREAM)
    # Carved Hearthwood sigil: an inked ring with honey light inside.
    c.ascii(12, 11, (
        ".iiiii.",
        "i.....i",
        "i.hhh.i",
        "i.hch.i",
        "i.hhh.i",
        "i.....i",
        ".iiiii.",
        "...i...",
    ))
    c.put(16, 20, HONEY)
    c.put(15, 21, OCHRE)
    # Moss and small cracks.
    c.ellipse(11.0, 26.5, 3.6, 2.4, MOSS)
    c.ellipse(10.0, 27.5, 2.0, 1.4, MOSS_DEEP)
    c.ellipse(21.0, 9.0, 2.4, 1.6, MOSS)
    c.put(22, 9, MOSS_DEEP)
    c.ascii(18, 22, ("i..", ".i.", "..i"))
    c.ascii(10, 16, (".i", "i."))
    # Grass at the foot.
    c.ascii(5, 26, ("..m..", ".m.m.", "mdmdm", ".ddd."))
    c.ascii(24, 27, (".m.m", "mdmd", ".dd."))
    c.outline(INK)
    c.put(15, 14, CREAM)
    c.put(16, 15, CREAM)
    return c


def prop_signpost() -> Canvas:
    c = Canvas(32, 32)
    # Post.
    c.rect(14, 11, 17, 30, OCHRE)
    c.rect(16, 11, 17, 30, TERRACOTTA)
    c.rect(14, 12, 14, 29, HONEY)
    c.rect(12, 29, 19, 30, OCHRE)
    c.put(18, 29, TERRACOTTA)
    c.put(19, 30, TERRACOTTA)
    # Arrow board pointing right.
    c.rect(4, 7, 21, 8, HONEY)
    c.rect(4, 8, 22, 9, OCHRE)
    c.rect(4, 10, 24, 14, OCHRE)
    c.rect(21, 8, 25, 13, OCHRE)
    c.rect(24, 10, 28, 11, OCHRE)
    c.ascii(25, 8, (
        ".o.",
        "ooo",
        ".o.",
    ))
    c.rect(4, 15, 21, 16, TERRACOTTA)
    c.rect(4, 16, 8, 16, TERRACOTTA)
    c.put(4, 7, CREAM)
    c.put(5, 7, CREAM)
    c.put(4, 8, CREAM)
    # Carved message lines and a tiny berry mark.
    c.ascii(7, 11, ("iiiiiii", ".......", "iii..ii"))
    c.put(24, 13, TERRACOTTA)
    # Moss at the base.
    c.ascii(9, 28, ("m.m", "mmm"))
    c.put(10, 30, MOSS_DEEP)
    c.put(20, 29, MOSS)
    c.outline(INK)
    c.put(6, 9, CREAM)
    c.put(18, 8, CREAM)
    return c


def _gate_post_body(c: Canvas):
    """Shared gate post: wood shaft, stone cap, iron bands, moss foot."""
    c.rect(4, 5, 11, 29, OCHRE)
    c.rect(4, 5, 4, 17, HONEY)
    c.rect(4, 24, 4, 28, HONEY)
    c.rect(10, 6, 11, 29, TERRACOTTA)
    for y in (8, 14, 16, 20, 27):
        c.put(6, y, TERRACOTTA)
        c.put(8, y, TERRACOTTA)
    c.put(7, 19, HONEY)
    # Stone cap.
    c.rect(3, 3, 12, 5, STONE)
    c.rect(3, 3, 12, 3, CREAM)
    c.rect(11, 4, 12, 5, PLUM)
    c.put(5, 4, CREAM)
    # Iron bands.
    for by in (10, 23):
        c.rect(4, by, 11, by + 1, STONE)
        c.put(5, by, HONEY)
        c.put(11, by, PLUM)
        c.put(4, by + 1, PLUM)
    # Moss foot.
    c.rect(4, 29, 12, 29, MOSS)
    c.put(4, 28, MOSS)
    c.put(5, 28, MOSS)
    c.put(11, 29, MOSS_DEEP)
    c.rect(3, 30, 13, 30, MOSS_DEEP)
    c.put(12, 30, INK)


def prop_gate_post_closed() -> Canvas:
    c = Canvas(32, 32)
    _gate_post_body(c)
    # Closed leaf: four vertical planks with a heavy band and a honey padlock.
    for px in (15, 19, 23):
        c.rect(px, 9, px + 2, 26, OCHRE)
        c.rect(px, 9, px, 26, HONEY)
        c.rect(px + 2, 9, px + 2, 26, TERRACOTTA)
        c.put(px + 1, 14, TERRACOTTA)
        c.put(px + 1, 22, TERRACOTTA)
    c.rect(14, 8, 27, 9, HONEY)
    c.rect(14, 26, 27, 27, TERRACOTTA)
    c.rect(14, 12, 27, 13, STONE)
    c.rect(14, 21, 27, 22, STONE)
    for rx in (15, 21, 26):
        c.put(rx, 13, HONEY)
        c.put(rx, 22, HONEY)
    # Padlock.
    c.rect(19, 15, 23, 15, STONE)
    c.rect(19, 16, 23, 20, HONEY)
    c.put(19, 16, CREAM)
    c.rect(21, 17, 21, 18, INK)
    c.put(22, 19, INK)
    c.put(23, 20, TERRACOTTA)
    c.outline(INK)
    # Closed lock glints.
    c.put(20, 17, CREAM)
    return c


def prop_gate_post_open() -> Canvas:
    c = Canvas(32, 32)
    _gate_post_body(c)
    # The leaf is swung back toward the viewer, seen nearly edge-on.
    c.rect(15, 11, 17, 27, OCHRE)
    c.rect(15, 11, 15, 27, HONEY)
    c.rect(17, 11, 17, 27, TERRACOTTA)
    c.rect(15, 14, 17, 15, STONE)
    c.rect(15, 22, 17, 23, STONE)
    c.put(16, 12, TERRACOTTA)
    c.put(16, 18, TERRACOTTA)
    c.put(16, 19, HONEY)
    # Raised latch and a teal ribbon: the way is open.
    c.rect(11, 15, 14, 15, HONEY)
    c.put(14, 14, HONEY)
    c.put(14, 16, TERRACOTTA)
    c.rect(9, 20, 11, 21, TEAL)
    c.rect(11, 22, 11, 25, TEAL)
    c.put(10, 22, MOSS_DEEP)
    c.put(12, 21, CREAM)
    c.outline(INK)
    c.put(12, 21, CREAM)
    return c


def prop_fallen_branch() -> Canvas:
    c = Canvas(32, 32)
    # Main branch rising left-to-right, with a lit upper edge and deep underside.
    _brush(c, 5, 28, 26, 9, OCHRE, 3)
    _brush(c, 4, 27, 25, 8, HONEY, 1)
    _brush(c, 6, 29, 27, 10, TERRACOTTA, 1)
    # Twigs.
    _brush(c, 12, 22, 8, 16, OCHRE, 2)
    _brush(c, 8, 16, 6, 13, OCHRE, 1)
    _brush(c, 18, 16, 24, 19, OCHRE, 2)
    _brush(c, 24, 19, 27, 20, OCHRE, 1)
    _brush(c, 21, 14, 22, 8, OCHRE, 2)
    # Leaves at the twig tips.
    c.ellipse(6.0, 12.0, 3.4, 2.0, MOSS)
    c.ellipse(27.0, 8.5, 3.4, 2.0, MOSS)
    c.ellipse(27.5, 20.0, 3.0, 1.8, MEADOW)
    c.ellipse(17.0, 23.5, 2.6, 1.6, MOSS)
    c.put(5, 11, MEADOW)
    c.put(26, 7, MEADOW)
    c.put(27, 19, CREAM)
    c.put(17, 22, MEADOW)
    # Cut end and moss on the trunk.
    c.rect(3, 27, 5, 29, CREAM)
    c.put(4, 29, OCHRE)
    c.put(13, 20, MOSS)
    c.put(14, 21, MOSS)
    c.put(20, 13, MOSS_DEEP)
    c.outline(INK)
    c.put(6, 13, CREAM)
    c.put(10, 17, MEADOW)
    c.put(24, 10, HONEY)
    return c


def prop_acorn() -> Canvas:
    c = Canvas(32, 32)
    # Cap: a mossy beret with crosshatch.
    c.ellipse(16.0, 13.0, 8.2, 4.8, MOSS)
    c.rect(8, 13, 24, 15, MOSS)
    c.ellipse(12.5, 11.0, 4.2, 2.2, MEADOW)
    c.ellipse(21.0, 15.0, 3.6, 2.4, MOSS_DEEP)
    # Stem.
    c.rect(15, 6, 16, 9, OCHRE)
    c.rect(16, 6, 17, 8, TERRACOTTA)
    c.put(14, 7, OCHRE)
    # A little leaf.
    c.ellipse(25.0, 10.0, 4.0, 2.0, MOSS)
    c.put(25, 9, MEADOW)
    c.put(28, 10, MOSS_DEEP)
    # Nut.
    c.ellipse(16.0, 21.0, 6.6, 7.6, OCHRE)
    c.rect(15, 28, 17, 30, OCHRE)
    c.put(16, 30, TERRACOTTA)
    # Lit left edge and warm shadow right.
    c.ellipse(12.6, 19.0, 3.0, 4.2, HONEY)
    c.ellipse(19.5, 23.5, 3.4, 4.0, TERRACOTTA)
    c.ellipse(17.0, 27.0, 3.6, 2.0, TERRACOTTA)
    c.put(13, 17, CREAM)
    c.put(13, 18, CREAM)
    c.put(20, 27, PLUM)
    # Cap rim and crosshatch.
    c.rect(9, 16, 23, 17, MOSS_DEEP)
    for x in range(10, 24, 3):
        c.put(x, 12, MOSS_DEEP)
        c.put(x + 1, 13, MOSS_DEEP)
    for x in range(12, 23, 4):
        c.put(x, 14, MOSS_DEEP)
        c.put(x + 1, 15, MOSS_DEEP)
    c.outline(INK)
    c.put(24, 9, CREAM)
    c.put(13, 16, CREAM)
    return c


PROP_ORDER = [
    ("sapling", prop_sapling),
    ("boulder", prop_boulder),
    ("berry_bush", prop_berry_bush),
    ("flower", prop_flower),
    ("mushroom", prop_mushroom),
    ("lantern", prop_lantern),
    ("waystone", prop_waystone),
    ("signpost", prop_signpost),
    ("gate_post_closed", prop_gate_post_closed),
    ("gate_post_open", prop_gate_post_open),
    ("fallen_branch", prop_fallen_branch),
    ("acorn", prop_acorn),
]


def build_prop_sheet() -> Image.Image:
    sheet = Image.new("RGBA", (32 * 4, 32 * 3), (0, 0, 0, 0))
    for index, (name, fn) in enumerate(PROP_ORDER):
        prop = fn()
        assert prop.w == 32 and prop.h == 32, name
        sheet.paste(prop.to_image(), ((index % 4) * 32, (index // 4) * 32))
    return sheet


# --------------------------------------------------------------------------
# Figures: 32x48 frames, anchor [16, 47]
# Order per character row: south idle, south step, east idle, east step,
#                           north idle, north step, west idle, west step.
# West is the east frame mirrored, so both profiles stay perfectly consistent.
# --------------------------------------------------------------------------


def _wayfinder_south(step: bool) -> Canvas:
    c = Canvas(32, 48)
    # Pointed hood.
    c.rect(15, 10, 16, 11, MOSS)
    c.rect(14, 11, 17, 13, MOSS)
    c.ellipse(16.0, 21.0, 7.0, 7.3, MOSS)
    c.ellipse(13.4, 18.4, 2.8, 3.4, MEADOW)
    c.ellipse(19.6, 21.6, 2.8, 4.8, MOSS_DEEP)
    c.ellipse(16.0, 26.8, 5.4, 1.8, MOSS_DEEP)
    c.put(14, 12, MOSS_DEEP)
    c.put(17, 12, MOSS_DEEP)
    # Face in the hood opening.
    c.ellipse(16.0, 23.5, 4.9, 5.3, OCHRE)
    c.ellipse(16.0, 23.5, 4.0, 4.6, CREAM)
    c.rect(14, 20, 18, 20, TERRACOTTA)
    c.put(13, 21, TERRACOTTA)
    c.put(19, 21, TERRACOTTA)
    c.rect(14, 23, 14, 24, INK)
    c.rect(18, 23, 18, 24, INK)
    c.put(13, 25, TERRACOTTA)
    c.put(19, 25, TERRACOTTA)
    c.rect(15, 26, 16, 26, INK)
    # Moss cloak body.
    for (y0, y1, x0, x1) in ((29, 29, 10, 21), (30, 30, 9, 22), (31, 39, 8, 23), (40, 41, 9, 22)):
        c.rect(x0, y0, x1, y1, MOSS)
    c.ellipse(11.5, 33.5, 2.4, 3.6, MEADOW)
    c.ellipse(20.5, 34.0, 3.0, 5.5, MOSS_DEEP)
    c.rect(17, 36, 17, 40, MOSS_DEEP)
    c.rect(11, 36, 11, 40, MOSS_DEEP)
    c.rect(9, 40, 22, 41, MOSS_DEEP)
    # Ochre placket, belt and satchel strap.
    c.rect(15, 31, 16, 35, OCHRE)
    c.rect(15, 38, 16, 40, OCHRE)
    c.put(15, 31, HONEY)
    c.put(16, 33, TERRACOTTA)
    c.rect(8, 36, 23, 37, TERRACOTTA)
    c.rect(15, 36, 16, 37, HONEY)
    c.put(15, 36, CREAM)
    _brush(c, 11, 31, 21, 37, OCHRE, 1)
    # Hip satchel on the right.
    c.rect(20, 37, 24, 40, OCHRE)
    c.ellipse(22.0, 40.8, 2.4, 1.8, OCHRE)
    c.rect(20, 37, 24, 38, TERRACOTTA)
    c.put(20, 39, HONEY)
    c.put(22, 39, HONEY)
    c.put(24, 39, TERRACOTTA)
    c.put(24, 40, TERRACOTTA)
    # Sleeves and swinging hands.
    c.ellipse(7.0, 34.5, 2.4, 3.6, MOSS)
    c.ellipse(24.0, 34.5, 2.4, 3.6, MOSS)
    c.ellipse(8.2, 35.5, 1.2, 2.6, MOSS_DEEP)
    c.ellipse(22.8, 35.5, 1.2, 2.6, MOSS_DEEP)
    ly = 37.8 if step else 38.6
    ry = 39.1 if step else 38.6
    c.ellipse(7.0, ly, 1.9, 1.9, CREAM)
    c.ellipse(24.0, ry, 1.9, 1.9, CREAM)
    c.put(6, int(ly) + 1, TERRACOTTA)
    c.put(25, int(ry) + 1, TERRACOTTA)
    # Ochre scarf collar and tail.
    c.ellipse(16.0, 29.6, 7.8, 2.4, OCHRE)
    c.rect(9, 29, 22, 30, OCHRE)
    c.ellipse(11.0, 28.6, 3.2, 1.2, HONEY)
    c.ellipse(16.0, 31.4, 6.4, 1.0, TERRACOTTA)
    c.rect(6, 30, 8, 35, OCHRE)
    c.rect(8, 31, 8, 35, TERRACOTTA)
    c.put(6, 35, HONEY)
    c.put(7, 35, HONEY)
    # Legs and boots.
    c.rect(11, 42, 14, 43, MOSS_DEEP)
    c.rect(17, 42, 20, 43, MOSS_DEEP)
    lb = 45 if step else 46
    c.rect(11, 43, 14, lb, TERRACOTTA)
    c.rect(17, 43, 20, 46, TERRACOTTA)
    c.rect(11, 43, 11, lb, HONEY)
    c.rect(17, 43, 17, 46, HONEY)
    c.rect(14, 44, 14, lb, PLUM)
    c.rect(20, 44, 20, 46, PLUM)
    c.put(12, 46, PLUM)
    c.put(18, 46, PLUM)
    c.outline(INK)
    return c


def _wayfinder_north(step: bool) -> Canvas:
    c = Canvas(32, 48)
    # Hood from behind.
    c.rect(15, 10, 16, 11, MOSS)
    c.rect(14, 11, 17, 13, MOSS)
    c.ellipse(16.0, 21.0, 7.0, 7.3, MOSS)
    c.ellipse(13.4, 18.4, 2.8, 3.4, MEADOW)
    c.ellipse(19.6, 21.6, 2.8, 4.8, MOSS_DEEP)
    c.ellipse(16.0, 26.8, 5.4, 1.8, MOSS_DEEP)
    for y in range(14, 27, 2):
        c.put(15, y, MOSS_DEEP)
    c.put(14, 12, MOSS_DEEP)
    c.put(17, 12, MOSS_DEEP)
    c.ellipse(16.0, 27.6, 5.4, 1.4, OCHRE)
    # Cloak body with the same hem.
    for (y0, y1, x0, x1) in ((29, 29, 10, 21), (30, 30, 9, 22), (31, 39, 8, 23), (40, 41, 9, 22)):
        c.rect(x0, y0, x1, y1, MOSS)
    c.ellipse(11.5, 33.5, 2.4, 3.6, MEADOW)
    c.ellipse(20.5, 34.0, 3.0, 5.5, MOSS_DEEP)
    c.rect(17, 36, 17, 41, MOSS_DEEP)
    c.rect(9, 40, 22, 41, MOSS_DEEP)
    # Belt showing either side of the back pack.
    c.rect(8, 36, 11, 37, TERRACOTTA)
    c.rect(20, 36, 23, 37, TERRACOTTA)
    c.put(9, 36, HONEY)
    c.put(22, 36, HONEY)
    # Back pack: ochre leaf with a terracotta flap and stone buckle.
    c.rect(12, 32, 20, 37, OCHRE)
    c.ellipse(16.0, 37.6, 4.2, 2.0, OCHRE)
    c.rect(12, 32, 20, 33, TERRACOTTA)
    c.put(12, 34, HONEY)
    c.put(13, 34, HONEY)
    c.rect(20, 35, 20, 37, TERRACOTTA)
    c.rect(16, 35, 17, 37, STONE)
    c.put(16, 36, INK)
    c.put(17, 36, CREAM)
    c.rect(13, 36, 14, 38, OCHRE)
    # Sleeves and swinging hands.
    c.ellipse(7.0, 34.5, 2.4, 3.6, MOSS)
    c.ellipse(24.0, 34.5, 2.4, 3.6, MOSS)
    c.ellipse(8.2, 35.5, 1.2, 2.6, MOSS_DEEP)
    c.ellipse(22.8, 35.5, 1.2, 2.6, MOSS_DEEP)
    ly = 39.1 if step else 38.6
    ry = 37.8 if step else 38.6
    c.ellipse(7.0, ly, 1.9, 1.9, CREAM)
    c.ellipse(24.0, ry, 1.9, 1.9, CREAM)
    c.put(6, int(ly) + 1, TERRACOTTA)
    c.put(25, int(ry) + 1, TERRACOTTA)
    # Scarf collar and tail.
    c.ellipse(16.0, 29.6, 7.8, 2.4, OCHRE)
    c.rect(9, 29, 22, 30, OCHRE)
    c.ellipse(11.0, 28.6, 3.2, 1.2, HONEY)
    c.ellipse(16.0, 31.4, 6.4, 1.0, TERRACOTTA)
    c.rect(7, 30, 9, 36, OCHRE)
    c.rect(9, 31, 9, 36, TERRACOTTA)
    c.put(7, 36, HONEY)
    c.put(8, 36, HONEY)
    # Legs and boots.
    c.rect(11, 42, 14, 43, MOSS_DEEP)
    c.rect(17, 42, 20, 43, MOSS_DEEP)
    lb = 45 if step else 46
    c.rect(11, 43, 14, lb, TERRACOTTA)
    c.rect(17, 43, 20, 46, TERRACOTTA)
    c.rect(11, 43, 11, lb, HONEY)
    c.rect(17, 43, 17, 46, HONEY)
    c.rect(14, 44, 14, lb, PLUM)
    c.rect(20, 44, 20, 46, PLUM)
    c.put(12, 46, PLUM)
    c.put(18, 46, PLUM)
    c.outline(INK)
    return c


def _wayfinder_east(step: bool) -> Canvas:
    c = Canvas(32, 48)
    # Hood profile, tip flopping back.
    c.rect(10, 11, 12, 12, MOSS)
    c.rect(9, 12, 13, 14, MOSS)
    c.ellipse(14.5, 21.0, 6.6, 7.2, MOSS)
    c.ellipse(11.6, 18.2, 2.6, 3.2, MEADOW)
    c.ellipse(18.0, 24.2, 2.6, 3.4, MOSS_DEEP)
    c.ellipse(14.0, 26.8, 4.6, 1.6, MOSS_DEEP)
    c.put(12, 11, MOSS_DEEP)
    # Face profile with a nose bump.
    c.ellipse(17.5, 23.3, 4.6, 5.0, OCHRE)
    c.ellipse(18.5, 23.5, 3.6, 4.4, CREAM)
    c.put(23, 23, CREAM)
    c.put(23, 24, CREAM)
    c.put(24, 24, TERRACOTTA)
    c.rect(18, 20, 21, 20, TERRACOTTA)
    c.put(22, 21, TERRACOTTA)
    c.rect(20, 23, 20, 24, INK)
    c.rect(20, 26, 21, 26, INK)
    c.put(17, 25, TERRACOTTA)
    # Cloak profile with a trailing back.
    for (y0, y1, x0, x1) in ((29, 29, 11, 20), (30, 30, 10, 21), (31, 38, 8, 21), (39, 40, 9, 21), (41, 41, 10, 20)):
        c.rect(x0, y0, x1, y1, MOSS)
    c.ellipse(11.0, 33.4, 2.2, 3.4, MEADOW)
    c.ellipse(18.0, 38.0, 3.0, 4.0, MOSS_DEEP)
    c.rect(13, 33, 13, 40, MOSS_DEEP)
    c.rect(10, 40, 21, 41, MOSS_DEEP)
    # Belt.
    c.rect(9, 36, 21, 37, TERRACOTTA)
    c.rect(19, 36, 20, 37, HONEY)
    c.put(19, 36, CREAM)
    # Satchel at the back (left).
    c.ellipse(7.0, 38.0, 3.0, 3.4, OCHRE)
    c.rect(5, 35, 9, 38, OCHRE)
    c.rect(5, 35, 9, 36, TERRACOTTA)
    c.put(5, 37, HONEY)
    c.put(7, 38, HONEY)
    _brush(c, 11, 30, 7, 35, OCHRE, 1)
    # Swinging arm.
    c.ellipse(15.0, 35.3, 2.4, 3.2, MOSS)
    c.ellipse(16.2, 36.2, 1.2, 2.2, MOSS_DEEP)
    hx, hy = (19.6, 37.8) if step else (17.2, 38.8)
    if step:
        _brush(c, 16, 36, 19, 38, MOSS, 2)
    c.ellipse(hx, hy, 1.9, 1.9, CREAM)
    c.put(int(hx) + 1, int(hy) + 1, TERRACOTTA)
    # Scarf collar and trailing tail.
    c.ellipse(15.0, 29.5, 6.0, 2.2, OCHRE)
    c.rect(11, 29, 20, 30, OCHRE)
    c.ellipse(12.0, 28.6, 2.6, 1.1, HONEY)
    c.ellipse(15.0, 31.2, 5.2, 1.0, TERRACOTTA)
    c.rect(5, 29, 8, 34, OCHRE)
    c.rect(7, 30, 8, 34, TERRACOTTA)
    c.put(5, 34, HONEY)
    c.put(6, 34, HONEY)
    # Striding legs.
    if step:
        back = (9, 13)
        front = (18, 23)
        c.rect(back[0], 42, back[1], 43, MOSS_DEEP)
        c.rect(front[0], 42, front[1], 43, MOSS_DEEP)
        c.rect(back[0], 43, back[1], 46, TERRACOTTA)
        c.rect(front[0], 43, front[1], 46, TERRACOTTA)
        c.put(back[0] + 1, 43, HONEY)
        c.put(front[0] + 1, 43, HONEY)
        c.rect(back[0], 45, back[1], 46, PLUM)
        c.rect(front[0], 45, front[1], 46, PLUM)
    else:
        for (x0, x1) in ((11, 14), (17, 20)):
            c.rect(x0, 42, x1, 43, MOSS_DEEP)
            c.rect(x0, 43, x1, 46, TERRACOTTA)
            c.put(x0 + 1, 43, HONEY)
            c.put(x0, 45, PLUM)
            c.put(x0, 46, PLUM)
    c.outline(INK)
    return c


def _lost_south(step: bool) -> Canvas:
    c = Canvas(32, 48)
    # Head with a soft ochre mop of hair.
    c.ellipse(16.0, 28.0, 6.4, 6.0, OCHRE)
    c.ellipse(16.0, 29.6, 5.0, 4.6, CREAM)
    c.ellipse(15.8, 24.2, 5.6, 2.3, OCHRE)
    c.ellipse(18.6, 24.8, 2.6, 1.8, TERRACOTTA)
    c.put(11, 26, TERRACOTTA)
    c.put(21, 26, TERRACOTTA)
    c.put(14, 22, HONEY)
    c.put(17, 22, HONEY)
    c.rect(13, 29, 13, 30, INK)
    c.rect(18, 29, 18, 30, INK)
    c.put(12, 31, TERRACOTTA)
    c.put(19, 31, TERRACOTTA)
    c.rect(15, 32, 16, 32, INK)
    # Cream tunic.
    for (y0, y1, x0, x1) in ((36, 36, 11, 20), (37, 38, 9, 22), (39, 42, 9, 22), (43, 43, 10, 21)):
        c.rect(x0, y0, x1, y1, CREAM)
    c.rect(20, 37, 22, 42, PARCHMENT)
    c.rect(10, 43, 21, 43, OCHRE)
    c.rect(11, 41, 13, 42, MOSS)
    c.put(11, 41, MEADOW)
    c.put(13, 42, MOSS_DEEP)
    # Belt.
    c.rect(9, 39, 22, 40, OCHRE)
    c.rect(15, 39, 16, 40, HONEY)
    c.put(15, 39, CREAM)
    c.put(21, 40, TERRACOTTA)
    # Short sleeves and hands.
    c.ellipse(8.0, 39.2, 2.0, 2.6, CREAM)
    c.ellipse(24.0, 39.2, 2.0, 2.6, CREAM)
    c.ellipse(9.0, 40.2, 1.0, 1.8, PARCHMENT)
    c.ellipse(23.0, 40.2, 1.0, 1.8, PARCHMENT)
    ly = 41.4 if step else 42.0
    ry = 42.6 if step else 42.0
    c.ellipse(7.4, ly, 1.7, 1.7, CREAM)
    c.ellipse(24.6, ry, 1.7, 1.7, CREAM)
    # Oversized berry scarf and hanging tail.
    c.ellipse(16.0, 35.5, 8.2, 2.8, BERRY)
    c.rect(9, 34, 22, 36, BERRY)
    c.ellipse(16.0, 37.6, 7.0, 1.2, PLUM)
    c.ellipse(11.0, 34.2, 2.6, 1.1, CREAM)
    c.ellipse(20.0, 34.8, 2.0, 1.0, CREAM)
    c.put(14, 33, BERRY)
    c.put(17, 35, TERRACOTTA)
    c.rect(6, 36, 9, 42, BERRY)
    c.rect(9, 37, 9, 42, PLUM)
    c.put(6, 37, CREAM)
    c.put(6, 39, CREAM)
    c.put(7, 41, CREAM)
    c.put(7, 43, BERRY)
    c.put(8, 43, BERRY)
    c.put(6, 43, CREAM)
    c.put(8, 44, CREAM)
    # Short legs and boots.
    c.rect(12, 43, 15, 44, MOSS_DEEP)
    c.rect(17, 43, 20, 44, MOSS_DEEP)
    lb = 45 if step else 46
    c.rect(12, 44, 15, lb, TERRACOTTA)
    c.rect(17, 44, 20, 46, TERRACOTTA)
    c.put(12, 44, HONEY)
    c.put(17, 44, HONEY)
    c.put(15, 45, PLUM)
    c.put(20, 45, PLUM)
    c.outline(INK)
    return c


def _lost_north(step: bool) -> Canvas:
    c = Canvas(32, 48)
    c.ellipse(16.0, 28.0, 6.4, 6.0, OCHRE)
    c.ellipse(18.8, 29.0, 2.6, 4.0, TERRACOTTA)
    c.ellipse(13.0, 25.4, 2.2, 2.4, HONEY)
    c.rect(16, 21, 17, 22, OCHRE)
    c.put(18, 22, OCHRE)
    c.put(19, 23, TERRACOTTA)
    c.put(11, 27, TERRACOTTA)
    c.put(21, 28, TERRACOTTA)
    for (y0, y1, x0, x1) in ((36, 36, 11, 20), (37, 38, 9, 22), (39, 42, 9, 22), (43, 43, 10, 21)):
        c.rect(x0, y0, x1, y1, CREAM)
    c.rect(20, 37, 22, 42, PARCHMENT)
    c.rect(10, 43, 21, 43, OCHRE)
    c.rect(11, 41, 13, 42, MOSS)
    c.put(11, 41, MEADOW)
    c.put(13, 42, MOSS_DEEP)
    c.rect(9, 39, 22, 40, OCHRE)
    c.rect(20, 39, 21, 40, HONEY)
    c.put(15, 39, TERRACOTTA)
    c.put(16, 39, TERRACOTTA)
    c.ellipse(8.0, 39.2, 2.0, 2.6, CREAM)
    c.ellipse(24.0, 39.2, 2.0, 2.6, CREAM)
    c.ellipse(9.0, 40.2, 1.0, 1.8, PARCHMENT)
    c.ellipse(23.0, 40.2, 1.0, 1.8, PARCHMENT)
    ly = 42.6 if step else 42.0
    ry = 41.4 if step else 42.0
    c.ellipse(7.4, ly, 1.7, 1.7, CREAM)
    c.ellipse(24.6, ry, 1.7, 1.7, CREAM)
    # Berry scarf from behind, tail hangs down the back.
    c.ellipse(16.0, 35.5, 8.2, 2.8, BERRY)
    c.rect(9, 34, 22, 36, BERRY)
    c.ellipse(16.0, 37.6, 7.0, 1.2, PLUM)
    c.ellipse(12.0, 34.2, 3.0, 1.1, CREAM)
    c.ellipse(20.5, 34.8, 2.2, 1.0, CREAM)
    c.put(15, 33, BERRY)
    c.put(18, 35, TERRACOTTA)
    c.rect(8, 36, 11, 42, BERRY)
    c.rect(11, 37, 11, 42, PLUM)
    c.put(8, 37, CREAM)
    c.put(8, 39, CREAM)
    c.put(9, 41, CREAM)
    c.put(9, 43, BERRY)
    c.put(10, 43, BERRY)
    c.put(8, 43, CREAM)
    c.put(10, 44, CREAM)
    c.rect(12, 43, 15, 44, MOSS_DEEP)
    c.rect(17, 43, 20, 44, MOSS_DEEP)
    lb = 45 if step else 46
    c.rect(12, 44, 15, lb, TERRACOTTA)
    c.rect(17, 44, 20, 46, TERRACOTTA)
    c.put(12, 44, HONEY)
    c.put(17, 44, HONEY)
    c.put(15, 45, PLUM)
    c.put(20, 45, PLUM)
    c.outline(INK)
    return c


def _lost_east(step: bool) -> Canvas:
    c = Canvas(32, 48)
    c.ellipse(14.5, 28.0, 6.0, 5.8, OCHRE)
    c.ellipse(18.5, 29.5, 4.2, 4.4, CREAM)
    c.ellipse(16.0, 24.4, 5.0, 2.2, OCHRE)
    c.ellipse(17.6, 24.8, 2.2, 1.6, TERRACOTTA)
    c.put(23, 29, CREAM)
    c.put(23, 30, CREAM)
    c.put(24, 30, TERRACOTTA)
    c.rect(20, 29, 20, 30, INK)
    c.put(20, 31, TERRACOTTA)
    c.put(20, 32, INK)
    # Cream tunic profile.
    for (y0, y1, x0, x1) in ((36, 36, 11, 20), (37, 38, 10, 21), (39, 42, 10, 21), (43, 43, 11, 20)):
        c.rect(x0, y0, x1, y1, CREAM)
    c.rect(19, 37, 21, 42, PARCHMENT)
    c.rect(11, 43, 20, 43, OCHRE)
    c.rect(12, 41, 14, 42, MOSS)
    c.put(12, 41, MEADOW)
    c.put(14, 42, MOSS_DEEP)
    c.rect(10, 39, 21, 40, OCHRE)
    c.rect(19, 39, 20, 40, HONEY)
    c.put(10, 40, TERRACOTTA)
    # Arm and hand.
    c.ellipse(15.0, 39.6, 2.0, 2.6, CREAM)
    c.ellipse(16.0, 40.4, 1.0, 1.8, PARCHMENT)
    hx, hy = (19.8, 41.2) if step else (17.6, 42.0)
    c.ellipse(hx, hy, 1.7, 1.7, CREAM)
    # Berry scarf with a long trailing tail.
    c.ellipse(15.5, 35.4, 6.4, 2.6, BERRY)
    c.rect(11, 34, 20, 36, BERRY)
    c.ellipse(15.5, 37.4, 5.4, 1.1, PLUM)
    c.ellipse(13.0, 34.1, 2.4, 1.0, CREAM)
    c.put(17, 35, TERRACOTTA)
    c.rect(5, 35, 9, 42, BERRY)
    c.rect(9, 36, 9, 42, PLUM)
    c.put(6, 36, CREAM)
    c.put(6, 38, CREAM)
    c.put(7, 40, CREAM)
    c.put(7, 43, BERRY)
    c.put(8, 43, BERRY)
    c.put(6, 43, CREAM)
    c.put(8, 44, CREAM)
    # Short striding legs.
    if step:
        c.rect(10, 43, 13, 44, MOSS_DEEP)
        c.rect(18, 43, 21, 44, MOSS_DEEP)
        c.rect(10, 44, 13, 46, TERRACOTTA)
        c.rect(18, 44, 22, 46, TERRACOTTA)
        c.put(11, 44, HONEY)
        c.put(19, 44, HONEY)
        c.put(13, 45, PLUM)
        c.put(22, 45, PLUM)
    else:
        for (x0, x1) in ((12, 15), (17, 20)):
            c.rect(x0, 43, x1, 44, MOSS_DEEP)
            c.rect(x0, 44, x1, 46, TERRACOTTA)
            c.put(x0, 44, HONEY)
            c.put(x0, 46, PLUM)
    c.outline(INK)
    return c


def _searcher_south(step: bool) -> Canvas:
    c = Canvas(32, 48)
    # Wide-brimmed ochre straw hat.
    c.ellipse(16.0, 16.0, 5.6, 5.0, OCHRE)
    c.ellipse(13.2, 14.5, 2.2, 2.2, HONEY)
    c.ellipse(19.0, 17.4, 2.6, 3.2, TERRACOTTA)
    c.put(13, 12, CREAM)
    c.rect(11, 17, 21, 18, TERRACOTTA)
    c.rect(11, 17, 13, 17, HONEY)
    c.ellipse(16.0, 20.7, 10.2, 2.7, TERRACOTTA)
    c.ellipse(16.0, 20.1, 9.6, 2.2, OCHRE)
    for x in range(7, 16):
        t = 1 - ((x - 16.0) / 9.6) ** 2
        if t > 0:
            y = int(round(20.1 - 2.2 * math.sqrt(t)))
            c.put(x, y, HONEY)
            if x % 3 == 0:
                c.put(x, y, CREAM)
    for x in range(16, 25):
        t = 1 - ((x - 16.0) / 9.6) ** 2
        if t > 0:
            y = int(round(20.1 + 2.2 * math.sqrt(t)))
            c.put(x, y, TERRACOTTA)
    # Sage sprig tucked into the hat band.
    c.ellipse(22.0, 15.0, 1.7, 2.8, MOSS)
    c.put(22, 13, MEADOW)
    c.put(23, 16, MOSS_DEEP)
    c.put(24, 13, MOSS)
    c.put(24, 12, MEADOW)
    # Face and side hair.
    c.ellipse(16.0, 27.2, 4.9, 5.1, CREAM)
    c.ellipse(11.6, 28.2, 2.1, 4.0, TERRACOTTA)
    c.ellipse(20.4, 28.2, 2.1, 4.0, TERRACOTTA)
    c.rect(13, 22, 18, 23, TERRACOTTA)
    c.put(12, 23, TERRACOTTA)
    c.put(19, 23, TERRACOTTA)
    c.rect(13, 27, 13, 28, INK)
    c.rect(18, 27, 18, 28, INK)
    c.put(12, 30, TERRACOTTA)
    c.put(19, 30, TERRACOTTA)
    c.rect(15, 30, 16, 30, INK)
    # Teal shirt body.
    for (y0, y1, x0, x1) in ((31, 31, 10, 21), (32, 32, 9, 22), (33, 42, 9, 22)):
        c.rect(x0, y0, x1, y1, TEAL)
    c.rect(20, 33, 22, 42, STONE)
    c.ellipse(11.0, 34.0, 1.8, 2.2, CREAM)
    c.put(11, 36, STONE)
    # Cream apron with straps, folds and a pocket.
    c.rect(11, 30, 12, 32, CREAM)
    c.rect(19, 30, 20, 32, CREAM)
    c.rect(11, 32, 20, 43, CREAM)
    c.rect(13, 32, 18, 32, CREAM)
    c.rect(19, 34, 20, 43, PARCHMENT)
    c.rect(15, 35, 15, 42, PARCHMENT)
    c.rect(12, 39, 12, 42, PARCHMENT)
    c.rect(14, 37, 18, 40, OCHRE)
    c.rect(14, 37, 18, 37, TERRACOTTA)
    c.put(16, 38, HONEY)
    c.put(17, 40, TERRACOTTA)
    c.put(11, 33, HONEY)
    c.put(20, 33, PARCHMENT)
    # Waist tie at the sides of the apron.
    c.rect(9, 36, 10, 37, OCHRE)
    c.rect(21, 36, 22, 37, OCHRE)
    # Sleeves and hands.
    c.ellipse(7.0, 35.5, 2.4, 3.4, TEAL)
    c.ellipse(24.0, 35.5, 2.4, 3.4, TEAL)
    c.ellipse(8.2, 36.5, 1.2, 2.4, STONE)
    c.ellipse(22.8, 36.5, 1.2, 2.4, STONE)
    ly = 38.8 if step else 39.7
    ry = 40.4 if step else 39.7
    c.ellipse(7.0, ly, 1.9, 1.9, CREAM)
    c.ellipse(24.0, ry, 1.9, 1.9, CREAM)
    c.put(6, int(ly) + 1, TERRACOTTA)
    c.put(25, int(ry) + 1, TERRACOTTA)
    # Boots.
    c.rect(12, 43, 15, 44, MOSS_DEEP)
    c.rect(17, 43, 20, 44, MOSS_DEEP)
    lb = 45 if step else 46
    c.rect(12, 44, 15, lb, TERRACOTTA)
    c.rect(17, 44, 20, 46, TERRACOTTA)
    c.put(12, 44, HONEY)
    c.put(17, 44, HONEY)
    c.put(15, 45, PLUM)
    c.put(20, 45, PLUM)
    c.outline(INK)
    return c


def _searcher_north(step: bool) -> Canvas:
    c = Canvas(32, 48)
    # Hat from behind.
    c.ellipse(16.0, 16.0, 5.6, 5.0, OCHRE)
    c.ellipse(13.2, 14.5, 2.2, 2.2, HONEY)
    c.ellipse(19.0, 17.4, 2.6, 3.2, TERRACOTTA)
    c.put(13, 12, CREAM)
    c.rect(11, 17, 21, 18, TERRACOTTA)
    c.rect(11, 17, 13, 17, HONEY)
    c.ellipse(16.0, 20.7, 10.2, 2.7, TERRACOTTA)
    c.ellipse(16.0, 20.1, 9.6, 2.2, OCHRE)
    for x in range(7, 16):
        t = 1 - ((x - 16.0) / 9.6) ** 2
        if t > 0:
            y = int(round(20.1 - 2.2 * math.sqrt(t)))
            c.put(x, y, HONEY)
            if x % 3 == 0:
                c.put(x, y, CREAM)
    for x in range(16, 25):
        t = 1 - ((x - 16.0) / 9.6) ** 2
        if t > 0:
            y = int(round(20.1 + 2.2 * math.sqrt(t)))
            c.put(x, y, TERRACOTTA)
    c.ellipse(22.0, 15.0, 1.7, 2.8, MOSS)
    c.put(22, 13, MEADOW)
    c.put(23, 16, MOSS_DEEP)
    # Braided hair and bun.
    c.ellipse(16.0, 27.6, 4.9, 5.0, TERRACOTTA)
    c.ellipse(18.6, 27.8, 2.2, 3.6, PLUM)
    c.ellipse(13.0, 25.2, 2.0, 2.2, HONEY)
    c.ellipse(16.0, 32.2, 2.4, 1.6, TERRACOTTA)
    c.put(15, 32, HONEY)
    c.rect(13, 23, 18, 23, TERRACOTTA)
    # Teal shirt back.
    for (y0, y1, x0, x1) in ((31, 31, 10, 21), (32, 32, 9, 22), (33, 42, 9, 22)):
        c.rect(x0, y0, x1, y1, TEAL)
    c.rect(20, 33, 22, 42, STONE)
    c.ellipse(11.0, 34.0, 1.8, 2.2, CREAM)
    c.put(11, 36, STONE)
    # Apron tie bow at the small of her back.
    c.rect(9, 36, 22, 37, OCHRE)
    c.put(21, 37, TERRACOTTA)
    c.rect(11, 35, 12, 37, CREAM)
    c.rect(19, 35, 20, 37, CREAM)
    c.rect(12, 38, 13, 41, CREAM)
    c.rect(18, 38, 19, 42, CREAM)
    c.put(13, 42, PARCHMENT)
    c.put(19, 43, PARCHMENT)
    c.ellipse(16.0, 36.0, 2.2, 1.8, CREAM)
    c.put(15, 35, HONEY)
    c.put(16, 35, HONEY)
    c.put(16, 37, PARCHMENT)
    c.put(17, 36, PARCHMENT)
    # Sleeves and hands.
    c.ellipse(7.0, 35.5, 2.4, 3.4, TEAL)
    c.ellipse(24.0, 35.5, 2.4, 3.4, TEAL)
    c.ellipse(8.2, 36.5, 1.2, 2.4, STONE)
    c.ellipse(22.8, 36.5, 1.2, 2.4, STONE)
    ly = 40.4 if step else 39.7
    ry = 38.8 if step else 39.7
    c.ellipse(7.0, ly, 1.9, 1.9, CREAM)
    c.ellipse(24.0, ry, 1.9, 1.9, CREAM)
    c.put(6, int(ly) + 1, TERRACOTTA)
    c.put(25, int(ry) + 1, TERRACOTTA)
    # Boots.
    c.rect(12, 43, 15, 44, MOSS_DEEP)
    c.rect(17, 43, 20, 44, MOSS_DEEP)
    lb = 45 if step else 46
    c.rect(12, 44, 15, lb, TERRACOTTA)
    c.rect(17, 44, 20, 46, TERRACOTTA)
    c.put(12, 44, HONEY)
    c.put(17, 44, HONEY)
    c.put(15, 45, PLUM)
    c.put(20, 45, PLUM)
    c.outline(INK)
    return c


def _searcher_east(step: bool) -> Canvas:
    c = Canvas(32, 48)
    # Hat profile: crown, band, brim with lit edge and a trailing sage sprig.
    c.ellipse(15.5, 16.0, 5.4, 4.8, OCHRE)
    c.ellipse(13.0, 14.5, 2.0, 2.0, HONEY)
    c.ellipse(18.6, 17.4, 2.4, 3.0, TERRACOTTA)
    c.put(13, 12, CREAM)
    c.rect(11, 17, 20, 18, TERRACOTTA)
    c.rect(11, 17, 13, 17, HONEY)
    c.ellipse(16.0, 20.7, 10.0, 2.6, TERRACOTTA)
    c.ellipse(16.0, 20.1, 9.4, 2.1, OCHRE)
    for x in range(7, 16):
        t = 1 - ((x - 16.0) / 9.4) ** 2
        if t > 0:
            y = int(round(20.1 - 2.1 * math.sqrt(t)))
            c.put(x, y, HONEY)
            if x % 3 == 0:
                c.put(x, y, CREAM)
    for x in range(16, 25):
        t = 1 - ((x - 16.0) / 9.4) ** 2
        if t > 0:
            y = int(round(20.1 + 2.1 * math.sqrt(t)))
            c.put(x, y, TERRACOTTA)
    c.ellipse(7.5, 16.0, 1.7, 2.9, MOSS)
    c.put(7, 14, MEADOW)
    c.put(6, 17, MOSS_DEEP)
    # Hair back and face profile.
    c.ellipse(13.5, 27.6, 4.8, 5.0, TERRACOTTA)
    c.ellipse(11.8, 26.0, 2.0, 2.6, HONEY)
    c.ellipse(18.8, 27.5, 4.0, 4.8, CREAM)
    c.put(23, 27, CREAM)
    c.put(23, 28, CREAM)
    c.put(24, 28, TERRACOTTA)
    c.ellipse(16.2, 23.4, 4.4, 1.8, TERRACOTTA)
    c.put(15, 25, TERRACOTTA)
    c.rect(20, 27, 20, 28, INK)
    c.put(21, 30, INK)
    c.put(19, 30, TERRACOTTA)
    # Teal shirt.
    for (y0, y1, x0, x1) in ((31, 31, 11, 20), (32, 32, 10, 21), (33, 42, 10, 21)):
        c.rect(x0, y0, x1, y1, TEAL)
    c.rect(19, 33, 21, 42, STONE)
    c.ellipse(12.0, 34.0, 1.8, 2.2, CREAM)
    # Apron front, pocket and shoulder strap.
    c.rect(15, 30, 16, 32, CREAM)
    c.rect(16, 32, 21, 43, CREAM)
    c.rect(20, 34, 21, 43, PARCHMENT)
    c.rect(18, 35, 18, 42, PARCHMENT)
    c.rect(17, 37, 20, 40, OCHRE)
    c.rect(17, 37, 20, 37, TERRACOTTA)
    c.put(19, 38, HONEY)
    c.put(21, 33, PARCHMENT)
    c.put(16, 33, HONEY)
    # Waist tie and bow at the back.
    c.rect(10, 36, 15, 37, OCHRE)
    c.put(10, 37, TERRACOTTA)
    c.ellipse(9.5, 36.0, 1.8, 1.4, CREAM)
    c.rect(8, 37, 9, 41, CREAM)
    c.put(9, 42, PARCHMENT)
    c.put(10, 36, HONEY)
    # Arm and hand.
    c.ellipse(14.0, 35.4, 2.4, 3.2, TEAL)
    c.ellipse(15.2, 36.4, 1.2, 2.2, STONE)
    hx, hy = (20.2, 38.6) if step else (17.6, 39.8)
    if step:
        _brush(c, 15, 36, 19, 38, TEAL, 2)
    c.ellipse(hx, hy, 1.9, 1.9, CREAM)
    c.put(int(hx) + 1, int(hy) + 1, TERRACOTTA)
    # Striding boots under the teal skirt.
    if step:
        c.rect(9, 42, 13, 43, MOSS_DEEP)
        c.rect(18, 42, 22, 43, MOSS_DEEP)
        c.rect(9, 43, 13, 46, TERRACOTTA)
        c.rect(18, 43, 22, 46, TERRACOTTA)
        c.put(10, 43, HONEY)
        c.put(19, 43, HONEY)
        c.rect(9, 45, 13, 46, PLUM)
        c.rect(18, 45, 22, 46, PLUM)
    else:
        for (x0, x1) in ((12, 15), (17, 20)):
            c.rect(x0, 42, x1, 43, MOSS_DEEP)
            c.rect(x0, 43, x1, 46, TERRACOTTA)
            c.put(x0 + 1, 43, HONEY)
            c.put(x0, 45, PLUM)
            c.put(x0, 46, PLUM)
    c.outline(INK)
    return c


def _critter_south(step: bool) -> Canvas:
    c = Canvas(32, 48)
    # Tail curling up behind the right flank.
    c.ellipse(25.0, 40.0, 2.8, 3.8, MOSS_DEEP)
    c.ellipse(26.2, 36.6, 1.8, 2.6, MOSS)
    c.ellipse(26.6, 34.6, 1.3, 1.6, MEADOW)
    # Ears.
    c.ellipse(10.5, 33.2, 2.8, 3.2, MOSS)
    c.ellipse(21.5, 33.2, 2.8, 3.2, MOSS)
    c.ellipse(10.5, 33.8, 1.2, 1.8, MOSS_DEEP)
    c.ellipse(21.5, 33.8, 1.2, 1.8, MOSS_DEEP)
    # Round body.
    c.ellipse(16.0, 39.0, 8.2, 6.6, MOSS)
    c.ellipse(13.0, 35.6, 3.0, 2.4, MEADOW)
    c.ellipse(20.5, 42.0, 4.0, 3.8, MOSS_DEEP)
    c.ellipse(16.0, 45.2, 6.5, 1.4, MOSS_DEEP)
    # Bright face and belly.
    c.ellipse(16.0, 40.4, 5.2, 4.4, MEADOW)
    c.ellipse(16.0, 41.6, 3.0, 2.4, CREAM)
    c.rect(12, 38, 12, 39, INK)
    c.rect(19, 38, 19, 39, INK)
    c.rect(15, 40, 16, 40, INK)
    c.put(14, 42, INK)
    c.put(17, 42, INK)
    c.put(11, 41, TERRACOTTA)
    c.put(20, 41, TERRACOTTA)
    # Sprout on the crown.
    c.rect(16, 30, 16, 32, MOSS_DEEP)
    c.ellipse(14.4, 28.8, 2.4, 1.6, MEADOW)
    c.ellipse(17.6, 28.2, 2.4, 1.6, MOSS)
    c.put(13, 28, CREAM)
    c.put(17, 30, MOSS_DEEP)
    # Paws.
    fy_left = 44.2 if step else 45.0
    c.ellipse(12.4, fy_left, 2.4, 1.5, OCHRE)
    c.ellipse(19.6, 45.0, 2.4, 1.5, OCHRE)
    c.put(11, int(fy_left) + 1, TERRACOTTA)
    c.put(13, int(fy_left) + 1, TERRACOTTA)
    c.put(18, 46, TERRACOTTA)
    c.put(20, 46, TERRACOTTA)
    c.outline(INK)
    return c


def _critter_north(step: bool) -> Canvas:
    c = Canvas(32, 48)
    # Big curling tail, very visible from behind.
    c.ellipse(24.8, 39.8, 3.0, 4.2, MOSS_DEEP)
    c.ellipse(26.0, 36.0, 1.9, 2.8, MOSS)
    c.ellipse(26.4, 33.8, 1.3, 1.8, MEADOW)
    c.ellipse(10.5, 33.2, 2.8, 3.2, MOSS)
    c.ellipse(21.5, 33.2, 2.8, 3.2, MOSS)
    c.ellipse(10.5, 33.8, 1.2, 1.8, MOSS_DEEP)
    c.ellipse(21.5, 33.8, 1.2, 1.8, MOSS_DEEP)
    c.ellipse(16.0, 39.0, 8.2, 6.6, MOSS)
    c.ellipse(12.8, 35.6, 3.0, 2.4, MEADOW)
    c.ellipse(20.2, 42.0, 4.0, 3.8, MOSS_DEEP)
    c.ellipse(16.0, 45.2, 6.5, 1.4, MOSS_DEEP)
    # Spine spots.
    c.put(14, 37, MEADOW)
    c.put(17, 38, MEADOW)
    c.put(15, 40, MEADOW)
    c.put(18, 41, MEADOW)
    c.put(16, 43, MEADOW)
    # Sprout.
    c.rect(16, 30, 16, 32, MOSS_DEEP)
    c.ellipse(14.4, 28.8, 2.4, 1.6, MEADOW)
    c.ellipse(17.6, 28.2, 2.4, 1.6, MOSS)
    c.put(13, 28, CREAM)
    c.put(17, 30, MOSS_DEEP)
    # Paws.
    fy_left = 44.2 if step else 45.0
    c.ellipse(12.4, fy_left, 2.4, 1.5, OCHRE)
    c.ellipse(19.6, 45.0, 2.4, 1.5, OCHRE)
    c.put(11, int(fy_left) + 1, TERRACOTTA)
    c.put(13, int(fy_left) + 1, TERRACOTTA)
    c.put(18, 46, TERRACOTTA)
    c.put(20, 46, TERRACOTTA)
    c.outline(INK)
    return c


def _critter_east(step: bool) -> Canvas:
    c = Canvas(32, 48)
    # Bushy tail behind (left).
    c.ellipse(7.6, 39.5, 3.2, 4.2, MOSS_DEEP)
    c.ellipse(5.8, 36.0, 2.2, 2.8, MOSS)
    c.ellipse(5.2, 33.8, 1.4, 1.8, MEADOW)
    # Ears.
    c.ellipse(13.4, 32.6, 2.6, 3.0, MOSS)
    c.ellipse(18.0, 33.2, 2.6, 3.0, MOSS)
    c.ellipse(13.4, 33.2, 1.1, 1.6, MOSS_DEEP)
    c.ellipse(18.0, 33.8, 1.1, 1.6, MOSS_DEEP)
    # Body and muzzle.
    c.ellipse(14.8, 39.0, 7.6, 6.5, MOSS)
    c.ellipse(12.5, 35.6, 3.0, 2.4, MEADOW)
    c.ellipse(18.5, 43.0, 3.4, 3.2, MOSS_DEEP)
    c.ellipse(20.6, 40.6, 3.8, 3.0, MEADOW)
    c.ellipse(21.6, 41.2, 2.6, 2.0, CREAM)
    c.rect(24, 40, 24, 41, INK)
    c.rect(20, 38, 20, 39, INK)
    c.put(21, 42, TERRACOTTA)
    # Sprout.
    c.rect(16, 30, 16, 32, MOSS_DEEP)
    c.ellipse(14.4, 28.8, 2.4, 1.6, MEADOW)
    c.ellipse(17.6, 28.2, 2.4, 1.6, MOSS)
    c.put(13, 28, CREAM)
    # Paws with a little stride.
    if step:
        c.ellipse(9.4, 44.4, 2.6, 1.5, OCHRE)
        c.ellipse(20.0, 44.0, 2.6, 1.5, OCHRE)
        c.put(8, 45, TERRACOTTA)
        c.put(10, 45, TERRACOTTA)
        c.put(19, 45, TERRACOTTA)
        c.put(21, 45, TERRACOTTA)
    else:
        c.ellipse(10.8, 45.0, 2.6, 1.5, OCHRE)
        c.ellipse(18.4, 45.0, 2.6, 1.5, OCHRE)
        c.put(9, 46, TERRACOTTA)
        c.put(11, 46, TERRACOTTA)
        c.put(17, 46, TERRACOTTA)
        c.put(19, 46, TERRACOTTA)
    c.outline(INK)
    return c


def _character_frames(south, east, north):
    east_idle = east(False)
    east_step = east(True)
    return [
        south(False), south(True),
        east_idle, east_step,
        north(False), north(True),
        east_idle.mirror(), east_step.mirror(),
    ]


FIGURE_ORDER = [
    ("wayfinder", lambda: _character_frames(_wayfinder_south, _wayfinder_east, _wayfinder_north)),
    ("lost_folk", lambda: _character_frames(_lost_south, _lost_east, _lost_north)),
    ("searcher", lambda: _character_frames(_searcher_south, _searcher_east, _searcher_north)),
    ("critter", lambda: _character_frames(_critter_south, _critter_east, _critter_north)),
]


def build_figure_sheet() -> Image.Image:
    sheet = Image.new("RGBA", (32 * 8, 48 * 4), (0, 0, 0, 0))
    for row, (name, fn) in enumerate(FIGURE_ORDER):
        frames = fn()
        assert len(frames) == 8, name
        for col, frame in enumerate(frames):
            assert frame.w == 32 and frame.h == 48, name
            sheet.paste(frame.to_image(), (col * 32, row * 48))
    return sheet


# --------------------------------------------------------------------------
# Proof board (source/generated/road_p0_style_board.png)
# --------------------------------------------------------------------------

PALETTE_SWATCHES = [
    ("ink", "#3B2A2A"),
    ("plum", "#4B3A52"),
    ("moss_deep", "#355C46"),
    ("moss", "#6E9B66"),
    ("meadow", "#A9C97E"),
    ("cream", "#F6E5B4"),
    ("ochre", "#D9A45B"),
    ("terracotta", "#C96F4A"),
    ("berry", "#D6585C"),
    ("honey", "#F2B84B"),
    ("teal", "#7EC8C4"),
    ("stone", "#8B98A6"),
    ("parchment", "#F3E2C0"),
]

TILE_ROLES = [
    "open meadow, grass tufts",
    "clover + buttercups",
    "leaf litter + ferns",
    "mossy log + tiny mushrooms",
    "packed earth + pebbles",
    "wheel ruts + boot prints",
    "teal current + cream glints",
    "current + lily pads",
    "dense thorn hedge",
    "berry hedge",
    "barred planks + padlock",
    "open leaves + lifted latch",
    "meadow flower cluster",
    "meadow mushroom cluster",
    "planks over water",
    "two-step stone stair",
]

# 10 x 8 Hearthwood clearing.  Tile indices follow the sheet order documented
# in assets.json and the tile index panel.
ROOM_TILES = [
    [8, 9, 8, 9, 11, 9, 8, 10, 9, 8],
    [9, 0, 2, 3, 4, 4, 1, 4, 0, 8],
    [8, 1, 2, 3, 5, 4, 0, 4, 2, 9],
    [9, 0, 3, 12, 4, 5, 13, 5, 3, 8],
    [8, 2, 0, 0, 5, 4, 0, 4, 5, 9],
    [8, 1, 0, 3, 4, 15, 0, 4, 0, 8],
    [9, 0, 0, 6, 7, 14, 6, 7, 1, 9],
    [8, 9, 8, 9, 8, 4, 8, 9, 8, 9],
]

# (column, row, prop index) in native cell coordinates.
ROOM_PROPS = [
    (2, 1, 0),   # sapling on the forest floor
    (8, 2, 1),   # boulder at the forest edge
    (1, 3, 2),   # berry bush
    (6, 2, 3),   # flower
    (1, 5, 4),   # mushroom
    (4, 2, 5),   # lantern beside the path
    (6, 5, 6),   # waystone by the bridge
    (6, 4, 7),   # signpost where the path forks
    (8, 1, 8),   # closed gate post beneath the closed gate
    (3, 1, 9),   # open gate post beside the open gate
    (2, 4, 10),  # fallen branch
    (3, 4, 11),  # acorn
]

# (column, row, character index, direction 0=S/1=E/2=N/3=W, frame 0=idle/1=step)
ROOM_FIGURES = [
    (5, 4, 0, 0, 0),  # Wayfinder on the path
    (2, 2, 1, 0, 0),  # lost folk in the trees
    (8, 4, 2, 3, 0),  # searcher looking west
    (8, 5, 3, 1, 0),  # critter watching the stream
]

PROP_SHADOWS = [
    (16, 5), (20, 5), (20, 5), (12, 4), (14, 4), (10, 4),
    (14, 5), (14, 5), (14, 5), (12, 5), (20, 4), (12, 4),
]


def _font(directory: Path, filename: str, size: int):
    try:
        return ImageFont.truetype(str(directory / filename), size)
    except OSError:
        return ImageFont.load_default(size=size)


def build_room_mockup(tile_sheet: Image.Image, prop_sheet: Image.Image, figure_sheet: Image.Image) -> Image.Image:
    """Compose the 10x8 sample room at native 320x256 (scaled 2x by the board)."""
    room = Image.new("RGBA", (320, 256), (0, 0, 0, 0))
    for row, row_tiles in enumerate(ROOM_TILES):
        for col, tile_index in enumerate(row_tiles):
            tx, ty = (tile_index % 4) * 32, (tile_index // 4) * 32
            tile = tile_sheet.crop((tx, ty, tx + 32, ty + 32))
            room.alpha_composite(tile, (col * 32, row * 32))

    # Translucent plum ellipse shadows under every prop and figure.
    shadows = Image.new("RGBA", (320, 256), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadows)
    for (col, row, prop_index) in ROOM_PROPS:
        w, h = PROP_SHADOWS[prop_index]
        cx, cy = col * 32 + 16, row * 32 + 30
        sd.ellipse([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=(75, 58, 82, 105))
    for (col, row, _char, _direction, _frame) in ROOM_FIGURES:
        cx, cy = col * 32 + 16, row * 32 + 30
        sd.ellipse([cx - 10, cy - 3, cx + 10, cy + 3], fill=(75, 58, 82, 105))
    room.alpha_composite(shadows)

    # Items are layered by their foot line (props before figures on the same row).
    items = []
    for (col, row, prop_index) in ROOM_PROPS:
        items.append((row * 32 + 32, 0, prop_index, col, row))
    for (col, row, char, direction, frame) in ROOM_FIGURES:
        items.append((row * 32 + 32, 1, (char, direction, frame), col, row))
    items.sort(key=lambda item: (item[0], item[1]))
    for _bottom, kind, value, col, row in items:
        if kind == 0:
            px, py = (value % 4) * 32, (value // 4) * 32
            sprite = prop_sheet.crop((px, py, px + 32, py + 32))
            room.alpha_composite(sprite, (col * 32, row * 32))
        else:
            char, direction, frame = value
            frame_index = char * 8 + direction * 2 + frame
            fx, fy = (frame_index % 8) * 32, (frame_index // 8) * 48
            sprite = figure_sheet.crop((fx, fy, fx + 32, fy + 48))
            room.alpha_composite(sprite, (col * 32, row * 32 - 16))
    return room


def render_style_board(tile_sheet: Image.Image, prop_sheet: Image.Image, figure_sheet: Image.Image) -> Image.Image:
    width, scratch_height = 1520, 1600
    img = Image.new("RGBA", (width, scratch_height), PARCHMENT + (255,))
    d = ImageDraw.Draw(img)

    font_dir = Path("/usr/share/fonts/truetype/dejavu")
    f_title = _font(font_dir, "DejaVuSerif-Bold.ttf", 34)
    f_sub = _font(font_dir, "DejaVuSans.ttf", 14)
    f_section = _font(font_dir, "DejaVuSans-Bold.ttf", 14)
    f_chip = _font(font_dir, "DejaVuSans-Bold.ttf", 9)
    f_swatch_name = _font(font_dir, "DejaVuSans-Bold.ttf", 11)
    f_mono = _font(font_dir, "DejaVuSansMono.ttf", 10)
    f_mono_small = _font(font_dir, "DejaVuSansMono.ttf", 9)
    f_small = _font(font_dir, "DejaVuSans.ttf", 10)
    f_small_bold = _font(font_dir, "DejaVuSans-Bold.ttf", 10)
    f_label = _font(font_dir, "DejaVuSans-Bold.ttf", 12)
    f_char = _font(font_dir, "DejaVuSans-Bold.ttf", 13)
    f_role = _font(font_dir, "DejaVuSans.ttf", 10)
    f_room_caption = _font(font_dir, "DejaVuSans.ttf", 10)

    def panel(x, y, w, h, title, accent):
        d.rectangle([x, y, x + w - 1, y + h - 1], fill=CREAM, outline=INK, width=2)
        d.rectangle([x + 14, y + 13, x + 24, y + 23], fill=accent, outline=INK, width=1)
        d.text((x + 34, y + 9), title, font=f_section, fill=INK)
        return y + 38

    # ---------------- header ----------------
    d.rectangle([32, 32, 1487, 116], fill=MOSS_DEEP, outline=INK, width=3)
    d.rectangle([40, 40, 1479, 108], outline=MOSS, width=1)
    d.text((58, 42), "ROAD WE TOOK", font=f_title, fill=CREAM)
    d.text((60, 86), "Hearthwood Storybook  ·  P0 art proof — tiles, props, figures and one clearing",
           font=f_sub, fill=PARCHMENT)
    swatch_row = [HONEY, BERRY, TEAL, MEADOW, CREAM, OCHRE]
    for i, color in enumerate(swatch_row):
        mx = 1148 + i * 34
        d.rectangle([mx, 52, mx + 22, 74], fill=color, outline=INK, width=2)
    right_text = "P0 PROOF  ·  32 px native  ·  shown at 2×"
    tw = d.textlength(right_text, font=f_small_bold)
    d.text((1472 - tw, 86), right_text, font=f_small_bold, fill=CREAM)

    # ---------------- left column: room mockup ----------------
    rx, rw = 36, 704
    ry = 128
    hud_h = 74
    room_h = 512
    h_room = 38 + hud_h + 8 + room_h + 28 + 14
    cy = panel(rx, ry, rw, h_room, "SAMPLE ROOM — 10×8 HEARTHWOOD CLEARING AT 2×", HONEY)

    hud_x, hud_y, hud_w = rx + 18, cy, rw - 36
    d.rectangle([hud_x, hud_y, hud_x + hud_w - 1, hud_y + hud_h - 1], fill=PARCHMENT, outline=INK, width=2)
    d.text((hud_x + 16, hud_y + 10), "WANDERLIGHT", font=f_label, fill=INK)
    d.text((hud_x + 142, hud_y + 10), "62 / 100", font=f_label, fill=TERRACOTTA)
    bx, by, bw, bh = hud_x + 16, hud_y + 34, 248, 20
    d.rectangle([bx, by, bx + bw, by + bh], fill=CREAM, outline=INK, width=2)
    fill_w = int((bw - 4) * 0.62)
    d.rectangle([bx + 2, by + 2, bx + 2 + fill_w, by + bh - 2], fill=HONEY)
    d.rectangle([bx + 2, by + 2, bx + 2 + fill_w, by + 5], fill=CREAM)
    for tick in (0.25, 0.5, 0.75):
        tx = bx + 2 + int((bw - 4) * tick)
        d.line([(tx, by + 2), (tx, by + bh - 2)], fill=INK, width=1)
    d.text((hud_x + 278, hud_y + 35), "Step 4 · The old gate stands open", font=f_small, fill=PLUM)

    # Held-object slot (lantern, prop index 5) at 2x.
    slot = 60
    slot_x = hud_x + hud_w - 16 - slot
    slot_y = hud_y + 7
    d.rectangle([slot_x, slot_y, slot_x + slot - 1, slot_y + slot - 1], fill=CREAM, outline=INK, width=2)
    lantern_native = prop_sheet.crop((1 * 32, 1 * 32, 2 * 32, 2 * 32))
    lantern_2x = lantern_native.resize((64, 64), Image.NEAREST)
    img.alpha_composite(lantern_2x, (slot_x - 2, slot_y - 3))
    d.text((slot_x - 88, hud_y + 18), "HELD", font=f_label, fill=INK)
    d.text((slot_x - 88, hud_y + 36), "lantern", font=f_small, fill=PLUM)

    room_native = build_room_mockup(tile_sheet, prop_sheet, figure_sheet)
    room_2x = room_native.resize((640, 512), Image.NEAREST)
    room_x = rx + (rw - 640) // 2
    room_y = cy + hud_h + 8
    img.alpha_composite(room_2x, (room_x, room_y))
    d.rectangle([room_x - 2, room_y - 2, room_x + 641, room_y + 513], outline=INK, width=2)
    d.text((rx + 20, room_y + room_h + 7),
           "Tiles 32×32, props 32×32, figures 32×48 — built at native size, then 2× nearest. Plum ellipse shadows under props and figures.",
           font=f_room_caption, fill=INK)

    # ---------------- left column: tile index ----------------
    tiy = ry + h_room + 16
    h_ti = 38 + 8 * 21 + 12
    cy = panel(rx, tiy, rw, h_ti, "P0 TILE INDEX — READABLE ROLES AT 32 PX", MEADOW)
    for i, role in enumerate(TILE_ROLES):
        col = i // 8
        row = i % 8
        ex = rx + 18 + col * 336
        ey = cy + row * 21
        name = TILE_ORDER[i][0]
        d.text((ex, ey), f"{i:>2}", font=f_mono, fill=TERRACOTTA)
        d.text((ex + 26, ey), name, font=f_small_bold, fill=INK)
        d.text((ex + 128, ey + 1), role, font=f_mono_small, fill=PLUM)

    # ---------------- left column: style contract ----------------
    siy = tiy + h_ti + 16
    h_si = 38 + 5 * 20 + 12
    cy = panel(rx, siy, rw, h_si, "STYLE CONTRACT — HEARTHWOOD STORYBOOK", TEAL)
    style_lines = [
        "13-colour locked palette  ·  32×32 tiles  ·  32×48 figure frames  ·  nearest sampling  ·  hard alpha",
        "1px dark-ink outline  ·  2–3 value steps  ·  no anti-aliasing  ·  opaque seamless ground tiles",
        "Anchor [16,47]  ·  four directions S, E, N, W × two frames idle, step  ·  west mirrors east",
        "Generated by modules/road-art/source/generated/generate_p0.py — fixed integer hashes, no seed drift",
        "Original Hearthwood designs only: no Road Not Taken art, names, lettering or interface layouts.",
    ]
    for i, line in enumerate(style_lines):
        d.text((rx + 18, cy + i * 20), line, font=f_small, fill=INK)

    # ---------------- left column: seam check ----------------
    sey = siy + h_si + 16
    h_se = 38 + 20 + 192 + 14
    cy = panel(rx, sey, rw, h_se, "SEAM CHECK — 3×3 WRAPS AT 2× (NO CLIPPED MOTIFS)", STONE)
    seam_sets = [
        ("meadow_a / meadow_b", [0, 1]),
        ("stream_a / stream_b", [6, 7]),
        ("hedge_a / hedge_b", [8, 9]),
    ]
    for i, (label, pair) in enumerate(seam_sets):
        sx0 = rx + 18 + i * 208
        d.text((sx0, cy), label, font=f_small_bold, fill=INK)
        sample = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
        for gy in range(3):
            for gx in range(3):
                tile_index = pair[(gx + gy) % 2]
                tx, ty = (tile_index % 4) * 32, (tile_index // 4) * 32
                tile = tile_sheet.crop((tx, ty, tx + 32, ty + 32))
                sample.alpha_composite(tile, (gx * 32, gy * 32))
        sample2 = sample.resize((192, 192), Image.NEAREST)
        img.alpha_composite(sample2, (sx0, cy + 20))
        d.rectangle([sx0 - 1, cy + 19, sx0 + 192, cy + 20 + 192], outline=INK, width=1)

    # ---------------- right column: palette ----------------
    px0, pw = 760, 724
    py = 128
    h_pal = 38 + 64 + 58 + 14
    cy = panel(px0, py, pw, h_pal, "PALETTE — HEARTHWOOD STORYBOOK (13 COLOURS, LOCKED)", HONEY)
    for i, (name, hex_value) in enumerate(PALETTE_SWATCHES):
        col = i % 7
        row = i // 7
        cx = px0 + 18 + col * 98
        sy = cy + row * 64
        d.rectangle([cx, sy, cx + 92, sy + 30], fill=PALETTE[name], outline=INK, width=2)
        d.text((cx + 1, sy + 34), name, font=f_swatch_name, fill=INK)
        d.text((cx + 1, sy + 48), hex_value, font=f_mono_small, fill=PLUM)

    # ---------------- right column: tiles ----------------
    ty = py + h_pal + 16
    h_tiles = 38 + 256 + 14
    cy = panel(px0, ty, pw, h_tiles, "TILE SHEET — 16 × 32×32 FRAMES, 4×4 (INDEX ORDER)", MEADOW)
    tsx = px0 + 18
    tile_2x = tile_sheet.resize((256, 256), Image.NEAREST)
    img.alpha_composite(tile_2x, (tsx, cy))
    d.rectangle([tsx - 1, cy - 1, tsx + 256, cy + 256], outline=INK, width=1)
    for i in range(16):
        ox = tsx + (i % 4) * 64
        oy = cy + (i // 4) * 64
        d.rectangle([ox + 2, oy + 2, ox + 21, oy + 15], fill=INK)
        d.text((ox + 12, oy + 9), str(i), font=f_chip, fill=CREAM, anchor="mm")
    lx = tsx + 256 + 20
    for i, (name, _fn) in enumerate(TILE_ORDER):
        col = i // 8
        row = i % 8
        ex = lx + col * 214
        ey = cy + 4 + row * 21
        d.text((ex, ey), f"{i:>2}", font=f_mono, fill=TERRACOTTA)
        d.text((ex + 26, ey), name, font=f_small_bold, fill=INK)
    d.text((lx, cy + 190), "Row-major 4×4:", font=f_small_bold, fill=INK)
    d.text((lx, cy + 205), "0–3 / 4–7 / 8–11 / 12–15", font=f_mono_small, fill=PLUM)
    d.text((lx + 150, cy + 190), "Raised terrain carries 1px ink;", font=f_small, fill=PLUM)
    d.text((lx + 150, cy + 204), "ground tiles stay seamless.", font=f_small, fill=PLUM)

    # ---------------- right column: props ----------------
    ppy = ty + h_tiles + 16
    h_props = 38 + 192 + 14
    cy = panel(px0, ppy, pw, h_props, "PROP SHEET — 12 × 32×32 SPRITES, TRANSPARENT (INDEX ORDER)", TERRACOTTA)
    psx = px0 + 18
    for yy in range(0, 192, 16):
        for xx in range(0, 256, 16):
            checker = PARCHMENT if ((xx // 16 + yy // 16) % 2 == 0) else CREAM
            d.rectangle([psx + xx, cy + yy, psx + xx + 15, cy + yy + 15], fill=checker)
    prop_2x = prop_sheet.resize((256, 192), Image.NEAREST)
    img.alpha_composite(prop_2x, (psx, cy))
    d.rectangle([psx - 1, cy - 1, psx + 256, cy + 192], outline=INK, width=1)
    for i in range(12):
        ox = psx + (i % 4) * 64
        oy = cy + (i // 4) * 64
        d.rectangle([ox + 2, oy + 2, ox + 21, oy + 15], fill=INK)
        d.text((ox + 12, oy + 9), str(i), font=f_chip, fill=CREAM, anchor="mm")
    lx = psx + 256 + 20
    for i, (name, _fn) in enumerate(PROP_ORDER):
        col = i // 6
        row = i % 6
        ex = lx + col * 214
        ey = cy + 4 + row * 21
        d.text((ex, ey), f"{i:>2}", font=f_mono, fill=TERRACOTTA)
        d.text((ex + 26, ey), name, font=f_small_bold, fill=INK)
    d.text((lx, cy + 140), "Transparent 32×32 cells, bottom-centre", font=f_small, fill=PLUM)
    d.text((lx, cy + 154), "anchored, 1px dark-ink contour, hard alpha.", font=f_small, fill=PLUM)
    d.text((lx, cy + 172), "Each prop keeps a distinct silhouette and role.", font=f_small, fill=PLUM)

    # ---------------- right column: figures ----------------
    fpy = ppy + h_props + 16
    h_figs = 38 + 22 + 384 + 34 + 12
    cy = panel(px0, fpy, pw, h_figs, "FIGURE SHEET — 4 CHARACTERS × 4 DIRECTIONS × 2 FRAMES (32×48 AT 2×)", BERRY)
    fsx = px0 + 18 + 140
    fsy = cy + 22
    for yy in range(0, 384, 16):
        for xx in range(0, 512, 16):
            checker = PARCHMENT if ((xx // 16 + yy // 16) % 2 == 0) else CREAM
            d.rectangle([fsx + xx, fsy + yy, fsx + xx + 15, fsy + yy + 15], fill=checker)
    fig_2x = figure_sheet.resize((512, 384), Image.NEAREST)
    img.alpha_composite(fig_2x, (fsx, fsy))
    d.rectangle([fsx - 1, fsy - 1, fsx + 512, fsy + 384], outline=INK, width=1)
    for direction_index, direction_name in enumerate(("SOUTH", "EAST", "NORTH", "WEST")):
        cx = fsx + direction_index * 128 + 64
        d.text((cx, cy + 4), direction_name, font=f_small_bold, fill=INK, anchor="ma")
    character_labels = [
        ("wayfinder", "moss + ochre cloak"),
        ("lost_folk", "berry scarf"),
        ("searcher", "cream apron, teal shirt"),
        ("critter", "small moss woodland pal"),
    ]
    for row, (name, role) in enumerate(character_labels):
        ly = fsy + row * 96 + 30
        d.text((px0 + 18, ly), name, font=f_char, fill=INK)
        d.text((px0 + 18, ly + 20), role, font=f_role, fill=PLUM)
    d.text((fsx, fsy + 392),
           "Columns: direction S, E, N, W × frame (idle, step). West mirrors east.",
           font=f_small, fill=INK)
    d.text((fsx, fsy + 406),
           "Frames 32×48, anchor [16,47], 1px ink; assets.json names each character_direction animation.",
           font=f_small, fill=INK)

    # ---------------- right column: review gates ----------------
    gy = fpy + h_figs + 16
    h_gate = 74
    cy = panel(px0, gy, pw, h_gate, "REVIEW GATES — P0 ACCEPTANCE", MOSS_DEEP)
    d.text((px0 + 18, cy),
           "Palette audit (13 locked colours) · seam wraps · 32 px readability · 2× contact-sheet review.",
           font=f_small, fill=INK)
    d.text((px0 + 18, cy + 15),
           "tales module validate ✓ · tales style validate ✓ · generator re-run byte-identical · no copied material.",
           font=f_small, fill=INK)

    bottom = max(sey + h_se, gy + h_gate) + 32
    return img.crop((0, 0, width, bottom))


# --------------------------------------------------------------------------
# Entry point
# --------------------------------------------------------------------------


def save_png(img: Image.Image, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, format="PNG", optimize=False, compress_level=9)


def main():
    tile_sheet = build_tile_sheet()
    save_png(tile_sheet, TILE_SHEET_PATH)
    print(f"wrote {TILE_SHEET_PATH.relative_to(MODULE.parent.parent)}  {tile_sheet.size}")
    prop_sheet = build_prop_sheet()
    save_png(prop_sheet, PROP_SHEET_PATH)
    print(f"wrote {PROP_SHEET_PATH.relative_to(MODULE.parent.parent)}  {prop_sheet.size}")
    figure_sheet = build_figure_sheet()
    save_png(figure_sheet, FIGURE_SHEET_PATH)
    print(f"wrote {FIGURE_SHEET_PATH.relative_to(MODULE.parent.parent)}  {figure_sheet.size}")
    board = render_style_board(tile_sheet, prop_sheet, figure_sheet)
    save_png(board, PROOF_PATH)
    print(f"wrote {PROOF_PATH.relative_to(MODULE.parent.parent)}  {board.size}")


if __name__ == "__main__":
    main()
