#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/knot_env.sh"
SRC="${1:-build/knot-satoshi-core}"

G1="$(knot_cli "$SRC" node1 "$KNOT_NODE1_RPC" getblockhash 0)"
G2="$(knot_cli "$SRC" node2 "$KNOT_NODE2_RPC" getblockhash 0)"
H1="$(knot_cli "$SRC" node1 "$KNOT_NODE1_RPC" getblockcount)"
H2="$(knot_cli "$SRC" node2 "$KNOT_NODE2_RPC" getblockcount)"
P1="$(knot_cli "$SRC" node1 "$KNOT_NODE1_RPC" getconnectioncount)"
P2="$(knot_cli "$SRC" node2 "$KNOT_NODE2_RPC" getconnectioncount)"

[[ "$G1" == "$KNOT_GENESIS" && "$G2" == "$KNOT_GENESIS" ]] || { echo "Genesis verification failed" >&2; exit 2; }
[[ "$H1" == "$H2" ]] || { echo "Height mismatch: node1=$H1 node2=$H2" >&2; exit 3; }
[[ "$P1" -ge 1 && "$P2" -ge 1 ]] || { echo "Peer connectivity failed: node1=$P1 node2=$P2" >&2; exit 4; }

knot_ensure_wallet "$SRC" node1 "$KNOT_NODE1_RPC" "$KNOT_TREASURY_WALLET"
ADDR="$(knot_cli "$SRC" node1 "$KNOT_NODE1_RPC" -rpcwallet="$KNOT_TREASURY_WALLET" getnewaddress "verify" bech32)"
[[ "$ADDR" == ${KNOT_HRP}1* ]] || { echo "Address HRP verification failed: $ADDR" >&2; exit 5; }

printf 'PASS genesis=%s height=%s peers=%s/%s address=%s\n' "$G1" "$H1" "$P1" "$P2" "$ADDR"
