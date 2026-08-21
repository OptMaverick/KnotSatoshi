#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/knot_env.sh"
SRC="${1:-$KNOT_REPO_ROOT/build/knot-satoshi-core}"
python3 "$KNOT_REPO_ROOT/knot_satoshi.py" doctor
python3 -m unittest discover -s "$KNOT_REPO_ROOT/tests" -v
python3 "$KNOT_REPO_ROOT/knot_satoshi.py" prepare --output "$SRC"
"$KNOT_REPO_ROOT/scripts/build_linux.sh" "$SRC"
"$KNOT_REPO_ROOT/scripts/lab_e2e.sh" "$SRC"
