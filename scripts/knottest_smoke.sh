#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CFG="${KNOT_CONFIG:-$ROOT/knot_satoshi_config.json}"
SRC="${1:-$ROOT/build/knot-satoshi-core}"
BIN="$SRC/build/bin"
DEV_DIR="${KNOT_DEVNET_DIR:-$ROOT/.knot-devnet}"

cfg() {
  python3 - "$CFG" "$1" <<'PY'
import json, sys
value=json.load(open(sys.argv[1], encoding='utf-8'))
for part in sys.argv[2].split('.'):
    value=value[part]
print(value)
PY
}

CHAIN="$(cfg public_devnet.chain_selector)"
N1_P2P="$(cfg public_devnet.default_p2p_port)"
N1_RPC="$(cfg public_devnet.default_rpc_port)"
N2_P2P="$(cfg public_devnet.local_node2_p2p_port)"
N2_RPC="$(cfg public_devnet.local_node2_rpc_port)"
HRP="$(cfg public_devnet.bech32_hrp)"
GENESIS="$(python3 "$ROOT/knot_satoshi.py" devnet-genesis | python3 -c 'import json,sys; print(json.load(sys.stdin)["block_hash"])')"

BITCOIND="$BIN/bitcoind"
CLI="$BIN/bitcoin-cli"
if [[ ! -x "$BITCOIND" || ! -x "$CLI" ]]; then
  echo "Missing built bitcoind/bitcoin-cli under $BIN" >&2
  exit 1
fi

rm -rf "$DEV_DIR"
mkdir -p "$DEV_DIR/node1" "$DEV_DIR/node2"

cli() {
  local node="$1" rpc="$2"
  shift 2
  "$CLI" -chain="$CHAIN" -datadir="$DEV_DIR/$node" -rpcport="$rpc" "$@"
}

wait_rpc() {
  local node="$1" rpc="$2"
  for _ in $(seq 1 160); do
    if cli "$node" "$rpc" getblockchaininfo >/dev/null 2>&1; then
      return 0
    fi
    sleep 0.25
  done
  echo "RPC did not become ready for $node" >&2
  return 1
}

stop_all() {
  cli node2 "$N2_RPC" stop >/dev/null 2>&1 || true
  cli node1 "$N1_RPC" stop >/dev/null 2>&1 || true
}
trap stop_all EXIT

COMMON=(
  -chain="$CHAIN"
  -server=1
  -listen=1
  -discover=0
  -dnsseed=0
  -rpcbind=127.0.0.1
  -rpcallowip=127.0.0.1
)

"$BITCOIND" "${COMMON[@]}" \
  -datadir="$DEV_DIR/node1" \
  -port="$N1_P2P" \
  -rpcport="$N1_RPC" \
  -daemonwait

"$BITCOIND" "${COMMON[@]}" \
  -datadir="$DEV_DIR/node2" \
  -port="$N2_P2P" \
  -rpcport="$N2_RPC" \
  -addnode="127.0.0.1:$N1_P2P" \
  -daemonwait

wait_rpc node1 "$N1_RPC"
wait_rpc node2 "$N2_RPC"

for spec in "node1:$N1_RPC" "node2:$N2_RPC"; do
  node="${spec%%:*}"
  rpc="${spec##*:}"
  chain="$(cli "$node" "$rpc" getblockchaininfo | python3 -c 'import json,sys; print(json.load(sys.stdin)["chain"])')"
  got_genesis="$(cli "$node" "$rpc" getblockhash 0 | tr -d '"[:space:]')"
  [[ "$chain" == "$CHAIN" ]] || { echo "$node selected $chain, expected $CHAIN" >&2; exit 1; }
  [[ "$got_genesis" == "$GENESIS" ]] || { echo "$node genesis mismatch" >&2; exit 1; }
done

for _ in $(seq 1 80); do
  connections="$(cli node1 "$N1_RPC" getnetworkinfo | python3 -c 'import json,sys; print(json.load(sys.stdin)["connections"])')"
  if [[ "$connections" -ge 1 ]]; then
    break
  fi
  sleep 0.25
done
[[ "${connections:-0}" -ge 1 ]] || { echo "knottest peers did not connect" >&2; exit 1; }

cli node1 "$N1_RPC" createwallet "knottest-ci" >/dev/null
ADDR="$(cli node1 "$N1_RPC" -rpcwallet=knottest-ci getnewaddress | tr -d '"[:space:]')"
[[ "$ADDR" == "$HRP"* ]] || { echo "unexpected devnet address prefix: $ADDR" >&2; exit 1; }

cli node1 "$N1_RPC" generatetoaddress 1 "$ADDR" 1000000 >/dev/null
N1_HEIGHT="$(cli node1 "$N1_RPC" getblockcount)"
for _ in $(seq 1 80); do
  N2_HEIGHT="$(cli node2 "$N2_RPC" getblockcount)"
  if [[ "$N2_HEIGHT" == "$N1_HEIGHT" ]]; then
    break
  fi
  sleep 0.25
done
[[ "$N2_HEIGHT" == "$N1_HEIGHT" ]] || { echo "knottest block propagation failed: node1=$N1_HEIGHT node2=$N2_HEIGHT" >&2; exit 1; }

printf 'Knot devnet smoke: PASS\n'
printf '  chain:   %s\n' "$CHAIN"
printf '  genesis: %s\n' "$GENESIS"
printf '  height:  %s\n' "$N1_HEIGHT"
printf '  address: %s...\n' "${ADDR:0:16}"
