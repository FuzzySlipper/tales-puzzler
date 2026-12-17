#!/usr/bin/env python3
"""Generate simple deterministic placeholder SFX for M3.10.3.

Every clip is an original synthesis, not sampled or copied audio. They are
deliberately marked temporary/replaceable in sfx_replacement_manifest.json.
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

# id, seconds, purpose, bus, tones (frequency, amplitude, decay), noise amplitude, noise decay, noise seed
# Existing generated weather cues are also part of the replaceable cue set.
WEATHER_CLIPS = [
    ("sfx_weather_cold_snap", 0.9, "Weather cue: Cold Snap", "sfx"),
    ("sfx_weather_still_air", 0.9, "Weather cue: Still Air", "sfx"),
    ("sfx_weather_deep_snow", 0.9, "Weather cue: Deep Snow", "sfx"),
    ("sfx_weather_blizzard", 0.9, "Weather cue: Blizzard", "sfx"),
]

CLIPS = [
    ("sfx_ui_click", 0.08, "UI button click", "ui", [(880.0, 0.35, 18.0), (1320.0, 0.18, 24.0)], 0.05, 30.0, 101),
    ("sfx_ui_open", 0.18, "UI panel open", "ui", [(392.0, 0.22, 8.0), (587.33, 0.18, 7.0)], 0.02, 5.0, 102),
    ("sfx_ui_close", 0.16, "UI panel close", "ui", [(587.33, 0.2, 10.0), (392.0, 0.16, 12.0)], 0.02, 6.0, 103),
    ("sfx_ui_buy", 0.22, "UI purchase or award confirmation", "ui", [(659.25, 0.22, 9.0), (987.77, 0.18, 8.0), (1318.5, 0.1, 10.0)], 0.01, 5.0, 104),
    ("sfx_ui_sell", 0.20, "UI sale or trade confirmation", "ui", [(440.0, 0.2, 10.0), (329.63, 0.16, 12.0)], 0.02, 6.0, 105),
    ("sfx_ui_page", 0.14, "UI page turn", "ui", [(220.0, 0.08, 16.0)], 0.25, 14.0, 106),
    ("sfx_ui_refuse", 0.18, "UI refusal or invalid action", "ui", [(146.83, 0.35, 8.0), (155.56, 0.25, 9.0)], 0.04, 8.0, 107),
    ("sfx_action_step", 0.10, "Exploration footstep", "sfx", [(98.0, 0.32, 22.0)], 0.18, 24.0, 201),
    ("sfx_action_door", 0.30, "Door opening", "sfx", [(164.81, 0.2, 7.0), (220.0, 0.14, 8.0)], 0.08, 7.0, 202),
    ("sfx_action_equip", 0.16, "Item equipped", "sfx", [(523.25, 0.22, 12.0), (783.99, 0.12, 15.0)], 0.06, 12.0, 203),
    ("sfx_action_unequip", 0.15, "Item unequipped", "sfx", [(391.99, 0.18, 13.0), (293.66, 0.12, 15.0)], 0.04, 12.0, 204),
    ("sfx_action_use", 0.22, "Item or charm used", "sfx", [(440.0, 0.2, 9.0), (659.25, 0.16, 9.0)], 0.03, 7.0, 205),
    ("sfx_object_charm", 0.24, "Charm object interaction", "sfx", [(783.99, 0.2, 8.0), (1174.66, 0.14, 9.0), (1567.98, 0.08, 11.0)], 0.01, 4.0, 301),
    ("sfx_object_item", 0.18, "Keepsake object interaction", "sfx", [(196.0, 0.24, 12.0), (293.66, 0.12, 14.0)], 0.05, 10.0, 302),
    ("sfx_object_swap", 0.16, "Board object swap", "sfx", [(329.63, 0.16, 13.0), (493.88, 0.12, 14.0)], 0.04, 10.0, 303),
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
            "temporary": True,
            "replaceable": True,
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
            "temporary": True,
            "replaceable": True,
            "origin": "M3.7 generate_weather.py",
            "replacement_note": "Replace this WAV with any original licensed or generated clip of your choosing; keep the asset id and update the duration in this manifest.",
        })
    manifest = {
        "schema": "road-m310-sfx-replacement-manifest-v1",
        "note": "Temporary deterministic placeholder SFX. No sampled or copied audio; every clip is replaceable.",
        "generated_by": "modules/road-art/source/generated/generate_sfx_placeholders.py",
        "clips": entries,
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    print(f"wrote {MANIFEST.relative_to(MODULE.parent.parent)}")


if __name__ == "__main__":
    main()
