#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/knot_env.sh"
SRC="${1:-build/knot-satoshi-core}"
"$(dirname "$0")/lab_reset.sh" "$SRC"
"$(dirname "$0")/lab_start.sh" "$SRC"
"$(dirname "$0")/lab_verify.sh" "$SRC"
"$(dirname "$0")/lab_transfer.sh" 1 "$SRC"
"$(dirname "$0")/lab_verify.sh" "$SRC"
HEIGHT_BEFORE="$(knot_cli "$SRC" node1 "$KNOT_NODE1_RPC" getblockcount)"
"$(dirname "$0")/lab_stop.sh" "$SRC"
sleep 1
"$(dirname "$0")/lab_start.sh" "$SRC"
"$(dirname "$0")/lab_verify.sh" "$SRC"
HEIGHT_AFTER="$(knot_cli "$SRC" node1 "$KNOT_NODE1_RPC" getblockcount)"
[[ "$HEIGHT_AFTER" == "$HEIGHT_BEFORE" ]] || {
  echo "Restart unexpectedly changed height: before=$HEIGHT_BEFORE after=$HEIGHT_AFTER" >&2
  exit 6
}
"$(dirname "$0")/lab_stop.sh" "$SRC"
echo "Knot two-node wallet/mining/transfer/restart E2E: PASS"
