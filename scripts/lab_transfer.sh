#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/knot_env.sh"
AMOUNT="${1:-1}"
SRC="${2:-build/knot-satoshi-core}"
RECEIVER="knot-receiver-lab"
knot_ensure_wallet "$SRC" node1 "$KNOT_NODE1_RPC" "$KNOT_TREASURY_WALLET"
knot_ensure_wallet "$SRC" node2 "$KNOT_NODE2_RPC" "$RECEIVER"
DEST="$(knot_cli "$SRC" node2 "$KNOT_NODE2_RPC" -rpcwallet="$RECEIVER" getnewaddress "node2-receive" bech32)"
[[ "$DEST" == ${KNOT_HRP}1* ]] || { echo "Unexpected Knot address HRP: $DEST" >&2; exit 3; }
TXID="$(knot_cli "$SRC" node1 "$KNOT_NODE1_RPC" -rpcwallet="$KNOT_TREASURY_WALLET" sendtoaddress "$DEST" "$AMOUNT")"
MINE="$(knot_cli "$SRC" node1 "$KNOT_NODE1_RPC" -rpcwallet="$KNOT_TREASURY_WALLET" getnewaddress "confirm" bech32)"
knot_cli "$SRC" node1 "$KNOT_NODE1_RPC" -rpcwallet="$KNOT_TREASURY_WALLET" generatetoaddress 1 "$MINE" >/dev/null

confirmed=0
for _ in $(seq 1 120); do
  if info="$(knot_cli "$SRC" node2 "$KNOT_NODE2_RPC" -rpcwallet="$RECEIVER" gettransaction "$TXID" 2>/dev/null)"; then
    conf="$(printf '%s' "$info" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("confirmations",0))')"
    if [[ "$conf" -gt 0 ]]; then confirmed=1; break; fi
  fi
  sleep 0.25
done
[[ "$confirmed" == "1" ]] || { echo "Transfer did not confirm on node2" >&2; exit 4; }
printf 'TXID: %s\nNode2 address: %s\nNode2 wallet balance: %s KNOT-lab\n' \
  "$TXID" "$DEST" "$(knot_cli "$SRC" node2 "$KNOT_NODE2_RPC" -rpcwallet="$RECEIVER" getbalance)"
