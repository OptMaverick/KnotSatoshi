# Audit checklist before public value

## Completed for the validated private lab

- [x] Upstream release pinned to an expected GitHub release tag/commit prefix.
- [x] Global source string replacement removed.
- [x] Patcher fails closed when expected source anchors are absent.
- [x] Bitcoin genesis serializer independently reproduced in Python.
- [x] Private Knot genesis deterministic and stored as an artifact.
- [x] Private-chain P2P magic, ports and address/key namespaces separated from Bitcoin regtest.
- [x] Inherited Bitcoin-regtest AssumeUTXO snapshots disabled after genesis replacement.
- [x] No wallet secret required by bootstrap.
- [x] Secret-pattern repository audit added.
- [x] Pinned Bitcoin Core `v30.3` compiled successfully on a fresh GitHub-hosted Ubuntu runner.
- [x] Two-node wallet/mining/transfer/restart integration proof passed on GitHub Actions.

Original validation evidence: [`VALIDATION.md`](VALIDATION.md).

## Completed for Phase 3A resettable `knottest` devnet

- [x] Dedicated `ChainType::KNOTTEST` / `-chain=knottest` established instead of publishing a public network as `regtest`.
- [x] Separate deterministic devnet genesis stored in `knot_devnet_genesis.json`.
- [x] Dedicated devnet message magic, P2P/RPC ports and Base58/extended-key/Bech32 namespaces.
- [x] Bitcoin DNS/fixed seeds removed from the Knot devnet; no seed inheritance remains in the `knottest` parameter block.
- [x] Devnet AssumeUTXO table intentionally empty.
- [x] Devnet minimum chainwork and defaultAssumeValid intentionally empty.
- [x] Dedicated-chain patcher and static verifier fail closed on unexpected upstream source shape.
- [x] Real Bitcoin Core v30.3 compile with the `knottest` selector passed GitHub Actions.
- [x] Two `knottest` nodes connected in CI, generated a `tknot` address, mined a block and proved block propagation.
- [x] First-public-node firewall/deployment runbook added with RPC restricted to loopback.

The Phase 3A network is intentionally resettable and uses an easy/no-retarget development PoW policy. These completed items are engineering milestones, not approval for economic value.

## Required before durable public testnet/mainnet value

- [ ] Provision real public Node Alpha and Node Beta and prove internet P2P/block propagation between independently hosted machines.
- [ ] Full real-source consensus diff manually reviewed.
- [ ] Full upstream unit/functional suite run; every intentional failure documented or replaced.
- [ ] Knot-specific functional tests cover handshake, block propagation, mempool, wallet, reorg and restart/reindex.
- [ ] Address and extended-key encodings independently verified by a second implementation.
- [ ] Replace the temporary devnet PoW parameters with explicitly reviewed durable public-test difficulty rules.
- [ ] Public subsidy/halving policy explicitly chosen and reviewed.
- [ ] Soft-fork activation policy explicitly chosen.
- [ ] Stable public seed/bootstrap strategy established after multiple independently hosted peers exist.
- [ ] Checkpoints/AssumeUTXO/defaultAssumeValid/minimum chainwork remain Knot-specific or intentionally empty as the chain matures.
- [ ] Reproducible build and signed release process exists.
- [ ] Fuzzing/static analysis and dependency review performed.
- [ ] External security review complete.
- [ ] Economic rules, including any treasury/founder rule, are public and explicit.
