#!/usr/bin/env bash
# Clone the committed repository to a temp directory and run the full gate there.
set -euo pipefail
src="${1:-.}"
src_abs="$(cd "$src" && pwd)"
if [[ -z "${TALES_CLI:-}" && -d "$src_abs/../rusty-tales" ]]; then
  export TALES_CLI="node tales.mjs tales"
  export TALES_SOURCE="$(cd "$src_abs/../rusty-tales" && pwd)"
fi
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
git clone --quiet --no-hardlinks "$src_abs" "$work/repo"
cd "$work/repo"
echo "clean clone: $(git rev-parse HEAD)"
bash scripts/check.sh
