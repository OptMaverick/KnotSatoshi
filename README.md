# Knot Satoshi v2.1

[![Knot bootstrap CI](https://github.com/OptMaverick/KnotSatoshi/actions/workflows/ci.yml/badge.svg)](https://github.com/OptMaverick/KnotSatoshi/actions/workflows/ci.yml)
[![Knot full lab integration](https://github.com/OptMaverick/KnotSatoshi/actions/workflows/lab-integration.yml/badge.svg)](https://github.com/OptMaverick/KnotSatoshi/actions/workflows/lab-integration.yml)

Knot Satoshi is a **regtest-first Bitcoin-derived chain bootstrap**. It proves the engineering path from a pinned Bitcoin Core release to a distinct Knot private chain with two validating nodes, local wallets, mining, transfers and restart persistence — **without putting private keys in GitHub**.

> **Validated:** on 2026-08-21, both GitHub Actions gates passed for PR #2. The full lab runner cloned the pinned Bitcoin Core source, compiled the node and CLI, launched two nodes, mined private-chain blocks, transferred funds between wallets, restarted both nodes and verified persisted chain state. See [`docs/VALIDATION.md`](docs/VALIDATION.md).

## What this is — and is not

**Knot Satoshi v2.1 is:**

- a reproducible private-chain validation lab;
- a narrowly patched Bitcoin Core `v30.3` bootstrap;
- a two-node integration harness with deterministic chain identity;
- a basis for a future dedicated Knot public testnet.

**Knot Satoshi v2.1 is not:**

- a public mainnet;
- an exchange-listed asset;
- a claim that running a node creates monetary profit;
- interchangeable with any future Solana/Jupiter token unless a bridge or redemption mechanism is explicitly designed and audited.

## Current upstream

- Bitcoin Core: `v30.3`
- Expected release commit prefix: `49faec4`
- Strategy: stay on the current 30.x maintenance branch for this validation milestone rather than combine a major-version migration with the chain fork.

The bootstrap fails closed if the pinned tag/commit or expected source layout does not match.

## Knot private-chain identity

- Genesis: `5b97f9c441bfa67d531609c66718af24421c05f816a2bd618ba5100adf6c56b6`
- Merkle root: `fe62077abe5e91309fde18160a5771474fba83da054cb4bbec1d8b80549c1229`
- Genesis message: `Knot Satoshi genesis: not your key, not your knot.`
- P2P magic: `97 ff d3 d1` (first four bytes of SHA256(`Knot Satoshi regtest v5`))
- Node 1 P2P/RPC: `49444` / `49443`
- Node 2 P2P/RPC: `49544` / `49543`
- Bech32 HRP: `rknot`
- Distinct Base58 and extended-key version bytes
- Bitcoin-regtest AssumeUTXO commitments removed because they are invalid after changing genesis

## Five-minute developer path

### 1. Clone

```bash
git clone https://github.com/OptMaverick/KnotSatoshi.git
cd KnotSatoshi
```

### 2. Install Debian/Ubuntu dependencies

These are the same build dependencies used by the passing GitHub Actions integration runner:

```bash
sudo apt-get update
sudo apt-get install -y \
  build-essential \
  cmake \
  python3 \
  libboost-dev \
  libevent-dev \
  libsqlite3-dev \
  pkgconf
```

### 3. Run the fast checks

```bash
make doctor
make test
python3 scripts/repo_audit.py
python3 knot_satoshi.py genesis
```

### 4. Prepare and build the pinned Bitcoin Core tree

```bash
make prepare
make verify
make build
```

Or run the complete local proof:

```bash
./scripts/prepare_build_e2e.sh
```

Internet access is required for the pinned upstream clone.

### 5. Exercise the two-node lab

```bash
make lab
./scripts/lab_transfer.sh 1 build/knot-satoshi-core
./scripts/lab_verify.sh build/knot-satoshi-core
make stop
```

For a destructive clean end-to-end proof:

```bash
make e2e
```

The E2E gate resets the lab datadirs, launches two nodes, validates the exact Knot genesis on both, creates the local treasury wallet, mines the initial private blocks, transfers 1 KNOT-lab to a wallet on node 2, verifies confirmation, restarts the nodes and verifies that chain height persists instead of being silently reminted.

## What v2.1 patches

Only narrowly scoped upstream areas are changed:

1. `src/kernel/chainparams.cpp`
   - private-chain message magic
   - P2P port
   - explicit lab subsidy/PoW knobs
   - Knot genesis
   - empty AssumeUTXO table
   - Base58, extended-key and Bech32 namespaces
2. `src/chainparamsbase.cpp`
   - RPC default port
3. `CMakeLists.txt`
   - minimal `CLIENT_NAME` / description branding

The bootstrap deliberately does **not** globally replace `Bitcoin` strings or mass-rename upstream symbols.

## GitHub CI

- `.github/workflows/ci.yml` runs the Python/bootstrap/genesis/unit and repository-audit checks.
- `.github/workflows/lab-integration.yml` installs the build dependencies, verifies the pinned upstream source, compiles the node and CLI, and runs the two-node wallet/mining/transfer/restart proof.
- Validation evidence for the v2.1 publication gate is recorded in [`docs/VALIDATION.md`](docs/VALIDATION.md).

## Wallet rule

GitHub receives **no seed phrase, private key, WIF, xprv or wallet database**. Wallets are created locally inside node datadirs. The included secret audit scans the repository for common private-key encodings.

## Current boundary

The connected GitHub compile/two-node E2E gate has now passed. v2.1 remains a **private-chain validation candidate**, not a public mainnet launcher.

The next engineering gates are full upstream suite triage, Knot-specific reorg/mempool/propagation cases, a dedicated public chain selector, public-testnet consensus policy, reproducible signed releases and external security review.

Start with:

- [`docs/VALIDATION.md`](docs/VALIDATION.md) — what actually passed on GitHub
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — system shape
- [`docs/TEST_MATRIX.md`](docs/TEST_MATRIX.md) — verified and pending gates
- [`docs/AUDIT.md`](docs/AUDIT.md) — security/public-value checklist
- [`docs/ROADMAP.md`](docs/ROADMAP.md) — path from private lab to public testnet
- [`RELEASE_NOTES_v2.1.md`](RELEASE_NOTES_v2.1.md) — current release notes

## GitHub-first publication state

This repository is the canonical public engineering reference for Knot Satoshi.

The current Jupiter/Solana launch state remains **paused**. A future Solana SPL token named KNOT would live on a different network from this Bitcoin-derived private-chain lab; no bridge, redemption or interchangeability exists unless it is explicitly implemented and audited. The handoff template is in `jupiter/project-handoff.json` and the boundary is documented in [`docs/JUPITER_HANDOFF.md`](docs/JUPITER_HANDOFF.md).

After a Jupiter launch, the official Solana mint address should be published here and in the handoff file so the canonical repository identifies the authentic mint.
