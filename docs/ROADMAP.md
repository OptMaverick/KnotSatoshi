# Roadmap

## v2.1 — validated private-chain package

- [x] Pin Bitcoin Core `v30.3` and verify the expected tag/commit before patching.
- [x] Reject dirty/unexpected upstream trees and use narrowly targeted fail-closed patches.
- [x] Deterministically reproduce Bitcoin's 2009 genesis serializer before generating Knot genesis.
- [x] Give the private chain distinct genesis, message magic, ports and address/key namespaces.
- [x] Disable invalid inherited Bitcoin-regtest AssumeUTXO snapshots.
- [x] Add two-node wallet/mining/transfer/restart E2E harness.
- [x] Add static post-patch verifier and repository secret audit.
- [x] Compile the real pinned v30.3 source on GitHub Actions and pass the private two-node E2E proof.

Validation evidence: [`VALIDATION.md`](VALIDATION.md).

## v3.0-alpha — Phase 3A resettable public devnet

- [x] Add dedicated `ChainType::KNOTTEST` and `-chain=knottest` instead of exposing a public network as `regtest`.
- [x] Add a new deterministic devnet genesis and artifact.
- [x] Give `knottest` independent message magic, P2P/RPC ports, Base58, extended-key and Bech32 namespaces.
- [x] Remove inherited Bitcoin DNS/fixed seeds from the Knot devnet.
- [x] Keep minimum chainwork, defaultAssumeValid and AssumeUTXO empty for the new network.
- [x] Add fail-closed source patching and static verification for the dedicated chain selector.
- [x] Compile the dedicated selector against real Bitcoin Core v30.3 on GitHub Actions.
- [x] Launch two `knottest` nodes in CI, connect them, generate a `tknot` address, mine one block and prove block propagation.
- [x] Add a first-public-node deployment/firewall runbook.
- [ ] Provision Node Alpha on a stable public VPS and expose only `59444/tcp` P2P.
- [ ] Provision an independently hosted Node Beta and prove internet P2P/block propagation between hosts.
- [ ] Add restart/reindex/reorg and mempool propagation cases specifically for `knottest`.
- [ ] Decide whether to add DNS bootstrap records after multiple stable peers exist.

The Phase 3A PoW policy is intentionally easy/no-retarget and the network is resettable. It is a development network, not a durable economic testnet.

## v3 — durable public testnet candidate

- [ ] Replace the temporary devnet PoW policy with an explicitly reviewed public-test difficulty policy.
- [ ] Finalize subsidy/halving policy.
- [ ] Finalize soft-fork/activation policy.
- [ ] Establish stable public bootstrap peers and DNS-seed policy with no Bitcoin seed inheritance.
- [ ] Triage the full upstream unit/functional suite and document every intentional deviation.
- [ ] Add reorg, mempool, wallet, restart/reindex and block-propagation functional coverage.
- [ ] Independently verify address and extended-key encodings with a second implementation.
- [ ] Add reproducible builds and signed release artifacts.
- [ ] Perform threat modeling, fuzzing/static analysis and dependency review.
- [ ] Obtain independent external security review.

## Mainnet candidate

Mainnet is a separate milestone after a durable public testnet. No production-value, exchange-value or profit claim is made by the current private lab or resettable `knottest` devnet.
