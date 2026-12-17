#!/usr/bin/env python3
"""P5 weather HUD icons, weather cue SFX and the review board.

Deterministic and original: four 32px icons in the locked Hearthwood palette
and four short one-shot WAV cues. No sampled or copied weather media.
"""
from __future__ import annotations

import math
import random
import struct
import wave
from pathlib import Path

from PIL import Image, ImageDraw

import generate_p0 as p0

MODULE = p0.MODULE
ROOT = MODULE.parent.parent
UI = MODULE / "ui"
AUDIO = MODULE / "audio"
PROOF = MODULE / "source" / "generated" / "road_p5_weather_board.png"
SAMPLE_RATE = 16000

WEATHERS = [
    ("Cold Snap", "cold_snap", "walk 0 · carry 1"),
    ("Still Air", "still_air", "walk 0 · carry 0"),
    ("Deep Snow", "deep_snow", "walk 0 · carry 2"),
    ("Blizzard", "blizzard", "walk 1 · carry 2"),
]


def base_icon(fill: tuple[int, int, int]) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([2, 2, 29, 29], radius=7, fill=p0.INK + (255,))
    d.rounded_rectangle([4, 4, 27, 27], radius=6, fill=fill + (255,))
    d.rounded_rectangle([3, 3, 28, 28], radius=7, outline=p0.CREAM + (255,), width=1)
    return img, d


def icon_cold_snap() -> Image.Image:
    img, d = base_icon(p0.PLUM)
    # Six-point snowflake in cream with teal tips.
    cx, cy = 16, 16
    for dx, dy in [(0, -8), (0, 8), (-8, 0), (8, 0)]:
        d.line([cx, cy, cx + dx, cy + dy], fill=p0.CREAM + (255,), width=2)
    for sx, sy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        d.line([cx, cy, cx + 5 * sx, cy + 5 * sy], fill=p0.CREAM + (255,), width=1)
        d.point([cx + 6 * sx, cy + 6 * sy], fill=p0.TEAL + (255,))
    d.ellipse([13, 13, 19, 19], fill=p0.TEAL + (255,), outline=p0.INK + (255,))
    d.ellipse([14, 14, 17, 17], fill=p0.CREAM + (255,))
    return img


def icon_still_air() -> Image.Image:
    img, d = base_icon(p0.MOSS_DEEP)
    # Warm sun and still horizontal air.
    d.ellipse([10, 8, 22, 20], fill=p0.HONEY + (255,), outline=p0.INK + (255,))
    d.ellipse([13, 11, 19, 17], fill=p0.CREAM + (255,))
    for x, y in [(16, 4), (16, 24), (5, 14), (27, 14), (8, 6), (24, 6), (8, 22), (24, 22)]:
        d.line([x, y, x, y], fill=p0.HONEY + (255,), width=2)
    d.line([8, 25, 24, 25], fill=p0.CREAM + (255,), width=1)
    d.ellipse([23, 21, 27, 25], fill=p0.MEADOW + (255,), outline=p0.INK + (255,))
    return img


def icon_deep_snow() -> Image.Image:
    img, d = base_icon(p0.STONE)
    # Snow mound and hanging flakes.
    d.ellipse([5, 19, 27, 31], fill=p0.CREAM + (255,), outline=p0.INK + (255,))
    d.line([8, 25, 24, 25], fill=p0.PARCHMENT + (255,), width=1)
    for x, y in [(9, 7), (16, 4), (23, 7), (12, 13), (20, 13)]:
        d.line([x - 1, y, x + 1, y], fill=p0.CREAM + (255,), width=1)
        d.line([x, y - 1, x, y + 1], fill=p0.CREAM + (255,), width=1)
    d.line([10, 18, 22, 18], fill=p0.STONE + (255,), width=1)
    return img


def icon_blizzard() -> Image.Image:
    img, d = base_icon(p0.BERRY)
    # Wind curls and hard snow strokes.
    d.arc([5, 8, 23, 20], 180, 330, fill=p0.CREAM + (255,), width=2)
    d.arc([10, 14, 28, 26], 170, 320, fill=p0.CREAM + (255,), width=2)
    d.line([6, 12, 18, 12], fill=p0.CREAM + (255,), width=2)
    d.line([12, 18, 25, 18], fill=p0.CREAM + (255,), width=2)
    for x, y in [(7, 6), (25, 7), (9, 25), (24, 28)]:
        d.line([x, y, x + 2, y + 2], fill=p0.TEAL + (255,), width=1)
    return img


def weather_icon(key: str) -> Image.Image:
    return {
        "cold_snap": icon_cold_snap,
        "still_air": icon_still_air,
        "deep_snow": icon_deep_snow,
        "blizzard": icon_blizzard,
    }[key]()


