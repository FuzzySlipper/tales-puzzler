#!/usr/bin/env python3
"""Verify save/load preserves carrying, turns, generated areas and script commands."""
from __future__ import annotations

import os
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def cli_command() -> list[str]:
    override = os.environ.get("TALES_CLI")
    if override:
        return shlex.split(override)
    sibling = ROOT.parent / "rusty-tales" / "src" / "RustyTales.Cli"
    if (ROOT.parent / "rusty-tales").is_dir():
        return ["dotnet", "run", "--no-build", "--project", str(sibling), "--"]
    return ["node", str(ROOT / "tales.mjs"), "tales"]


def run(base: list[str], script: Path, *extra: str) -> str:
    command = base + [
        "play",
        "--campaign",
        "modules/road-cover",
        "--modules",
        "modules",
        "--script",
        str(script),
        "--fail-on-refusal",
        *extra,
    ]
    result = subprocess.run(
        command,
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    if result.returncode != 0:
        print(result.stdout, file=sys.stderr)
        raise SystemExit(f"tales play exited {result.returncode} for {script.name}")
    return result.stdout.replace("\r\n", "\n")


def main() -> int:
    base = cli_command()
    with tempfile.TemporaryDirectory(prefix="road-save-") as scratch:
        work = Path(scratch)
        first = work / "first.script"
        second = work / "second.script"
        save = work / "mid.save.json"
        enter_forest = work / "enter-forest.script"
        resume_forest = work / "resume-forest.script"
        forest_save = work / "forest.save.json"
        career_prefix = ROOT / "tests" / "m3-year-rollover.script"
        resume_career = work / "resume-career.script"
        career_save = work / "career.save.json"
        enter_content = work / "enter-content.script"
        resume_content = work / "resume-content.script"
        content_save = work / "content.save.json"
        progression_script = ROOT / "tests" / "m310-npcs.script"
        resume_progression = work / "resume-progression.script"
        progression_save = work / "progression.save.json"
        award_first = work / "award-first.script"
        resume_award = work / "resume-award.script"
        award_save = work / "award.save.json"
        first.write_text("east\nlift\n")
        second.write_text("journal\nfling\njournal\n")
        enter_forest.write_text(
            "north\nnorth\nnorth\neast\neast\neast\nsouth\neast\neast\n"
        )
        resume_forest.write_text("west\nwest\nwest\nnorth\nshrine\njournal\n")
        resume_career.write_text("harvest-trial\nyear-end\njournal\n")
        enter_content.write_text("content-world\nlook\nsurvey\n")
        resume_content.write_text("look\nsurvey\n")

        run(base, first, "--save", str(save))
        resumed = run(base, second, "--load", str(save))
        entered = run(base, enter_forest, "--save", str(forest_save))
        forest_resumed = run(base, resume_forest, "--load", str(forest_save))
        run(base, career_prefix, "--save", str(career_save))
        career_resumed = run(base, resume_career, "--load", str(career_save))
        content_entered = run(base, enter_content, "--save", str(content_save))
        content_resumed = run(base, resume_content, "--load", str(content_save))
        resume_progression.write_text("neighbours Tansy\ntalk Tansy\n")
        run(base, progression_script, "--save", str(progression_save))
        progression_resumed = run(base, resume_progression, "--load", str(progression_save))
        award_first.write_text("npc-trial marlow 0\nclaim award_marlow_l1_wellside_welcome\n")
        resume_award.write_text("awards Marlow\n")
        run(base, award_first, "--save", str(award_save))
        award_resumed = run(base, resume_award, "--load", str(award_save))

    required = [
        "wanderlight 60/400, Cold Snap, Laden",
        "Status: Year=1 | Weather=Cold Snap | Reunited=0 | Turns=2",
        "Slid acorn_south from [6, 6] to [8, 6]",
        "Party: Wayfinder (Wayfinder 1, wanderlight 60/400, Cold Snap)",
        "Turns=3",
    ]
    missing = [line for line in required if line not in resumed]
    if missing:
        print("save/load check missing expected state:", file=sys.stderr)
        for line in missing:
            print(f"  {line}", file=sys.stderr)
        return 1
    forest_required = [
        "The party is in Deep Forest at [5, 4], facing north.",
        "The shrine warms your Wanderlight. A Hearth Charm settles into your pack",
        "Road We Took — Deep Forest [2, 3] facing north",
        "wanderlight 60/400, Cold Snap",
        "Status: Year=1 | Weather=Cold Snap | Reunited=0 | Turns=14 | Planted=0",
        "Hearth Shrines",
    ]
    missing = [line for line in forest_required if line not in entered + forest_resumed]
    if missing:
        print("forest save/load check missing expected state:", file=sys.stderr)
        for line in missing:
            print(f"  {line}", file=sys.stderr)
        return 1
    for forbidden in (
        "Two fallen branches are bound into a Wood Bundle.",
        "Two berry bushes are gathered into a Berry Basket.",
    ):
        if forbidden in entered:
            print(f"forest save/load check saw unexpected off-screen auto-craft on entry: {forbidden}", file=sys.stderr)
            return 1
    career_required = [
        "Year 2 in Hearthwood closes",
        "The year turns. Year 3 opens in Hearthwood Village.",
        "The weather turns to Still Air.",
        "Road We Took — Hearthwood Village [8, 4] facing west",
        "Status: Year=3 | Weather=Still Air | Reunited=0 | Turns=37 | Planted=0",
        "wanderlight 114/400, Still Air",
    ]
    missing = [line for line in career_required if line not in career_resumed]
    if missing:
        print("mid-career save/load check missing expected state:", file=sys.stderr)
        for line in missing:
            print(f"  {line}", file=sys.stderr)
        return 1
    content_required = [
        "Hearthwood Wide [4, 5], facing north",
        "Survey — road-cover:content_world_content_1:",
        "m38_dawn_pod 1",
        "m38_mist_bloom 4",
        "m38_rain_box 1",
        "m38_seed_case 1",
    ]
    missing = [line for line in content_required if line not in content_entered + content_resumed]
    if missing:
        print("3x3 content-world save/load check missing expected state:", file=sys.stderr)
        for line in missing:
            print(f"  {line}", file=sys.stderr)
        return 1
    progression_required = [
        "Level 9 (Hearthwood Legend) · bond 8/8 · gifts 2/3 · missions 3/3",
        "Presence levels 6-9: Cottage — kitchen (wayfinder_home) at [4, 1].",
        "Tansy tucks a small honey roll into your pack.",
    ]
    missing = [line for line in progression_required if line not in progression_resumed]
    if missing:
        print("neighbouring progression save/load check missing expected state:", file=sys.stderr)
        for line in missing:
            print(f"  {line}", file=sys.stderr)
        return 1
    award_required = [
        "[claimed] award_marlow_l1_wellside_welcome — Wellside Welcome (Hearthkeeper Marlow L1 · relationship)",
        "[available] award_marlow_l2_bundled_herbs — Bundled Herbs (Hearthkeeper Marlow L2 · resource)",
    ]
    missing = [line for line in award_required if line not in award_resumed]
    if missing:
        print("award-ledger save/load check missing expected state:", file=sys.stderr)
        for line in missing:
            print(f"  {line}", file=sys.stderr)
        return 1
    print("ok save/load preserves carrying, turns, generated areas, script commands, years, neighbour progression and awards")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
