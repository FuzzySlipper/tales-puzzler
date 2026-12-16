#!/usr/bin/env python3
"""P4 terrain-family audio: six deterministic four-second ambient loops.

Each WAV is mono 16-bit at 16000 Hz. The drones use only integer-cycle tones
(and integer-cycle amplitude modulation) so the loop is seamless; short
interior chimes/notes start and end in silence. Regenerates byte-for-byte:
  modules/road-art/audio/amb_{hearthwood,amberfall,duskwood,frostmere,icehollow,weaver}.wav
  modules/road-art/source/generated/road_p4_audio_board.png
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
AUDIO_DIR = MODULE / "audio"
PROOF_PATH = MODULE / "source" / "generated" / "road_p4_audio_board.png"
SAMPLE_RATE = 16000
SECONDS = 4.0
SAMPLES = int(SAMPLE_RATE * SECONDS)

# Frequencies are multiples of 1/SECONDS (0.25 Hz), so every sine completes a
# whole number of cycles and the loop point is continuous.
FAMILIES = {
    "hearthwood": {
        "name": "Hearthwood", "color": p0.MOSS,
        "tones": [(110.0, 0.22), (165.0, 0.16), (220.0, 0.14), (277.25, 0.08), (330.0, 0.06)],
        "lfo": (0.5, 0.12), "notes": [(0.9, 880.0, 0.18), (2.4, 990.0, 0.14), (3.1, 880.0, 0.12)],
    },
    "amberfall": {
        "name": "Amberfall", "color": p0.OCHRE,
        "tones": [(130.75, 0.22), (174.75, 0.16), (196.0, 0.13), (261.75, 0.10), (349.5, 0.05)],
        "lfo": (0.5, 0.20), "notes": [(0.6, 392.0, 0.22), (1.8, 523.25, 0.14), (3.0, 392.0, 0.18)],
    },
    "duskwood": {
        "name": "Duskwood", "color": p0.PLUM,
        "tones": [(73.5, 0.28), (110.0, 0.18), (146.75, 0.14), (174.75, 0.10), (220.0, 0.06)],
        "lfo": (0.25, 0.16), "notes": [(1.2, 293.75, 0.10), (2.8, 220.0, 0.12)],
    },
    "frostmere": {
        "name": "Frostmere", "color": p0.TEAL,
        "tones": [(261.75, 0.16), (392.0, 0.12), (523.25, 0.10), (659.25, 0.06), (783.75, 0.04)],
        "lfo": (0.5, 0.10), "notes": [(0.5, 1046.5, 0.18), (1.6, 1318.5, 0.09), (3.1, 1567.75, 0.10)],
    },
    "icehollow": {
        "name": "Icehollow", "color": p0.STONE,
        "tones": [(55.0, 0.26), (82.5, 0.18), (110.0, 0.12), (164.75, 0.07)],
        "lfo": (0.25, 0.22), "notes": [(0.8, 1320.0, 0.16), (2.0, 1760.0, 0.08), (3.2, 1320.0, 0.12)],
    },
    "weaver": {
        "name": "Weaver", "color": p0.BERRY,
        "tones": [(98.0, 0.22), (146.75, 0.17), (185.0, 0.12), (220.0, 0.10), (293.75, 0.05)],
        "lfo": (0.75, 0.22), "notes": [(0.4, 440.0, 0.10), (1.2, 440.0, 0.12), (2.0, 440.0, 0.10), (2.8, 440.0, 0.12), (3.6, 440.0, 0.10)],
    },
}


def samples_for(spec: dict) -> list[float]:
    data = [0.0] * SAMPLES
    lfo_rate, lfo_depth = spec["lfo"]
    # Periodic low-frequency bed: two integer-cycle LFO sine terms.
    for i in range(SAMPLES):
        t = i / SAMPLE_RATE
        bed = 1.0 - lfo_depth * (0.6 + 0.4 * math.sin(2 * math.pi * lfo_rate * t))
        value = 0.0
        for frequency, amplitude in spec["tones"]:
            value += amplitude * math.sin(2 * math.pi * frequency * t)
        data[i] += value * bed
    # Short interior notes with finite envelopes (zero at both ends).
    for (start, frequency, amplitude) in spec["notes"]:
        duration = 0.55
        first = int(start * SAMPLE_RATE)
        count = int(duration * SAMPLE_RATE)
        for n in range(count):
            index = first + n
            if index >= SAMPLES:
                break
            phase = n / count
            envelope = math.sin(math.pi * phase) ** 2
            data[index] += amplitude * envelope * math.sin(2 * math.pi * frequency * n / SAMPLE_RATE)
    return data


def to_pcm(samples: list[float]) -> bytes:
    peak = max(1e-9, max(abs(sample) for sample in samples))
    scale = 0.55 / peak
    pcm = bytearray()
    for sample in samples:
        value = max(-1.0, min(1.0, sample * scale))
        pcm += struct.pack("<h", int(round(value * 32767)))
    return bytes(pcm)


def write_wav(path: Path, pcm: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(SAMPLE_RATE)
        out.writeframes(pcm)


def render_audio_board(audio: list[tuple[str, str, bytes, tuple[int, int, int]]]) -> Image.Image:
    font_dir = Path("/usr/share/fonts/truetype/dejavu")
    f_title = p0._font(font_dir, "DejaVuSerif-Bold.ttf", 24)
    f_sub = p0._font(font_dir, "DejaVuSans.ttf", 11)
    f_name = p0._font(font_dir, "DejaVuSans-Bold.ttf", 13)
    f_small = p0._font(font_dir, "DejaVuSans.ttf", 9)
    width, height = 920, 600
    img = Image.new("RGBA", (width, height), p0.PARCHMENT + (255,))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, width - 1, 58], fill=p0.MOSS_DEEP)
    d.text((20, 10), "ROAD WE TOOK — P4 TERRAIN AMBIENCE", font=f_title, fill=p0.CREAM)
    d.text((22, 38), "Six original deterministic loops · mono 16-bit 16 kHz · 4 seconds · periodic beds + interior notes", font=f_sub, fill=p0.CREAM)
    for row, (key, name, pcm, color) in enumerate(audio):
        y = 78 + row * 78
        d.text((22, y + 4), name, font=f_name, fill=p0.INK)
        d.text((22, y + 23), f"amb_{key}.wav", font=f_small, fill=p0.PLUM)
        x0, x1 = 220, 880
        mid = y + 34
        d.rectangle([x0, mid - 22, x1, mid + 22], fill=p0.CREAM, outline=p0.INK, width=1)
        count = len(pcm) // 2
        for x in range(x0 + 1, x1):
            start = (x - x0) * count // (x1 - x0)
            end = (x - x0 + 1) * count // (x1 - x0)
            end = max(start + 1, end)
            peak = 0
            for index in range(start, min(end, count)):
                value = struct.unpack_from("<h", pcm, index * 2)[0]
                peak = max(peak, abs(value))
            bar = int(peak / 32767 * 20)
            if bar > 0:
                d.rectangle([x, mid - bar, x, mid + bar], fill=color)
        d.text((x0, y + 58), f"{count / SAMPLE_RATE:.1f}s · {len(pcm) // 1024} KiB", font=f_small, fill=p0.INK)
    d.text((22, height - 20), "Bank: road-art:terrain_ambience · six family clips · generated by generate_audio.py · no sampled or copied audio", font=f_small, fill=p0.INK)
    return img


def main():
    audio = []
    for key, spec in FAMILIES.items():
        pcm = to_pcm(samples_for(spec))
        path = AUDIO_DIR / f"amb_{key}.wav"
        write_wav(path, pcm)
        audio.append((key, spec["name"], pcm, spec["color"]))
        print(f"wrote {path.relative_to(MODULE.parent.parent)}  {len(pcm)} bytes")
    board = render_audio_board(audio)
    p0.save_png(board, PROOF_PATH)
    print(f"wrote {PROOF_PATH.relative_to(MODULE.parent.parent)}  {board.size}")


if __name__ == "__main__":
    main()
