# Knot Satoshi public devnet deployment

This guide is for the **resettable `knottest` development network** introduced in Phase 3A. It is not mainnet, carries no production-value claim, and may be reset while the network design is still being validated.

## Current validated network identity

- Chain selector: `-chain=knottest`
- Data directory suffix: `knottest`
- Default P2P port: `59444/tcp`
- Default RPC port: `59443/tcp` — **loopback/private only; never expose this to the internet**
- Bech32 HRP: `tknot`
- Genesis: `000046fcfb35de02387907de903eb9ec42ee519968eaf708e806023b5a29ca22`
- DNS seeds: none yet
- Fixed seeds: none yet

The dedicated selector, real Bitcoin Core v30.3 compile, two-node connection, address generation, mining and block propagation have passed GitHub Actions. The first public VPS is therefore an infrastructure step, not a new consensus step.

## Recommended first host: Node Alpha

Use a clean Ubuntu 24.04 LTS VPS with:

- 2 vCPU
- 4 GiB RAM
- at least 80 GiB SSD
- one stable public IPv4 address
- SSH-key login

For the first devnet node, a smaller machine can work, but 4 GiB / 2 vCPU gives enough room to compile Bitcoin Core and run the node without making the initial operator experience unnecessarily tight.

## Firewall

Allow inbound:

- `22/tcp` — SSH, preferably restricted to the operator's source IP when practical
- `59444/tcp` — Knot devnet P2P, public

Do **not** allow public inbound access to:

- `59443/tcp` — Knot RPC

The node configuration below explicitly binds RPC to `127.0.0.1` as an additional safeguard.

## Build Node Alpha

SSH into the new Ubuntu server and run:

```bash
sudo apt-get update
sudo apt-get install -y \
  git \
  build-essential \
  cmake \
  python3 \
  libboost-dev \
  libevent-dev \
  libsqlite3-dev \
  pkgconf

git clone https://github.com/OptMaverick/KnotSatoshi.git
cd KnotSatoshi

python3 -m unittest discover -s tests -v
python3 knot_satoshi.py prepare --output build/knot-satoshi-core
./scripts/build_linux.sh build/knot-satoshi-core
```

The prepare command verifies the pinned Bitcoin Core v30.3 checkout before applying the Knot patches and fails closed if the expected upstream source layout changes.

## Create the node configuration

```bash
mkdir -p "$HOME/.knot-alpha"
cat > "$HOME/.knot-alpha/bitcoin.conf" <<'EOF'
chain=knottest
server=1
listen=1
discover=1
dnsseed=0
port=59444
rpcport=59443
rpcbind=127.0.0.1
rpcallowip=127.0.0.1
EOF
```

No wallet seed, private key or RPC password needs to be placed in GitHub.

## Start Node Alpha

From the `KnotSatoshi` repository directory:

```bash
build/knot-satoshi-core/build/bin/bitcoind \
  -datadir="$HOME/.knot-alpha" \
  -daemonwait
```

Verify it:

```bash
build/knot-satoshi-core/build/bin/bitcoin-cli \
  -datadir="$HOME/.knot-alpha" \
  getblockchaininfo

build/knot-satoshi-core/build/bin/bitcoin-cli \
  -datadir="$HOME/.knot-alpha" \
  getnetworkinfo
```

Expected chain name:

```text
knottest
```

Expected height-0 hash:

```bash
build/knot-satoshi-core/build/bin/bitcoin-cli \
  -datadir="$HOME/.knot-alpha" \
  getblockhash 0
```

Expected result:

```text
000046fcfb35de02387907de903eb9ec42ee519968eaf708e806023b5a29ca22
```

## Keep it running with systemd

After confirming the node works manually, install the provided service template:

```bash
sudo cp deploy/knottest/knotsatoshi-devnet.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now knotsatoshi-devnet
sudo systemctl status knotsatoshi-devnet
```

The service template assumes the repository is installed at `/opt/KnotSatoshi` and the node runs under a dedicated `knot` user. Follow the comments in that file before enabling it; do not copy it blindly if you built under your normal account.

## Add Node Beta later

Because Phase 3A deliberately has no DNS seeds, a second public node initially joins by explicitly connecting to Alpha:

```text
addnode=<ALPHA_PUBLIC_IP>:59444
```

Once two or more stable independently hosted peers have been proven, the project can add DNS bootstrap names and move toward a durable public testnet policy.

## Operator handoff checklist

Before reporting Node Alpha as live, record only public/non-secret information:

- public IPv4 address
- hosting region
- `getblockchaininfo` chain and height
- `getblockhash 0`
- `getnetworkinfo` version/subversion
- confirmation that `59444/tcp` is reachable publicly
- confirmation that `59443/tcp` is **not** reachable publicly

Never paste a seed phrase, wallet dump, WIF, xprv, RPC cookie, private SSH key or server root password into an issue, pull request or chat.

## Next milestone after Alpha

Phase 3B begins after at least one real public host is stable. The next gates are:

1. bring up a second independently hosted peer;
2. prove internet P2P and block propagation between hosts;
3. decide whether to add DNS bootstrap records;
4. add restart/reindex/reorg and mempool propagation tests on `knottest`;
5. replace the deliberately easy devnet PoW policy before any durable public testnet or value-bearing network is considered.
