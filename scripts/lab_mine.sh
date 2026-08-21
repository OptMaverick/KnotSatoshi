#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/knot_env.sh"
COUNT="${1:-1}"
SRC="${2:-build/knot-satoshi-core}"
[[ "$COUNT" =~ ^[0-9]+$ && "$COUNT" -gt 0 ]] || { echo "COUNT must be a positive integer" >&2; exit 2; }
knot_ensure_wallet "$SRC" node1 "$KNOT_NODE1_RPC" "$KNOT_TREASURY_WALLET"
ADDR="$(knot_cli "$SRC" node1 "$KNOT_NODE1_RPC" -rpcwallet="$KNOT_TREASURY_WALLET" getnewaddress "lab-mining" bech32)"
[[ "$ADDR" == ${KNOT_HRP}1* ]] || { echo "Unexpected Knot address HRP: $ADDR" >&2; exit 3; }
knot_cli "$SRC" node1 "$KNOT_NODE1_RPC" -rpcwallet="$KNOT_TREASURY_WALLET" generatetoaddress "$COUNT" "$ADDR" >/dev/null
printf 'Mined %s block(s) to %s\n' "$COUNT" "$ADDR"
printf 'Treasury lab balance: %s KNOT-lab\n' "$(knot_cli "$SRC" node1 "$KNOT_NODE1_RPC" -rpcwallet="$KNOT_TREASURY_WALLET" getbalance)"
