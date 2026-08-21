# Audit checklist before public value

## Completed for v2.1 private lab

- [x] Upstream release pinned to a signed GitHub release tag/commit prefix.
- [x] Global source string replacement removed.
- [x] Patcher fails closed when expected source anchors are absent.
- [x] Bitcoin genesis serializer independently reproduced in Python.
- [x] Knot genesis deterministic and stored as an artifact.
- [x] Private-chain P2P magic, ports and address/key namespaces separated from Bitcoin regtest.
- [x] Inherited Bitcoin-regtest AssumeUTXO snapshots disabled after genesis replacement.
- [x] No wallet secret required by bootstrap.
- [x] Secret-pattern repository audit added.
- [x] Two-node compile/E2E GitHub workflow added.
- [x] Pinned Bitcoin Core `v30.3` compiled successfully on a fresh GitHub-hosted Ubuntu runner.
- [x] Two-node wallet/mining/transfer/restart integration proof passed on GitHub Actions.

Validation evidence: [`VALIDATION.md`](VALIDATION.md).

## Required before public testnet/mainnet value

- [ ] Full real-source consensus diff manually reviewed after v30.3 integration build.
- [ ] Full upstream unit/functional suite run; every intentional failure documented or replaced.
- [ ] Knot-specific functional tests cover handshake, block propagation, mempool, wallet, reorg and restart/reindex.
- [ ] Address and extended-key encodings independently verified by a second implementation.
- [ ] Dedicated public chain type/selector established; do not publish a value-bearing chain as `regtest`.
- [ ] No Bitcoin DNS/fixed seeds remain in the intended public network.
- [ ] Public difficulty/subsidy/halving policy explicitly chosen and reviewed.
- [ ] Soft-fork activation policy explicitly chosen.
- [ ] Checkpoints/AssumeUTXO/defaultAssumeValid/minimum chainwork are Knot-specific or intentionally empty.
- [ ] Reproducible build and signed release process exists.
- [ ] Fuzzing/static analysis and dependency review performed.
- [ ] External security review complete.
- [ ] Economic rules, including any treasury/founder rule, are public and explicit.
