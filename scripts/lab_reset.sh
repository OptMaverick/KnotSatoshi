#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/knot_env.sh"
SRC="${1:-build/knot-satoshi-core}"
"$(dirname "$0")/lab_stop.sh" "$SRC" || true
case "$KNOT_LAB_DIR" in
  */.knot-lab) rm -rf -- "$KNOT_LAB_DIR" ;;
  *) echo "Refusing to delete unexpected KNOT_LAB_DIR: $KNOT_LAB_DIR" >&2; exit 2 ;;
esac
printf 'Reset %s\n' "$KNOT_LAB_DIR"
