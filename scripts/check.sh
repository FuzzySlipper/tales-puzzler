#!/usr/bin/env bash
# Validate the three modules, build the workspace, and run the seeded golden transcripts.
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ -n "${TALES_CLI:-}" ]]; then
  read -r -a CLI <<<"$TALES_CLI"
elif [[ -d ../rusty-tales ]]; then
  CLI=(dotnet run --no-build --project ../rusty-tales/src/RustyTales.Cli --)
else
  CLI=(node tales.mjs tales)
fi

echo "== module validate =="
for module in road-rules road-art road-cover; do
  "${CLI[@]}" module validate "modules/$module" --modules modules >/dev/null
  echo "$module validates"
done

echo "== workspace build =="
"${CLI[@]}" workspace build . >/dev/null
echo "workspace builds"

echo "== seeded play transcripts =="
python3 tests/run_tests.py

echo "== mid-room save/load =="
python3 tests/save_load_check.py

echo "== generated forest =="
python3 tests/generator_check.py

echo "== terrain families and audio =="
python3 tests/terrain_check.py

echo "== weather and energy =="
python3 tests/weather_check.py

echo "== M3.8 content breadth ledger =="
python3 tests/m38_check.py

echo "== M3.8 formula evaluation =="
python3 tests/m38_formula_check.py

echo "== M3.8 3x3 content world =="
python3 tests/m38_world_check.py

echo "== M3.8 effects and secrets =="
python3 tests/m38_effect_check.py

echo "== M3.9 traits and literal contract =="
python3 tests/m39_check.py

echo "== M3.10 neighbour archetypes and progression =="
python3 tests/m310_check.py

echo "== M3.10.2 57-award NPC pool =="
python3 tests/m310_awards_check.py

echo "== M3.10.3 placeholder SFX and cues =="
python3 tests/m310_sfx_check.py

echo "== M4.1 extension example =="
python3 tests/example_spin_check.py

echo "== release packaging and clean installation =="
python3 tests/release_check.py

echo "== provenance audit =="
python3 tests/provenance_check.py

echo "== bespoke board UI =="
python3 tests/ui_check.py
