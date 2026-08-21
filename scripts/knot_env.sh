#!/usr/bin/env bash
set -euo pipefail

KNOT_REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
KNOT_CONFIG="${KNOT_CONFIG:-$KNOT_REPO_ROOT/knot_satoshi_config.json}"

_knot_cfg() {
  python3 - "$KNOT_CONFIG" "$1" <<'PY'
import json, sys
cfg=json.load(open(sys.argv[1], encoding='utf-8'))
value=cfg
for part in sys.argv[2].split('.'):
    value=value[part]
if isinstance(value, bool):
    print('1' if value else '0')
elif isinstance(value, list):
    print(' '.join(str(x) for x in value))
else:
    print(value)
PY
}

KNOT_NODE1_P2P="$(_knot_cfg lab.node1_p2p_port)"
KNOT_NODE1_RPC="$(_knot_cfg lab.node1_rpc_port)"
KNOT_NODE2_P2P="$(_knot_cfg lab.node2_p2p_port)"
KNOT_NODE2_RPC="$(_knot_cfg lab.node2_rpc_port)"
KNOT_TREASURY_WALLET="$(_knot_cfg lab.wallet_name)"
KNOT_HRP="$(_knot_cfg network.bech32_hrp_regtest)"
KNOT_GENESIS="$(python3 "$KNOT_REPO_ROOT/knot_satoshi.py" genesis | python3 -c 'import json,sys; print(json.load(sys.stdin)["block_hash"])')"
KNOT_LAB_DIR="${KNOT_LAB_DIR:-$KNOT_REPO_ROOT/.knot-lab}"

knot_bin_dir() {
  local src="$1"
  printf '%s/build/bin' "$src"
}

knot_cli() {
  local src="$1" node="$2" rpc="$3"
  shift 3
  "$(knot_bin_dir "$src")/bitcoin-cli" -regtest -datadir="$KNOT_LAB_DIR/$node" -rpcport="$rpc" "$@"
}

knot_wait_rpc() {
  local src="$1" node="$2" rpc="$3"
  for _ in $(seq 1 120); do
    if knot_cli "$src" "$node" "$rpc" getblockchaininfo >/dev/null 2>&1; then
      return 0
    fi
    sleep 0.25
  done
  echo "RPC did not become ready for $node" >&2
  return 1
}

knot_ensure_wallet() {
  local src="$1" node="$2" rpc="$3" wallet="$4"
  if knot_cli "$src" "$node" "$rpc" listwallets | grep -Fq "\"$wallet\""; then
    return 0
  fi
  if knot_cli "$src" "$node" "$rpc" loadwallet "$wallet" >/dev/null 2>&1; then
    return 0
  fi
  knot_cli "$src" "$node" "$rpc" createwallet "$wallet" >/dev/null
}
