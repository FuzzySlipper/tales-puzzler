#!/usr/bin/env python3
"""Generate the M3.8 original Hearthwood object-icon batch and review board.

194 new 32x32 object icons are generated from the M3.8 object catalog source.
The 24 catalog entries that reuse existing accepted P0-P3 art are not redrawn.
The palette is restricted to the locked Hearthwood thirteen colours.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw

import generate_p0 as p0

ROOT = Path(__file__).resolve().parents[4]
ROAD_COVER = ROOT / "modules" / "road-cover"
CATALOG = ROAD_COVER / "source" / "content" / "objects.json"
ASSETS = ROOT / "modules" / "road-art" / "assets.json"
ART_MODULE = ROOT / "modules" / "road-art"
OUT_DIR = ART_MODULE / "objects" / "m38"
PROOF = ART_MODULE / "source" / "generated" / "road_m38_object_catalog.png"
INK = p0.INK
CREAM = p0.CREAM
PARCHMENT = p0.PARCHMENT

FAMILY_ORDER = [
    "flora", "fauna", "lost_folk", "village_home", "food_forage",
    "crafted_tools", "charms_trophies", "terrain_weather", "secrets_curios",
    "expansion_curios",
]
FAMILY_LABELS = {
    "flora": "Flora",
    "fauna": "Fauna",
    "lost_folk": "Lost folk and searchers",
    "village_home": "Village and home",
    "food_forage": "Food and forage",
    "crafted_tools": "Crafted goods and tools",
    "charms_trophies": "Charms and trophies",
    "terrain_weather": "Terrain, weather and landmarks",
    "secrets_curios": "Secrets and curios",
    "expansion_curios": "Expansion curios",
}
PALETTES = {
    "flora": [p0.MOSS, p0.MEADOW, p0.MOSS_DEEP, p0.HONEY, p0.BERRY, p0.CREAM],
    "fauna": [p0.OCHRE, p0.TERRACOTTA, p0.STONE, p0.MOSS, p0.PLUM, p0.CREAM],
    "lost_folk": [p0.BERRY, p0.TERRACOTTA, p0.HONEY, p0.TEAL, p0.PLUM, p0.OCHRE],
    "village_home": [p0.OCHRE, p0.TERRACOTTA, p0.TEAL, p0.STONE, p0.PARCHMENT, p0.MOSS],
    "food_forage": [p0.HONEY, p0.OCHRE, p0.BERRY, p0.CREAM, p0.TERRACOTTA, p0.MEADOW],
    "crafted_tools": [p0.STONE, p0.OCHRE, p0.TERRACOTTA, p0.TEAL, p0.PLUM, p0.CREAM],
    "charms_trophies": [p0.HONEY, p0.BERRY, p0.TEAL, p0.OCHRE, p0.PLUM, p0.CREAM],
    "terrain_weather": [p0.STONE, p0.TEAL, p0.CREAM, p0.PLUM, p0.OCHRE, p0.MOSS],
    "secrets_curios": [p0.TEAL, p0.BERRY, p0.HONEY, p0.PLUM, p0.STONE, p0.CREAM],
    "expansion_curios": [p0.TEAL, p0.BERRY, p0.HONEY, p0.PLUM, p0.STONE, p0.CREAM],
}


def hv(text: str, salt: int = 0) -> int:
    return int(hashlib.sha256(f"{text}:{salt}".encode()).hexdigest()[:8], 16)


def pick(text: str, items: list, salt: int = 0):
    return items[hv(text, salt) % len(items)]


def ell(d: ImageDraw.ImageDraw, box, fill) -> None:
    d.ellipse(box, fill=fill, outline=INK)


def poly(d: ImageDraw.ImageDraw, pts, fill) -> None:
    d.polygon(pts, fill=fill, outline=INK)


def line(d: ImageDraw.ImageDraw, pts, fill, width: int = 1) -> None:
    d.line(pts, fill=fill, width=width)


def stem(d: ImageDraw.ImageDraw, x: int = 16, top: int = 12, bottom: int = 28, color=p0.MOSS_DEEP) -> None:
    line(d, [(x, top), (x, bottom)], color, 2)


def leaf(d: ImageDraw.ImageDraw, x: int, y: int, color, direction: int = 1) -> None:
    poly(d, [(x, y), (x + direction * 7, y - 3), (x + direction * 8, y + 2), (x + direction * 2, y + 4)], color)


def flower(d: ImageDraw.ImageDraw, name: str, rng: int) -> None:
    stem(d)
    a = pick(name, PALETTES["flora"], 2)
    for dx, dy in [(0, -5), (5, -2), (5, 4), (0, 7), (-5, 4), (-5, -2)]:
        ell(d, (13 + dx, 8 + dy, 19 + dx, 14 + dy), a)
    ell(d, (13, 13, 19, 19), p0.HONEY)
    ell(d, (15, 15, 17, 17), INK)
    leaf(d, 15, 22, pick(name, PALETTES["flora"], 3), -1)
    leaf(d, 17, 25, pick(name, PALETTES["flora"], 4), 1)


def seed_pod(d: ImageDraw.ImageDraw, name: str) -> None:
    stem(d, bottom=22)
    a = pick(name, PALETTES["flora"], 2)
    ell(d, (10, 15, 22, 28), a)
    poly(d, [(9, 15), (16, 10), (23, 15)], pick(name, PALETTES["flora"], 3))
    line(d, [(12, 23), (20, 23)], INK)
    leaf(d, 13, 27, pick(name, PALETTES["flora"], 4), -1)


def leaf_plant(d: ImageDraw.ImageDraw, name: str) -> None:
    stem(d)
    a = pick(name, PALETTES["flora"], 2)
    b = pick(name, PALETTES["flora"], 3)
    for y, direction, color in [(20, -1, a), (20, 1, b), (15, -1, b), (15, 1, a), (10, -1, a), (10, 1, b)]:
        leaf(d, 16, y, color, direction)
    ell(d, (14, 7, 18, 11), pick(name, PALETTES["flora"], 4))


def draw_flora(d: ImageDraw.ImageDraw, name: str, rng: int) -> None:
    low = name.lower()
    if any(w in low for w in ("bell", "bloom", "blossom", "petal", "cup", "clover")):
        flower(d, name, rng)
    elif any(w in low for w in ("acorn", "seed", "pod", "cap", "root", "bulb")):
        seed_pod(d, name)
    else:
        leaf_plant(d, name)


def bird(d: ImageDraw.ImageDraw, name: str) -> None:
    a = pick(name, PALETTES["fauna"], 2)
    ell(d, (8, 15, 23, 25), a)
    ell(d, (18, 10, 26, 18), a)
    poly(d, [(25, 14), (30, 16), (25, 18)], p0.HONEY)
    ell(d, (22, 13, 23, 14), INK)
    line(d, [(12, 24), (12, 29)], p0.OCHRE)
    line(d, [(18, 24), (18, 29)], p0.OCHRE)
    poly(d, [(10, 19), (4, 16), (9, 22)], pick(name, PALETTES["fauna"], 3))


def quadruped(d: ImageDraw.ImageDraw, name: str) -> None:
    a = pick(name, PALETTES["fauna"], 2)
    b = pick(name, PALETTES["fauna"], 3)
    ell(d, (5, 15, 23, 25), a)
    ell(d, (20, 10, 29, 19), a)
    for x in (9, 16):
        line(d, [(x, 23), (x, 29)], b, 2)
    for x in (22, 26):
        line(d, [(x, 21), (x, 29)], b, 2)
    poly(d, [(21, 10), (22, 4), (25, 10)], b)
    poly(d, [(25, 10), (28, 5), (29, 11)], b)
    ell(d, (26, 14, 27, 15), INK)
    poly(d, [(7, 19), (2, 14), (4, 22)], b)


def insect(d: ImageDraw.ImageDraw, name: str) -> None:
    a = pick(name, PALETTES["fauna"], 2)
    b = pick(name, PALETTES["fauna"], 3)
    ell(d, (12, 8, 20, 28), a)
    ell(d, (4, 12, 14, 24), b)
    ell(d, (18, 12, 28, 24), b)
    line(d, [(13, 8), (10, 3)], INK)
    line(d, [(19, 8), (22, 3)], INK)
    ell(d, (15, 12, 17, 14), INK)


def draw_fauna(d: ImageDraw.ImageDraw, name: str, rng: int) -> None:
    low = name.lower()
    if any(w in low for w in ("wren", "finch", "lark", "thrush", "owl", "heron")):
        bird(d, name)
    elif any(w in low for w in ("moth", "beetle")):
        insect(d, name)
    else:
        quadruped(d, name)


def draw_lost_folk(d: ImageDraw.ImageDraw, name: str, rng: int) -> None:
    cloak = pick(name, PALETTES["lost_folk"], 2)
    hat = pick(name, PALETTES["lost_folk"], 3)
    poly(d, [(8, 28), (10, 15), (22, 15), (25, 28)], cloak)
    ell(d, (11, 6, 21, 17), p0.PARCHMENT)
    poly(d, [(9, 9), (16, 2), (23, 9)], hat)
    line(d, [(16, 16), (16, 20)], INK)
    ell(d, (13, 11, 14, 12), INK)
    ell(d, (18, 11, 19, 12), INK)
    line(d, [(16, 18), (18, 18)], p0.BERRY)


def draw_village_home(d: ImageDraw.ImageDraw, name: str, rng: int) -> None:
    low = name.lower()
    a = pick(name, PALETTES["village_home"], 2)
    b = pick(name, PALETTES["village_home"], 3)
    if any(w in low for w in ("kettle", "oven", "crock", "jug", "press", "jar", "box", "barrel", "basket", "bundle", "pouch", "case", "spool", "coil", "barrel")):
        ell(d, (8, 10, 24, 28), a)
        d.rectangle((8, 15, 24, 17), fill=b, outline=INK)
        d.rectangle((13, 7, 19, 11), fill=b, outline=INK)
        line(d, [(9, 12), (6, 10)], INK)
    elif any(w in low for w in ("broom", "fork", "hook", "ladle", "dipper", "shears", "pick", "latch", "mold", "stand", "rack", "shelf", "table", "stool", "bed", "hearth")):
        line(d, [(16, 28), (16, 10)], b, 2)
        poly(d, [(10, 10), (22, 10), (25, 15), (7, 15)], a)
        line(d, [(11, 21), (21, 21)], b)
    else:
        poly(d, [(6, 14), (16, 6), (26, 14), (26, 27), (6, 27)], a)
        poly(d, [(13, 18), (19, 18), (19, 27), (13, 27)], b)
        line(d, [(10, 15), (22, 15)], INK)


def draw_food(d: ImageDraw.ImageDraw, name: str, rng: int) -> None:
    low = name.lower()
    a = pick(name, PALETTES["food_forage"], 2)
    b = pick(name, PALETTES["food_forage"], 3)
    if any(w in low for w in ("loaf", "cake", "pie", "tart", "sugar", "drops", "jam")):
        ell(d, (5, 14, 27, 27), a)
        d.arc((7, 9, 25, 25), 200, 340, fill=b, width=2)
        for x in (10, 16, 22):
            line(d, [(x, 17), (x + 2, 23)], b)
    elif any(w in low for w in ("basket", "bag", "bundle")):
        poly(d, [(7, 13), (25, 13), (22, 27), (10, 27)], a)
        d.arc((9, 5, 23, 17), 180, 360, fill=INK, width=2)
        line(d, [(11, 18), (21, 18)], b)
    elif any(w in low for w in ("pot", "stew", "tea", "press", "cup")):
        ell(d, (7, 13, 25, 28), a)
        ell(d, (10, 9, 22, 17), b)
        line(d, [(25, 18), (29, 20)], INK)
    else:
        ell(d, (8, 10, 24, 26), a)
        ell(d, (10, 8, 16, 14), b)
        leaf(d, 16, 10, p0.MOSS, 1)


def draw_crafted(d: ImageDraw.ImageDraw, name: str, rng: int) -> None:
    low = name.lower()
    a = pick(name, PALETTES["crafted_tools"], 2)
    b = pick(name, PALETTES["crafted_tools"], 3)
    if any(w in low for w in ("ladle", "spoon", "dipper", "needle", "pin")):
        line(d, [(12, 27), (22, 8)], a, 2)
        ell(d, (19, 4, 27, 12), b)
    elif any(w in low for w in ("shears", "fork", "hook", "pick", "latch")):
        line(d, [(10, 27), (18, 8)], a, 2)
        line(d, [(22, 27), (14, 8)], a, 2)
        d.arc((10, 3, 22, 15), 180, 360, fill=b, width=2)
    elif any(w in low for w in ("basket", "bundle", "coil", "spool", "pouch", "case", "box")):
        ell(d, (8, 10, 24, 28), a)
        d.rectangle((8, 15, 24, 17), fill=b, outline=INK)
    elif any(w in low for w in ("board", "mold", "press", "plate")):
        d.rectangle((5, 10, 27, 24), fill=a, outline=INK)
        d.rectangle((9, 14, 23, 20), fill=b, outline=INK)
    else:
        ell(d, (7, 9, 25, 25), a)
        line(d, [(10, 20), (22, 12)], b, 2)
        ell(d, (16, 6, 20, 10), p0.CREAM)


def draw_charm(d: ImageDraw.ImageDraw, name: str, rng: int) -> None:
    low = name.lower()
    a = pick(name, PALETTES["charms_trophies"], 2)
    b = pick(name, PALETTES["charms_trophies"], 3)
    if any(w in low for w in ("feather", "leaf")):
        line(d, [(10, 27), (22, 6)], b, 2)
        ell(d, (7, 10, 18, 22), a)
        line(d, [(10, 25), (20, 8)], INK)
    elif any(w in low for w in ("star", "badge", "medallion", "coin", "token", "seal", "mark")):
        centre = 16
        pts = []
        for i in range(10):
            import math
            angle = -math.pi / 2 + i * math.pi / 5
            radius = 11 if i % 2 == 0 else 5
            pts.append((centre + radius * math.cos(angle), centre + radius * math.sin(angle)))
        poly(d, pts, a)
        ell(d, (13, 13, 19, 19), b)
    elif any(w in low for w in ("knot", "thread", "button")):
        ell(d, (8, 10, 24, 26), a)
        ell(d, (11, 13, 21, 23), b)
        line(d, [(12, 18), (20, 18)], INK)
    else:
        ell(d, (11, 12, 21, 26), a)
        d.arc((10, 5, 22, 18), 180, 360, fill=INK, width=2)
        ell(d, (13, 16, 19, 22), b)
        line(d, [(16, 23), (16, 29)], INK)


def draw_terrain(d: ImageDraw.ImageDraw, name: str, rng: int) -> None:
    low = name.lower()
    a = pick(name, PALETTES["terrain_weather"], 2)
    b = pick(name, PALETTES["terrain_weather"], 3)
    if any(w in low for w in ("drift", "snow", "mist", "wind", "vane", "rain", "pool", "bank")):
        ell(d, (5, 11, 27, 24), a)
        ell(d, (4, 14, 14, 24), p0.CREAM)
        ell(d, (18, 8, 28, 18), b)
        for x, y in [(8, 6), (20, 3), (26, 27)]:
            line(d, [(x, y), (x + 2, y + 2)], p0.CREAM)
    elif any(w in low for w in ("log", "root", "hollow")):
        d.rectangle((5, 12, 27, 24), fill=a, outline=INK)
        ell(d, (22, 12, 30, 24), b)
        line(d, [(9, 15), (20, 15)], p0.MOSS)
    else:
        poly(d, [(5, 27), (12, 9), (20, 19), (27, 27)], a)
        poly(d, [(16, 27), (22, 14), (28, 27)], b)
        line(d, [(13, 16), (16, 21)], INK)


def draw_secret(d: ImageDraw.ImageDraw, name: str, rng: int) -> None:
    low = name.lower()
    a = pick(name, PALETTES["secrets_curios"], 2)
    b = pick(name, PALETTES["secrets_curios"], 3)
    if "twin-bole" in low:
        line(d, [(8, 28), (10, 6)], p0.MOSS_DEEP, 3)
        line(d, [(24, 28), (22, 6)], p0.MOSS_DEEP, 3)
        ell(d, (8, 3, 24, 16), p0.MOSS)
        poly(d, [(12, 28), (16, 16), (20, 28)], b)
    elif "root bridge" in low:
        line(d, [(4, 22), (28, 18)], p0.OCHRE, 3)
        line(d, [(8, 20), (8, 29)], p0.MOSS_DEEP, 2)
        line(d, [(23, 18), (23, 29)], p0.MOSS_DEEP, 2)
        line(d, [(4, 22), (28, 18)], INK)
    elif "standing stone" in low:
        poly(d, [(11, 28), (12, 7), (20, 5), (22, 28)], a)
        line(d, [(15, 13), (18, 13)], b)
        line(d, [(15, 18), (18, 18)], b)
    elif "lattice" in low:
        for x in (8, 14, 20, 26):
            line(d, [(x, 6), (x, 28)], p0.MOSS_DEEP, 2)
        for y in (10, 16, 22):
            line(d, [(5, y), (28, y)], b, 1)
    elif any(w in low for w in ("key", "locket", "ring")):
        ell(d, (5, 8, 17, 20), a)
        line(d, [(15, 17), (27, 27)], b, 2)
        line(d, [(21, 22), (18, 25)], INK)
        line(d, [(24, 24), (21, 27)], INK)
    elif any(w in low for w in ("feather", "leaf")):
        line(d, [(8, 28), (24, 6)], b, 2)
        ell(d, (6, 10, 20, 24), a)
    elif any(w in low for w in ("shell", "cup", "bell", "mask", "eye")):
        ell(d, (7, 11, 25, 27), a)
        d.arc((9, 5, 23, 19), 180, 360, fill=b, width=2)
        ell(d, (13, 17, 19, 23), b)
    elif any(w in low for w in ("stone", "rune", "token", "pebble", "shard", "button")):
        poly(d, [(7, 25), (10, 10), (18, 6), (25, 15), (24, 27)], a)
        line(d, [(14, 13), (18, 17)], b)
    else:
        ell(d, (7, 9, 25, 27), a)
        ell(d, (11, 13, 21, 23), b)
        line(d, [(16, 5), (16, 11)], INK)


def draw_expansion(d: ImageDraw.ImageDraw, name: str, rng: int) -> None:
    low = name.lower()
    if any(w in low for w in ("loaf", "jam")):
        draw_food(d, name, rng)
    elif any(w in low for w in ("box", "pouch", "trowel", "dipper", "thread", "compass", "whistle")):
        draw_crafted(d, name, rng)
    elif any(w in low for w in ("kettle", "cup", "garland", "windchime", "basket", "apron", "map")):
        draw_village_home(d, name, rng)
    elif any(w in low for w in ("pinecone", "clover", "seed")):
        draw_flora(d, name, rng)
    else:
        draw_secret(d, name, rng)


DRAW = {
    "flora": draw_flora,
    "fauna": draw_fauna,
    "lost_folk": draw_lost_folk,
    "village_home": draw_village_home,
    "food_forage": draw_food,
    "crafted_tools": draw_crafted,
    "charms_trophies": draw_charm,
    "terrain_weather": draw_terrain,
    "secrets_curios": draw_secret,
    "expansion_curios": draw_expansion,
}


def make_icon(entry: dict) -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    DRAW[entry["family"]](d, entry["name"], hv(entry["id"]))
    return img


def board(generated: list[dict]) -> Image.Image:
    font_dir = Path("/usr/share/fonts/truetype/dejavu")
    f_title = p0._font(font_dir, "DejaVuSerif-Bold.ttf", 24)
    f_sub = p0._font(font_dir, "DejaVuSans.ttf", 10)
    f_head = p0._font(font_dir, "DejaVuSans-Bold.ttf", 13)
    f_name = p0._font(font_dir, "DejaVuSans.ttf", 8)
    cols = 12
    cell_w, cell_h = 104, 46
    margin = 24
    # Fit the board to the 194 generated icons, grouped by family.
    rows = 0
    for family in FAMILY_ORDER:
        count = sum(1 for entry in generated if entry["family"] == family)
        rows += (count + cols - 1) // cols
    height = 86 + rows * cell_h + len(FAMILY_ORDER) * 28 + 28
    width = margin * 2 + cols * cell_w
    img = Image.new("RGBA", (width, height), PARCHMENT + (255,))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, width - 1, 62), fill=p0.MOSS_DEEP)
    d.text((margin, 10), "ROAD WE TOOK — M3.8 OBJECT CATALOG", font=f_title, fill=CREAM)
    d.text((margin, 40), "194 new 32px icons · 24 existing accepted sprites reused · locked thirteen-colour palette · deterministic generation", font=f_sub, fill=CREAM)
    y = 84
    for family in FAMILY_ORDER:
        items = [entry for entry in generated if entry["family"] == family]
        if not items:
            continue
        d.text((margin, y), f"{FAMILY_LABELS[family]} — {len(items)}", font=f_head, fill=INK)
        y += 24
        for index, entry in enumerate(items):
            col = index % cols
            row = index // cols
            x = margin + col * cell_w
            yy = y + row * cell_h
            icon = make_icon(entry)
            img.alpha_composite(icon, (x, yy + 4))
            label = entry["name"]
            if len(label) > 16:
                label = label[:15] + "…"
            d.text((x + 36, yy + 6), label, font=f_name, fill=INK)
            d.text((x + 36, yy + 18), entry["family"].replace("_", " "), font=f_name, fill=p0.PLUM)
        y += ((len(items) + cols - 1) // cols) * cell_h + 2
    return img


def sync_assets(generated: list[dict]) -> None:
    assets = json.loads(ASSETS.read_text())
    by_id = {entry.get("id"): entry for entry in assets if entry.get("type") == "asset"}
    for entry in generated:
        asset_id = entry["sprite"].split(":", 1)[1]
        file_path = f"objects/m38/{asset_id.removeprefix('m38_prop_')}.png"
        item = {
            "type": "asset", "id": asset_id, "media": "sheet", "file": file_path,
            "sampling": "nearest", "frame_size": [32, 32], "frame_count": 1,
            "faces": "right", "anchor": [16, 31], "height": 0.35,
            "animations": {"idle": {"frames": [0], "fps": 1, "loop": True}},
        }
        if asset_id in by_id:
            by_id[asset_id].update(item)
        else:
            assets.append(item)
            by_id[asset_id] = item
    ASSETS.write_text(json.dumps(assets, indent=2, ensure_ascii=False) + "\n")


def prune_generated(generated: list[dict]) -> None:
    keep_assets = {entry["sprite"].split(":", 1)[1] for entry in generated}
    keep_files = {asset_id.removeprefix("m38_prop_") + ".png" for asset_id in keep_assets}
    assets = json.loads(ASSETS.read_text())
    kept = []
    removed = []
    for entry in assets:
        if entry.get("type") == "asset" and entry.get("id", "").startswith("m38_prop_") and entry["id"] not in keep_assets:
            removed.append(entry)
        else:
            kept.append(entry)
    ASSETS.write_text(json.dumps(kept, indent=2, ensure_ascii=False) + "\n")
    for entry in removed:
        stale = OUT_DIR / (entry["id"].removeprefix("m38_prop_") + ".png")
        if stale.exists():
            stale.unlink()
    for stale in OUT_DIR.glob("*.png"):
        if stale.name not in keep_files:
            stale.unlink()


def main() -> None:
    document = json.loads(CATALOG.read_text())
    objects = document["objects"]
    generated = [entry for entry in objects if entry.get("art_source") == "generated"]
    assert len(objects) == 218, len(objects)
    assert len(generated) == 194, len(generated)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for entry in generated:
        image = make_icon(entry)
        asset_id = entry["sprite"].split(":", 1)[1]
        filename = asset_id.removeprefix("m38_prop_") + ".png"
        image.save(OUT_DIR / filename, "PNG")
    sync_assets(generated)
    prune_generated(generated)
    proof = board(generated)
    proof.save(PROOF, "PNG")
    print(f"wrote {len(generated)} icons under {OUT_DIR.relative_to(ROOT)} and {PROOF.relative_to(ROOT)} {proof.size}")


if __name__ == "__main__":
    main()
