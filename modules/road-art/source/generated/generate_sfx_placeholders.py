#!/usr/bin/env python3
"""Generate the M4.4 deterministic SFX cue set.

Every clip is original synthesis, not sampled or copied audio. The M4.4 pass
replaces the M3.10.3 placeholder pass and keeps every clip replaceable through
sfx_replacement_manifest.json.
"""
from __future__ import annotations

import json
import math
import random
import struct
import wave
from pathlib import Path

MODULE = Path(__file__).resolve().parents[2]
AUDIO = MODULE / "audio"
MANIFEST = MODULE / "source" / "generated" / "sfx_replacement_manifest.json"
SAMPLE_RATE = 16000

# Existing generated weather cues are also part of the replaceable cue set.
WEATHER_CLIPS = [
    ("sfx_weather_cold_snap", 0.9, "Weather cue: Cold Snap", "sfx"),
    ("sfx_weather_still_air", 0.9, "Weather cue: Still Air", "sfx"),
    ("sfx_weather_deep_snow", 0.9, "Weather cue: Deep Snow", "sfx"),
    ("sfx_weather_blizzard", 0.9, "Weather cue: Blizzard", "sfx"),
]

# id, seconds, purpose, bus, tones (frequency, amplitude, decay), noise amplitude, noise decay, noise seed
CLIPS = [
    ("sfx_ui_click", 0.10, "UI button click", "ui", [(880.0, 0.36, 16.0), (1320.0, 0.2, 22.0), (1760.0, 0.08, 28.0)], 0.05, 28.0, 101),
    ("sfx_ui_open", 0.24, "UI panel open", "ui", [(392.0, 0.24, 6.0), (587.33, 0.2, 6.0), (783.99, 0.1, 8.0)], 0.02, 4.0, 102),
    ("sfx_ui_close", 0.22, "UI panel close", "ui", [(587.33, 0.22, 8.0), (392.0, 0.18, 9.0), (293.66, 0.08, 11.0)], 0.02, 5.0, 103),
    ("sfx_ui_buy", 0.30, "UI purchase or award confirmation", "ui", [(659.25, 0.24, 7.0), (987.77, 0.2, 7.0), (1318.5, 0.12, 9.0), (1975.5, 0.05, 12.0)], 0.01, 4.0, 104),
    ("sfx_ui_sell", 0.28, "UI sale or trade confirmation", "ui", [(440.0, 0.22, 8.0), (329.63, 0.18, 9.0), (659.25, 0.08, 11.0)], 0.02, 5.0, 105),
    ("sfx_ui_page", 0.18, "UI page turn", "ui", [(220.0, 0.1, 14.0), (330.0, 0.05, 18.0)], 0.28, 12.0, 106),
    ("sfx_ui_refuse", 0.22, "UI refusal or invalid action", "ui", [(146.83, 0.36, 7.0), (155.56, 0.26, 8.0), (196.0, 0.08, 10.0)], 0.04, 7.0, 107),
    ("sfx_action_step", 0.14, "Exploration footstep", "sfx", [(98.0, 0.34, 20.0), (146.83, 0.12, 24.0)], 0.2, 22.0, 201),
    ("sfx_action_door", 0.40, "Door opening", "sfx", [(164.81, 0.22, 6.0), (220.0, 0.16, 7.0), (329.63, 0.06, 9.0)], 0.08, 6.0, 202),
    ("sfx_action_equip", 0.22, "Item equipped", "sfx", [(523.25, 0.24, 10.0), (783.99, 0.14, 12.0), (1046.5, 0.06, 14.0)], 0.06, 10.0, 203),
    ("sfx_action_unequip", 0.20, "Item unequipped", "sfx", [(391.99, 0.2, 11.0), (293.66, 0.14, 13.0), (196.0, 0.06, 15.0)], 0.04, 10.0, 204),
    ("sfx_action_use", 0.28, "Item or charm used", "sfx", [(440.0, 0.22, 8.0), (659.25, 0.18, 8.0), (880.0, 0.08, 10.0)], 0.03, 6.0, 205),
    ("sfx_object_charm", 0.32, "Charm object interaction", "sfx", [(783.99, 0.22, 7.0), (1174.66, 0.16, 8.0), (1567.98, 0.1, 10.0), (2349.3, 0.05, 13.0)], 0.01, 4.0, 301),
    ("sfx_object_item", 0.24, "Keepsake object interaction", "sfx", [(196.0, 0.26, 10.0), (293.66, 0.14, 12.0), (392.0, 0.06, 14.0)], 0.05, 9.0, 302),
    ("sfx_object_swap", 0.20, "Board object swap", "sfx", [(329.63, 0.18, 11.0), (493.88, 0.14, 12.0), (659.25, 0.06, 14.0)], 0.04, 9.0, 303),
]


def synth(seconds: float, tones, noise_amp: float, noise_decay: float, seed: int) -> bytes:
    count = int(SAMPLE_RATE * seconds)
    samples = [0.0] * count
    for frequency, amp, decay in tones:
        for i in range(count):
            t = i / SAMPLE_RATE
            env = min(1.0, t / 0.008) * math.exp(-decay * t)
            samples[i] += amp * env * math.sin(2 * math.pi * frequency * t)
    if noise_amp > 0:
        rng = random.Random(seed)
        band = 0.0
        for i in range(count):
            t = i / SAMPLE_RATE
            band = band * 0.86 + (rng.random() * 2.0 - 1.0) * 0.14
            env = min(1.0, t / 0.01) * math.exp(-noise_decay * t)
            samples[i] += noise_amp * env * band
    peak = max(1e-9, max(abs(s) for s in samples))
    pcm = bytearray()
    for s in samples:
        v = max(-1.0, min(1.0, s / peak * 0.5))
        pcm += struct.pack("<h", int(round(v * 32767)))
    return bytes(pcm)


def write_wav(path: Path, pcm: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(SAMPLE_RATE)
        out.writeframes(pcm)


def main() -> None:
    entries = []
    for asset_id, seconds, purpose, bus, tones, noise_amp, noise_decay, seed in CLIPS:
        filename = f"{asset_id}.wav"
        write_wav(AUDIO / filename, synth(seconds, tones, noise_amp, noise_decay, seed))
        entries.append({
            "asset": "road-art:" + asset_id,
            "file": "audio/" + filename,
            "purpose": purpose,
            "bus": bus,
            "seconds": seconds,
            "temporary": False,
            "replaceable": True,
            "status": "M4.4 original generated cue",
            "replacement_note": "Replace this WAV with any original licensed or generated clip of your choosing; keep the asset id and update the duration in this manifest.",
        })
        print(f"wrote audio/{filename}")
    for asset_id, seconds, purpose, bus in WEATHER_CLIPS:
        entries.append({
            "asset": "road-art:" + asset_id,
            "file": "audio/" + asset_id + ".wav",
            "purpose": purpose,
            "bus": bus,
            "seconds": seconds,
            "temporary": False,
            "replaceable": True,
            "status": "M4.4 refreshed original cue",
            "origin": "M3.7 generate_weather.py",
            "replacement_note": "Replace this WAV with any original licensed or generated clip of your choosing; keep the asset id and update the duration in this manifest.",
        })
    manifest = {
        "schema": "road-m310-sfx-replacement-manifest-v1",
        "note": "M4.4 original generated cue set. No sampled or copied audio; every clip remains replaceable through this manifest.",
        "generated_by": "modules/road-art/source/generated/generate_sfx_placeholders.py",
        "clips": entries,
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    print(f"wrote {MANIFEST.relative_to(MODULE.parent.parent)}")


if __name__ == "__main__":
    main()
