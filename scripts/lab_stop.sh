#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/knot_env.sh"
SRC="${1:-build/knot-satoshi-core}"
knot_cli "$SRC" node1 "$KNOT_NODE1_RPC" stop >/dev/null 2>&1 || true
knot_cli "$SRC" node2 "$KNOT_NODE2_RPC" stop >/dev/null 2>&1 || true
