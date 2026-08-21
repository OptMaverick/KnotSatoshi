#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/knot_env.sh"
SRC="${1:-build/knot-satoshi-core}"
BIN="$(knot_bin_dir "$SRC")"

[[ -x "$BIN/bitcoind" && -x "$BIN/bitcoin-cli" ]] || { echo "Build Knot first: ./scripts/build_linux.sh $SRC" >&2; exit 2; }
mkdir -p "$KNOT_LAB_DIR/node1" "$KNOT_LAB_DIR/node2"
chmod 700 "$KNOT_LAB_DIR" "$KNOT_LAB_DIR/node1" "$KNOT_LAB_DIR/node2"

start_node() {
  local node="$1" p2p="$2" rpc="$3" extra_connect="${4:-}"
  local args=(
    -regtest -daemonwait -datadir="$KNOT_LAB_DIR/$node"
    -port="$p2p" -rpcport="$rpc"
    -server=1 -listen=1 -discover=0 -dnsseed=0 -listenonion=0
    -rpcbind=127.0.0.1 -rpcallowip=127.0.0.1
    -fallbackfee=0.0001
  )
  [[ -n "$extra_connect" ]] && args+=("-connect=$extra_connect")
  "$BIN/bitcoind" "${args[@]}"
}

if ! knot_cli "$SRC" node1 "$KNOT_NODE1_RPC" getblockchaininfo >/dev/null 2>&1; then
  start_node node1 "$KNOT_NODE1_P2P" "$KNOT_NODE1_RPC"
fi
if ! knot_cli "$SRC" node2 "$KNOT_NODE2_RPC" getblockchaininfo >/dev/null 2>&1; then
  start_node node2 "$KNOT_NODE2_P2P" "$KNOT_NODE2_RPC" "127.0.0.1:$KNOT_NODE1_P2P"
fi

knot_wait_rpc "$SRC" node1 "$KNOT_NODE1_RPC"
knot_wait_rpc "$SRC" node2 "$KNOT_NODE2_RPC"

for node_rpc in "node1:$KNOT_NODE1_RPC" "node2:$KNOT_NODE2_RPC"; do
  node="${node_rpc%%:*}"; rpc="${node_rpc##*:}"
  got="$(knot_cli "$SRC" "$node" "$rpc" getblockhash 0)"
  [[ "$got" == "$KNOT_GENESIS" ]] || { echo "$node genesis mismatch: $got" >&2; exit 3; }
done

knot_ensure_wallet "$SRC" node1 "$KNOT_NODE1_RPC" "$KNOT_TREASURY_WALLET"
HEIGHT="$(knot_cli "$SRC" node1 "$KNOT_NODE1_RPC" getblockcount)"
if [[ "$HEIGHT" == "0" ]]; then
  ADDR="$(knot_cli "$SRC" node1 "$KNOT_NODE1_RPC" -rpcwallet="$KNOT_TREASURY_WALLET" getnewaddress "lab-mining" bech32)"
  [[ "$ADDR" == ${KNOT_HRP}1* ]] || { echo "Unexpected Knot address HRP: $ADDR" >&2; exit 4; }
  knot_cli "$SRC" node1 "$KNOT_NODE1_RPC" -rpcwallet="$KNOT_TREASURY_WALLET" generatetoaddress 101 "$ADDR" >/dev/null
fi

knot_cli "$SRC" node1 "$KNOT_NODE1_RPC" addnode "127.0.0.1:$KNOT_NODE2_P2P" onetry >/dev/null 2>&1 || true

H1="$(knot_cli "$SRC" node1 "$KNOT_NODE1_RPC" getblockcount)"
for _ in $(seq 1 120); do
  H2="$(knot_cli "$SRC" node2 "$KNOT_NODE2_RPC" getblockcount)"
  [[ "$H2" == "$H1" ]] && break
  sleep 0.25
done
H2="$(knot_cli "$SRC" node2 "$KNOT_NODE2_RPC" getblockcount)"
[[ "$H2" == "$H1" ]] || { echo "Node sync failed: node1=$H1 node2=$H2" >&2; exit 5; }

printf 'Knot lab started. Genesis %s\n' "$KNOT_GENESIS"
printf 'Node1: P2P %s RPC %s | Node2: P2P %s RPC %s | height %s\n' \
  "$KNOT_NODE1_P2P" "$KNOT_NODE1_RPC" "$KNOT_NODE2_P2P" "$KNOT_NODE2_RPC" "$H1"
