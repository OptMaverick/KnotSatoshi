#!/usr/bin/env bash
set -euo pipefail

# Knot Satoshi Node Alpha bootstrap for Ubuntu 24.04 on Oracle Cloud.
# Safe to re-run: it reuses the repository and data directory when present.

EXPECTED_GENESIS="000046fcfb35de02387907de903eb9ec42ee519968eaf708e806023b5a29ca22"
DATADIR="${KNOT_DATADIR:-$HOME/.knot-alpha}"
REPO="${KNOT_REPO:-$HOME/KnotSatoshi}"
JOBS="${JOBS:-1}"

arch="$(uname -m)"
case "$arch" in
  aarch64|arm64|x86_64|amd64) ;;
  *) echo "Unsupported/unvalidated host architecture: $arch" >&2; exit 2 ;;
esac

echo "==> Installing build dependencies"
sudo apt-get update
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y \
  git \
  build-essential \
  cmake \
  python3 \
  libboost-dev \
  libevent-dev \
  libsqlite3-dev \
  pkgconf

if [[ ! -d "$REPO/.git" ]]; then
  echo "==> Cloning KnotSatoshi"
  git clone https://github.com/OptMaverick/KnotSatoshi.git "$REPO"
fi

cd "$REPO"
echo "==> Repository HEAD: $(git rev-parse --short HEAD)"

echo "==> Running Knot unit tests"
python3 -m unittest discover -s tests -v

SRC="$REPO/build/knot-satoshi-core"
if [[ ! -d "$SRC/.git" ]]; then
  echo "==> Preparing pinned Bitcoin Core v30.3 source"
  python3 knot_satoshi.py prepare --output "$SRC"
else
  echo "==> Existing prepared source found; verifying"
  python3 knot_satoshi.py verify --source "$SRC"
fi

echo "==> Building bitcoind + bitcoin-cli with JOBS=$JOBS"
JOBS="$JOBS" ./scripts/build_linux.sh "$SRC"

mkdir -p "$DATADIR"
cat > "$DATADIR/bitcoin.conf" <<'CONF'
chain=knottest
server=1
listen=1
discover=1
dnsseed=0
port=59444
rpcport=59443
rpcbind=127.0.0.1
rpcallowip=127.0.0.1
CONF

BITCOIND="$SRC/build/bin/bitcoind"
CLI="$SRC/build/bin/bitcoin-cli"

if ! "$CLI" -datadir="$DATADIR" getblockchaininfo >/dev/null 2>&1; then
  echo "==> Starting Knot Alpha"
  "$BITCOIND" -datadir="$DATADIR" -daemonwait
else
  echo "==> Knot Alpha is already responding"
fi

echo "==> Verifying chain identity"
chain="$("$CLI" -datadir="$DATADIR" getblockchaininfo | python3 -c 'import json,sys; print(json.load(sys.stdin)["chain"])')"
genesis="$("$CLI" -datadir="$DATADIR" getblockhash 0)"

if [[ "$chain" != "knottest" ]]; then
  echo "Unexpected chain: $chain" >&2
  exit 3
fi
if [[ "$genesis" != "$EXPECTED_GENESIS" ]]; then
  echo "Unexpected genesis: $genesis" >&2
  exit 4
fi

echo "KNOT_ALPHA_OK"
echo "chain=$chain"
echo "genesis=$genesis"
echo "p2p=59444/tcp"
echo "rpc=127.0.0.1:59443 only"
"$CLI" -datadir="$DATADIR" getnetworkinfo
