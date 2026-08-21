# Knot Satoshi v2.1 release notes

## Upstream maintenance update

- Pin moved from Bitcoin Core `v30.2` (`4d7d5f6`) to `v30.3` (`49faec4`).
- v30.3 incorporates validation, wallet, PSBT, build and chainstate fixes from the current 30.x maintenance release.

## Consensus/network hardening

- Regtest/private-chain magic changed to deterministically-derived `97 ff d3 d1`.
- Subsidy-halving interval, PoW spacing and no-retarget policy are now explicit patch inputs rather than silent inherited assumptions.
- Added distinct extended public/private key version bytes in addition to existing Base58 and Bech32 separation.
- Static verifier rejects retained Bitcoin-regtest genesis, port or Bech32 identity.
- Bitcoin-regtest AssumeUTXO snapshots remain disabled after genesis replacement.

## Upstream safety

- Pinned checkout verification now requires both the expected commit prefix and the expected tag at HEAD.
- Dirty upstream checkouts are rejected before patching.
- Patcher remains targeted and fail-closed when the expected v30.x source shape changes.
- Minimal client branding is applied without broad source renaming.

## Lab reliability

- Shell configuration is read from the canonical JSON config instead of duplicated hard-coded constants.
- Node startup uses `-daemonwait`, RPC readiness checks, loopback RPC binding and explicit genesis verification.
- Existing wallets are loaded instead of incorrectly recreated.
- Restart no longer mines another automatic 101 blocks.
- Transfer confirmation is verified through the receiving wallet, avoiding a dependency on `txindex`.
- Added `lab_verify.sh`, `lab_reset.sh` and a destructive `lab_e2e.sh` proof including restart persistence.

## CI and security

- Added full GitHub Actions integration build/E2E workflow.
- Added repository secret audit.
- Local bootstrap test count increased to 13.
- GitHub bootstrap CI passed on workflow run `32525218175`.
- GitHub full lab integration passed on workflow run `32525218196`, including a real pinned Bitcoin Core `v30.3` clone, node/CLI compile and two-node wallet/mining/transfer/restart proof.

## Status

The executable v2.1 GitHub publication gate is complete. The validated PR head was `afcfc623a2c93d1c973cf1876c3086fc3d0d11fe`, later squash-merged to `main` as `d191c46651ec47c27826f4eb3312b5e68c14d068`.

v2.1 remains a private-chain validation package, not a public mainnet release. Full upstream test-suite triage, expanded Knot functional coverage, dedicated public-network consensus design, reproducible signed releases and independent external review remain future gates.

See [`docs/VALIDATION.md`](docs/VALIDATION.md) for the recorded workflow evidence.
