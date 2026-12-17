#!/usr/bin/env bash
# Build the local 1.0.0 release: three .rpak containers, one merged index and SHA256SUMS.
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ -n "${TALES_CLI:-}" ]]; then
  read -r -a CLI <<<"${TALES_CLI}"
elif [[ -d ../rusty-tales ]]; then
  CLI=(dotnet run --no-build --project ../rusty-tales/src/RustyTales.Cli --)
else
  CLI=(node tales.mjs tales)
fi

out="${1:-exports/release}"
mkdir -p "$out"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

python3 - <<'PY'
import json, sys
from pathlib import Path
root = Path('.')
for mid in ('road-rules', 'road-art', 'road-cover'):
    manifest = json.loads((root / 'modules' / mid / 'module.json').read_text())
    if manifest.get('version') != '1.0.0':
        sys.exit(f'release: {mid} is {manifest.get("version")}, expected 1.0.0')
cover = json.loads((root / 'modules' / 'road-cover' / 'module.json').read_text())
ranges = {entry['id']: entry['version'] for entry in cover.get('requires', [])}
if ranges != {'road-rules': '^1.0.0', 'road-art': '^1.0.0'}:
    sys.exit(f'release: unexpected road-cover dependency ranges {ranges}')
print('release versions: road-rules 1.0.0, road-art 1.0.0, road-cover 1.0.0 (requires ^1.0.0)')
PY

for module in road-rules road-art road-cover; do
  mkdir -p "$tmp/$module"
  "${CLI[@]}" module release "modules/$module" --output "$tmp/$module" --modules modules >/dev/null
done

python3 - "$tmp" "$out" <<'PY'
import hashlib, json, shutil, sys
from pathlib import Path
scratch = Path(sys.argv[1])
out = Path(sys.argv[2])
modules = []
for mid in ('road-rules', 'road-art', 'road-cover'):
    index = json.loads((scratch / mid / 'module-index.json').read_text())
    modules.extend(index['modules'])
    for package in (scratch / mid).glob('*.rpak'):
        shutil.copy2(package, out / package.name)
(out / 'module-index.json').write_text(json.dumps({'modules': modules}, indent=2, ensure_ascii=False) + '\n')
lines = []
for module in modules:
    package = out / module['file']
    lines.append(f"{hashlib.sha256(package.read_bytes()).hexdigest()}  {package.name}")
(out / 'SHA256SUMS').write_text('\n'.join(lines) + '\n')
print('release packages:')
for module in modules:
    print(f"  {module['file']}  identity {module['identity']}")
PY
ls -lh "$out"/*.rpak "$out/module-index.json" "$out/SHA256SUMS"
