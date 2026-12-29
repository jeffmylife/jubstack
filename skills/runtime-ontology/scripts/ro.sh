#!/usr/bin/env bash
# Run the runtime-ontology CLI from the caller's working directory.
# Lookup order: PATH, then $RUNTIME_ONTOLOGY_REPO (default: a checkout next to this repo).
set -euo pipefail

if command -v runtime-ontology >/dev/null 2>&1; then
  exec runtime-ontology "$@"
fi

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
repo="${RUNTIME_ONTOLOGY_REPO:-$(cd "$script_dir/../../../.." && pwd -P)/runtime-ontology}"
if [[ -x "$repo/.venv/bin/runtime-ontology" ]]; then
  exec "$repo/.venv/bin/runtime-ontology" "$@"
fi

cat >&2 <<EOF
ERROR: runtime-ontology not found on PATH or at $repo/.venv/bin/runtime-ontology
Install it:       uv tool install git+https://github.com/jeffmylife/runtime-ontology
Or use a clone:   run 'uv sync' in it, then export RUNTIME_ONTOLOGY_REPO=/path/to/runtime-ontology
EOF
exit 127
