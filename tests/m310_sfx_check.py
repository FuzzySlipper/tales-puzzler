#!/usr/bin/env python3
"""Validate M3.10 placeholder SFX, their replacement manifest, banks and cues."""
from __future__ import annotations

import json
import struct
import sys
import wave
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ART = ROOT / "modules" / "road-art"
COVER = ROOT / "modules" / "road-cover"


def load(path: Path):
    return json.loads(path.read_text())


def main() -> int:
    manifest = load(ART / "source" / "generated" / "sfx_replacement_manifest.json")
    clips = manifest.get("clips", [])
    if manifest.get("schema") != "road-m310-sfx-replacement-manifest-v1":
        print("m310 sfx check: unexpected manifest schema", file=sys.stderr)
        return 1
    if len(clips) != 19 or len({clip["asset"] for clip in clips}) != 19:
        print("m310 sfx check: expected 19 unique replaceable clips", file=sys.stderr)
        return 1
    if len([clip for clip in clips if clip.get("origin") == "M3.7 generate_weather.py"]) != 4:
        print("m310 sfx check: expected four existing weather clips in the manifest", file=sys.stderr)
        return 1
    disk_sfx = sorted(path.name for path in (ART / "audio").glob("sfx_*.wav"))
    manifest_sfx = sorted(Path(clip["file"]).name for clip in clips)
    if disk_sfx != manifest_sfx:
        print(f"m310 sfx check: SFX directory and manifest disagree: {sorted(set(disk_sfx) ^ set(manifest_sfx))}", file=sys.stderr)
        return 1
    assets = {entry["id"]: entry for entry in load(ART / "assets.json")}
    banks = {entry["id"]: entry for entry in load(ART / "audio.json")}
    for clip in clips:
        if clip.get("replaceable") is not True or clip.get("temporary") is not False:
            print(f"m310 sfx check: {clip['asset']} is not a non-temporary replaceable M4.4 cue", file=sys.stderr)
            return 1
        path = ART / clip["file"]
        if not path.exists():
            print(f"m310 sfx check: missing {clip['file']}", file=sys.stderr)
            return 1
        asset_id = clip["asset"].split(":", 1)[1]
        asset = assets.get(asset_id)
        if not asset or asset.get("media") != "audio" or asset.get("file") != clip["file"]:
            print(f"m310 sfx check: asset {clip['asset']} is not declared correctly", file=sys.stderr)
            return 1
        try:
            with wave.open(str(path), "rb") as wav:
                channels, width, rate, frames = wav.getnchannels(), wav.getsampwidth(), wav.getframerate(), wav.getnframes()
                pcm = wav.readframes(frames)
        except wave.Error as error:
            print(f"m310 sfx check: {clip['file']} is not a readable WAV: {error}", file=sys.stderr)
            return 1
        if (channels, width, rate) != (1, 2, 16000) or frames <= 0:
            print(f"m310 sfx check: {clip['file']} has an unexpected WAV format", file=sys.stderr)
            return 1
        duration = frames / rate
        if abs(duration - float(clip["seconds"])) > 0.04:
            print(f"m310 sfx check: {clip['file']} duration {duration:.3f}s disagrees with the manifest", file=sys.stderr)
            return 1
        samples = struct.unpack("<" + "h" * (len(pcm) // 2), pcm)
        if not samples or max(abs(sample) for sample in samples) < 1000:
            print(f"m310 sfx check: {clip['file']} is silent", file=sys.stderr)
            return 1
    expected_banks = {"terrain_ambience", "ui_sounds", "action_sounds", "object_sounds"}
    if not expected_banks.issubset(banks):
        print(f"m310 sfx check: missing sound banks {sorted(expected_banks - set(banks))}", file=sys.stderr)
        return 1
    clip_assets = {clip["asset"].split(":", 1)[1] for clip in clips}
    for bank_id in expected_banks:
        bank = banks[bank_id]
        if bank.get("type") != "sound_bank" or not bank.get("clips"):
            print(f"m310 sfx check: {bank_id} is not a populated sound bank", file=sys.stderr)
            return 1
        for clip_id in bank["clips"]:
            if clip_id not in assets or assets[clip_id].get("media") != "audio":
                print(f"m310 sfx check: bank {bank_id} references unknown audio clip {clip_id}", file=sys.stderr)
                return 1
    for bank_id, expected in (("ui_sounds", 7), ("action_sounds", 5), ("object_sounds", 3)):
        if len(banks[bank_id]["clips"]) != expected:
            print(f"m310 sfx check: bank {bank_id} should hold {expected} clips", file=sys.stderr)
            return 1
    ui_assets = set(banks["ui_sounds"]["clips"])
    required_skins = ["skin.json", "skin_board.json"]
    for name in required_skins:
        skin = load(ART / name)
        sounds = skin.get("sounds", {})
        required = {"click", "menu_open", "menu_close", "buy", "sell", "page_turn", "refuse"}
        if not required.issubset(sounds):
            print(f"m310 sfx check: {name} lacks UI sound cues {sorted(required - set(sounds))}", file=sys.stderr)
            return 1
        for slot, asset_id in sounds.items():
            if asset_id not in ui_assets:
                print(f"m310 sfx check: {name} {slot} points outside the UI sound bank", file=sys.stderr)
                return 1
    weather_cues = load(COVER / "weather_audio.json")
    weather_clips = {clip["asset"].split(":", 1)[1] for clip in clips if clip.get("origin") == "M3.7 generate_weather.py"}
    if len(weather_cues) != 4:
        print("m310 sfx check: expected four weather cues", file=sys.stderr)
        return 1
    for cue in weather_cues:
        if cue.get("type") != "sound_cue" or not cue.get("condition"):
            print("m310 sfx check: malformed weather cue", file=sys.stderr)
            return 1
        asset_id = cue["apply"].split(":", 1)[1]
        if asset_id not in weather_clips:
            print(f"m310 sfx check: weather cue {cue['id']} is not bound to a replaceable weather clip", file=sys.stderr)
            return 1
    action_cue = next((cue for cue in load(COVER / "audio_cues.json") if cue.get("defaults")), None)
    if not action_cue:
        print("m310 sfx check: no default action sound cue", file=sys.stderr)
        return 1
    for slot in ("footstep", "door", "equip", "unequip", "use"):
        if slot not in action_cue:
            print(f"m310 sfx check: default action cue lacks {slot}", file=sys.stderr)
            return 1
        sound_id = action_cue[slot].split(":", 1)[1]
        if sound_id not in assets and sound_id not in banks:
            print(f"m310 sfx check: default action cue {slot} points to unknown sound", file=sys.stderr)
            return 1
    object_cues = [cue for cue in load(COVER / "audio_cues.json") if cue.get("item")]
    if len(object_cues) != 2:
        print("m310 sfx check: expected two item-object sound cues", file=sys.stderr)
        return 1
    for cue in object_cues:
        for slot in ("equip", "unequip"):
            sound_id = cue[slot].split(":", 1)[1]
            if sound_id not in banks:
                print(f"m310 sfx check: object cue {cue['id']} is not bound to the object sound bank", file=sys.stderr)
                return 1
    # Placeholder audio must not be load-bearing for gameplay transcripts.
    for pattern in ("tests/*.script", "tests/golden/*.txt"):
        for path in ROOT.glob(pattern):
            text = path.read_text()
            for clip in clips:
                if clip["asset"] in text or clip["asset"].split(":", 1)[1] in text:
                    print(f"m310 sfx check: transcript or fixture {path.relative_to(ROOT)} depends on {clip['asset']}", file=sys.stderr)
                    return 1
    print("ok m310 sfx: 19 non-temporary replaceable M4.4 cues (15 UI/action/object + 4 weather), 4 sound banks, 7 UI cues, default action cue and 2 object cues")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
