# Roadmap

## v2.1 — validated private-chain package

- [x] Pin current Bitcoin Core 30.x maintenance release (`v30.3`).
- [x] Verify expected upstream tag and commit prefix before patching.
- [x] Reject dirty upstream trees.
- [x] Target only known chain/RPC/branding locations.
- [x] Deterministically reproduce Bitcoin's 2009 genesis serializer before generating Knot genesis.
- [x] Give the private chain distinct genesis, message magic, ports, Base58, extended-key and Bech32 namespaces.
- [x] Disable invalid inherited Bitcoin-regtest AssumeUTXO snapshots.
- [x] Add two-node wallet/mining/transfer/restart E2E harness.
- [x] Add static post-patch verifier and repository secret audit.
- [x] Add GitHub Actions full compile/E2E workflow.
- [x] Execute the full v30.3 compile/E2E workflow on GitHub Actions and record the passing result.
- [ ] Triage full upstream unit/functional test deviations caused by the intentional new genesis/address namespaces.
- [ ] Add explicit reorg, mempool and block-propagation functional cases.
- [ ] Add reproducible release-build procedure and signed artifacts.

Validation evidence: [`VALIDATION.md`](VALIDATION.md).

## v3 — public testnet candidate

- Dedicated Knot chain selector/identity instead of relying on `-regtest`.
- New public-test genesis and difficulty policy.
- Public seed/bootstrap peer design with no Bitcoin seed inheritance.
- Explicit activation policy and chainwork assumptions.
- Reproducible builds and signed release process.
- Threat model, fuzzing and independent external review.

## Mainnet candidate

Mainnet is a separate milestone after a public testnet. No production-value, exchange-value or profit claim is made by v2.1.
