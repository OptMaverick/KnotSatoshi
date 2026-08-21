# Knot Satoshi v2.1

Knot Satoshi is a **regtest-first Bitcoin-derived chain bootstrap**. It is designed to prove the engineering path from a pinned Bitcoin Core release to a distinct Knot private chain with two validating nodes, local wallets, mining, transfers and restart persistence — **without putting private keys in GitHub**.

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

## What v2.1 patches

Only narrowly-scoped upstream areas are changed:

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

## Fast validation

```bash
make doctor
make test
python3 scripts/repo_audit.py
python3 knot_satoshi.py genesis
```

## Prepare and build on Debian/Ubuntu

Install the normal upstream headless wallet build dependencies, then:

```bash
make prepare
make verify
make build
```

Or run the entire local proof in one command:

```bash
./scripts/prepare_build_e2e.sh
```

That command needs internet access for the pinned upstream clone.

## Two-node proof

After building:

```bash
make lab
./scripts/lab_transfer.sh 1 build/knot-satoshi-core
./scripts/lab_verify.sh build/knot-satoshi-core
make stop
```

For a destructive clean end-to-end test:

```bash
make e2e
```

The E2E gate resets the lab datadirs, launches two nodes, validates the exact Knot genesis on both, creates the local treasury wallet, mines the initial private blocks, transfers 1 KNOT-lab to a wallet on node 2, verifies confirmation, restarts the nodes and verifies that the chain height persists instead of being silently reminted.

## GitHub CI

- `ci.yml`: Python/bootstrap/genesis/unit checks on normal pushes and PRs.
- `lab-integration.yml`: compiles the pinned Bitcoin Core source and runs the two-node end-to-end proof. It can be launched manually and also runs on PRs that touch consensus/bootstrap/lab files.

## Wallet rule

GitHub receives **no seed phrase, private key, WIF, xprv or wallet database**. Wallets are created locally inside node datadirs. The included secret audit scans the repository for common private-key encodings.

A node by itself does not create monetary profit. In the lab, mined KNOT are private test-chain units. Any future public economic policy, exchange listing, treasury/founder rule or mainnet value is a separate design and review step.

## Current boundary

v2.1 is a stronger **private-chain validation candidate**, not a public mainnet launcher. The package now contains the machinery to prove compilation and node behavior on a networked Linux/GitHub runner, but this ChatGPT execution container cannot resolve GitHub to perform the upstream clone itself. The included GitHub integration workflow is the next executable gate.

See `docs/AUDIT.md`, `docs/TEST_MATRIX.md`, `docs/ROADMAP.md`, and `RELEASE_NOTES_v2.1.md`.


## GitHub-first publication state

This package is prepared for **GitHub publication before any Jupiter launch**. The repository is intended to become the canonical public engineering reference for Knot Satoshi. See `docs/PUBLISH_GITHUB.md` for the publication gate.

The current Jupiter/Solana launch state is deliberately **paused**. A future Solana SPL token named KNOT would live on a different network from this Bitcoin-derived private-chain lab; no bridge, redemption or interchangeability exists unless it is explicitly implemented and audited. The handoff template is in `jupiter/project-handoff.json` and the boundary is documented in `docs/JUPITER_HANDOFF.md`.

After a Jupiter launch, publish the official Solana mint address here and in the handoff file so the canonical repository identifies the authentic mint.
