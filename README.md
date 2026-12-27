# Knot Satoshi v3.0-alpha.1

[![Knot bootstrap CI](https://github.com/OptMaverick/KnotSatoshi/actions/workflows/ci.yml/badge.svg)](https://github.com/OptMaverick/KnotSatoshi/actions/workflows/ci.yml)
[![Knot full lab integration](https://github.com/OptMaverick/KnotSatoshi/actions/workflows/lab-integration.yml/badge.svg)](https://github.com/OptMaverick/KnotSatoshi/actions/workflows/lab-integration.yml)

Knot Satoshi is a **Bitcoin Core v30.3-derived chain engineering project** with two validated environments:

1. a reproducible private `regtest` lab for wallet/mining/transfer/restart testing; and
2. a dedicated, resettable `-chain=knottest` development network with its own genesis, P2P identity, ports and address namespaces.

> **Phase 3A validated:** a fresh GitHub-hosted Ubuntu runner prepared the pinned Bitcoin Core v30.3 source, applied the Knot patches, compiled the node/CLI, passed the original two-node private-chain E2E proof, then launched two dedicated `knottest` nodes, connected them, generated a `tknot` address, mined a devnet block and verified block propagation.

## Start here · No coding required

[Who gets paid when an AI buys a service?](docs/AI_PAYMENTS.md) Follow a sample purchase, try a spending limit on paper and see how we could test it in the private lab.

## Current boundary

`knottest` is an **internet-capable development network candidate**, not a durable public testnet or mainnet. It is intentionally resettable, currently has no DNS/fixed bootstrap seeds, and uses an easy no-retarget PoW policy for engineering validation. No production-value or profit claim is made.

A node does not create monetary profit merely by running. GitHub contains no seed phrase, private key, WIF, xprv or wallet database.

## Dedicated Knot devnet identity

- Selector: `-chain=knottest`
- Genesis: `000046fcfb35de02387907de903eb9ec42ee519968eaf708e806023b5a29ca22`
- P2P magic: `83 d6 3c 85` — first four bytes of SHA256(`Knot Satoshi public testnet v1`)
- Default P2P/RPC: `59444` / `59443`
- Bech32 HRP: `tknot`
- Dedicated Base58 and extended-key namespaces
- DNS seeds: none yet
- Fixed seeds: none yet
- AssumeUTXO: empty
- minimum chainwork: empty
- defaultAssumeValid: empty

The deterministic artifact is stored in [`knot_devnet_genesis.json`](knot_devnet_genesis.json).

## Existing private-lab identity

The original v2.1 engineering lab remains available and separately identified:

- Genesis: `5b97f9c441bfa67d531609c66718af24421c05f816a2bd618ba5100adf6c56b6`
- P2P magic: `97 ff d3 d1`
- Node 1 P2P/RPC: `49444` / `49443`
- Node 2 P2P/RPC: `49544` / `49543`
- Bech32 HRP: `rknot`

## Upstream

- Bitcoin Core: `v30.3`
- Expected release commit prefix: `49faec4`
- Bootstrap strategy: verify the pinned upstream checkout, reject dirty/unexpected trees, then apply narrowly targeted patches.

The bootstrap deliberately does **not** mass-replace `Bitcoin` strings or globally rename upstream symbols.

## Developer quickstart

### Clone

```bash
git clone https://github.com/OptMaverick/KnotSatoshi.git
cd KnotSatoshi
```

### Debian/Ubuntu dependencies

```bash
sudo apt-get update
sudo apt-get install -y \
  build-essential \
  cmake \
  python3 \
  git \
  libboost-dev \
  libevent-dev \
  libsqlite3-dev \
  pkgconf
```

### Fast validation

```bash
make doctor
make test
python3 scripts/repo_audit.py
python3 knot_satoshi.py genesis
python3 knot_satoshi.py devnet-genesis
```

### Prepare and compile

```bash
make prepare
make verify
make build
```

`make prepare` fetches the pinned upstream source and applies/verifies both the private-regtest and dedicated `knottest` patch sets.

### Re-run the dedicated devnet smoke

```bash
bash ./scripts/knottest_smoke.sh build/knot-satoshi-core
```

That smoke test launches two local `knottest` nodes, checks the exact genesis on both, establishes P2P connectivity, creates a `tknot` address, mines a block and verifies that the second node receives it.

### Re-run the original private E2E lab

```bash
make e2e
```

The private lab covers wallet creation, mining, cross-node transfer and restart persistence.

## First real public node

The software side of Phase 3A is complete; the remaining step is infrastructure. A public VPS can become **Node Alpha** by exposing only the Knot P2P port (`59444/tcp`) while keeping RPC (`59443/tcp`) bound to loopback/private access.

See [`docs/PUBLIC_DEVNET_DEPLOY.md`](docs/PUBLIC_DEVNET_DEPLOY.md) for the exact Ubuntu deployment and firewall runbook.

Because there are deliberately no DNS seeds yet, a later Node Beta initially connects explicitly to:

```text
<ALPHA_PUBLIC_IP>:59444
```

DNS bootstrap should be added only after stable independently hosted peers are proven.

## GitHub CI

- `.github/workflows/ci.yml` runs Python/bootstrap/genesis/unit and repository-secret-audit checks.
- `.github/workflows/lab-integration.yml` verifies pinned upstream source, compiles Bitcoin Core v30.3 with the Knot patches, runs the original private two-node E2E proof, and runs the dedicated `knottest` two-node block-propagation smoke.

## Security and economic boundary

Before any durable public testnet or value-bearing network, the project still requires broader upstream-suite triage, reorg/mempool/reindex coverage, final difficulty/subsidy/activation policy, reproducible signed releases, fuzzing/static analysis and independent external review.

Any future treasury/founder rule must be explicit public consensus/economic policy. No automatic founder reward is embedded in the current bootstrap.

Start with:

- [`docs/PUBLIC_DEVNET_DEPLOY.md`](docs/PUBLIC_DEVNET_DEPLOY.md) — first internet node runbook
- [`docs/VALIDATION.md`](docs/VALIDATION.md) — v2.1 validation record
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — architecture
- [`docs/TEST_MATRIX.md`](docs/TEST_MATRIX.md) — verified and pending gates
- [`docs/AUDIT.md`](docs/AUDIT.md) — security/public-value checklist
- [`docs/ROADMAP.md`](docs/ROADMAP.md) — next milestones
- [`CONTRIBUTING.md`](CONTRIBUTING.md) — contributor guardrails

## Jupiter/Solana boundary

The Jupiter/Solana launch remains **paused**. A future Solana SPL token named KNOT would live on a different network from this Bitcoin-derived chain; no bridge, redemption or interchangeability exists unless explicitly implemented and audited. See [`docs/JUPITER_HANDOFF.md`](docs/JUPITER_HANDOFF.md).
