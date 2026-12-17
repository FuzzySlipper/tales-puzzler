#!/usr/bin/env bash
# Clone the committed repository to a temp directory and run the full gate there.
set -euo pipefail
src="${1:-.}"
src_abs="$(cd "$src" && pwd)"
if [[ -z "${TALES_CLI:-}" && -d "$src_abs/../rusty-tales" ]]; then
  # Use the sibling Rusty Tales CLI for a fast local clone check. Without a
  # sibling, check.sh falls back to `node tales.mjs tales`, which syncs the
  # upstream pair recorded in tales.json.
  export TALES_CLI="dotnet run --no-build --project $(cd "$src_abs/../rusty-tales" && pwd)/src/RustyTales.Cli --"
fi
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
git clone --quiet --no-hardlinks "$src_abs" "$work/repo"
cd "$work/repo"
echo "clean clone: $(git rev-parse HEAD)"
bash scripts/check.sh
