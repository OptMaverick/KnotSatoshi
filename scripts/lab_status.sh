#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/knot_env.sh"
SRC="${1:-build/knot-satoshi-core}"
for node_rpc in "node1:$KNOT_NODE1_RPC" "node2:$KNOT_NODE2_RPC"; do
  node="${node_rpc%%:*}"; rpc="${node_rpc##*:}"
  echo "--- $node ---"
  knot_cli "$SRC" "$node" "$rpc" getblockchaininfo
  knot_cli "$SRC" "$node" "$rpc" getnetworkinfo
 done