def cue_pcm(key: str) -> bytes:
    seconds = 0.9
    count = int(SAMPLE_RATE * seconds)
    samples = [0.0] * count
    if key == "cold_snap":
        tones = [(1320.0, 0.18, 2.4), (1760.0, 0.11, 3.0), (220.0, 0.09, 0.8), (2640.0, 0.05, 4.0)]
    elif key == "still_air":
        tones = [(392.0, 0.14, 1.4), (523.25, 0.12, 1.8), (659.25, 0.1, 2.2), (784.0, 0.07, 2.6), (1046.5, 0.04, 3.0)]
    elif key == "deep_snow":
        tones = [(130.8, 0.16, 1.2), (196.0, 0.12, 1.5), (392.0, 0.08, 2.4), (784.0, 0.04, 3.1)]
    else:
        tones = [(110.0, 0.13, 0.9), (164.75, 0.09, 1.1), (220.0, 0.05, 1.4)]
    for frequency, amp, decay in tones:
        for i in range(count):
            t = i / SAMPLE_RATE
            env = min(1.0, t / 0.025) * math.exp(-decay * t)
            samples[i] += amp * env * math.sin(2 * math.pi * frequency * t)
    if key == "blizzard":
        rng = random.Random(4177)
        band = 0.0
        for i in range(count):
            t = i / SAMPLE_RATE
            band = band * 0.88 + (rng.random() * 2.0 - 1.0) * 0.12
            env = min(1.0, t / 0.08) * math.exp(-1.4 * t)
            samples[i] += 0.22 * env * band
    elif key == "deep_snow":
        rng = random.Random(4178)
        band = 0.0
        for i in range(count):
            t = i / SAMPLE_RATE
            band = band * 0.94 + (rng.random() * 2.0 - 1.0) * 0.06
            samples[i] += 0.06 * math.exp(-2.2 * t) * band
    peak = max(1e-9, max(abs(s) for s in samples))
    pcm = bytearray()
    for s in samples:
        v = max(-1.0, min(1.0, s / peak * 0.55))
        pcm += struct.pack("<h", int(round(v * 32767)))
    return bytes(pcm)


def write_wav(path: Path, pcm: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(SAMPLE_RATE)
        out.writeframes(pcm)


def board(icons: list[tuple[str, Image.Image, str]]) -> Image.Image:
    font_dir = Path("/usr/share/fonts/truetype/dejavu")
    f_title = p0._font(font_dir, "DejaVuSerif-Bold.ttf", 25)
    f_sub = p0._font(font_dir, "DejaVuSans.ttf", 11)
    f_name = p0._font(font_dir, "DejaVuSans-Bold.ttf", 16)
    f_cost = p0._font(font_dir, "DejaVuSans.ttf", 11)
    f_small = p0._font(font_dir, "DejaVuSans.ttf", 9)
    width, height = 900, 390
    img = Image.new("RGBA", (width, height), p0.PARCHMENT + (255,))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, width - 1, 58], fill=p0.MOSS_DEEP)
    d.text((20, 10), "ROAD WE TOOK — P5 WEATHER", font=f_title, fill=p0.CREAM)
    d.text((22, 38), "Four Hearthwood weather states · 32px HUD icons · short generated condition cues · locked thirteen-colour palette", font=f_sub, fill=p0.CREAM)
    for index, (name, icon, costs) in enumerate(icons):
        x = 30 + (index % 2) * 430
        y = 90 + (index // 2) * 125
        img.alpha_composite(icon.resize((64, 64), Image.NEAREST), (x, y))
        d.text((x + 76, y + 7), name, font=f_name, fill=p0.INK)
        d.text((x + 76, y + 32), costs, font=f_cost, fill=p0.PLUM)
        d.text((x - 2, y + 70), f"ui/weather_{name.lower().replace(' ', '_')}.png", font=f_small, fill=p0.PLUM)
    d.text((28, height - 40), "Cold Snap is the baseline weather; Still Air is the peaceful break; Deep Snow and Blizzard are the heavy-load states. Blizzard is the special weather.", font=f_small, fill=p0.INK)
    d.text((28, height - 24), "Weather cues: road-art:sfx_weather_* · HUD icon binding: ui_weather_icon · generated by generate_weather.py", font=f_small, fill=p0.INK)
    return img


def main() -> None:
    entries = []
    for name, key, costs in WEATHERS:
        icon = weather_icon(key)
        path = UI / f"weather_{key}.png"
        p0.save_png(icon, path)
        pcm = cue_pcm(key)
        write_wav(AUDIO / f"sfx_weather_{key}.wav", pcm)
        entries.append((name, icon, costs))
        print(f"wrote {path.relative_to(ROOT)} and audio/sfx_weather_{key}.wav")
    proof = board(entries)
    p0.save_png(proof, PROOF)
    print(f"wrote {PROOF.relative_to(ROOT)}  {proof.size}")


if __name__ == "__main__":
    main()
