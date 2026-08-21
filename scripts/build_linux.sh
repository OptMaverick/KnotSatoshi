#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/knot_env.sh"
SRC="${1:-$KNOT_REPO_ROOT/build/knot-satoshi-core}"
JOBS="${JOBS:-2}"

python3 "$KNOT_REPO_ROOT/knot_satoshi.py" verify --source "$SRC"

cmake -S "$SRC" -B "$SRC/build" \
  -DBUILD_GUI=OFF \
  -DENABLE_IPC=OFF \
  -DENABLE_WALLET=ON \
  -DBUILD_TESTS=ON
cmake --build "$SRC/build" --target bitcoind bitcoin-cli -j "$JOBS"

mkdir -p "$SRC/build/knot-bin"
ln -sfn ../bin/bitcoind "$SRC/build/knot-bin/knotsatoshid"
ln -sfn ../bin/bitcoin-cli "$SRC/build/knot-bin/knotsatoshi-cli"

"$SRC/build/bin/bitcoind" -version | head -n 2
printf 'Built Knot private-chain node aliases in %s/build/knot-bin\n' "$SRC"

if [[ "${KNOT_RUN_UPSTREAM_TESTS:-0}" == "1" ]]; then
  cmake --build "$SRC/build" -j "$JOBS"
  ctest --test-dir "$SRC/build" --output-on-failure
fi
