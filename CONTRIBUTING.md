# Contributing to Knot Satoshi

Knot Satoshi is currently a private-chain validation project built around a narrowly targeted Bitcoin Core `v30.3` bootstrap. Contributions are welcome, but consensus and network-identity changes require extra care because small changes can invalidate genesis, address encodings, chain assumptions or test evidence.

## Before changing code

1. Read `README.md`, `docs/ARCHITECTURE.md`, `docs/AUDIT.md` and `docs/TEST_MATRIX.md`.
2. Keep upstream changes narrowly scoped. Do not perform global `Bitcoin` string replacement or mass symbol renaming.
3. Do not commit seed phrases, private keys, WIFs, xprvs, wallet databases or generated lab datadirs.
4. Treat `knot_satoshi_config.json` as the canonical project/network configuration.
5. If changing genesis, message magic, ports, address prefixes, PoW parameters or upstream pinning, update the corresponding tests and documentation in the same pull request.

## Local checks

Run the fast gate before opening a pull request:

```bash
make doctor
make test
python3 scripts/repo_audit.py
python3 knot_satoshi.py genesis
```

For changes touching bootstrap, consensus/network identity, build scripts or the lab harness, also run the complete Linux proof when possible:

```bash
./scripts/prepare_build_e2e.sh
```

## Pull requests

A useful pull request should explain:

- what changed;
- why the change is necessary;
- whether it affects consensus, genesis, network identity, wallets or build reproducibility;
- which tests were run;
- what remains unverified.

Do not describe a private-lab change as mainnet-ready. Public testnet and mainnet are separate roadmap milestones.

## Security-sensitive changes

Changes to genesis construction, subsidy/difficulty rules, activation logic, address/key serialization, seed/bootstrap behavior, chainwork assumptions or wallet handling should be treated as security-sensitive. Keep them isolated, reviewable and covered by explicit tests.

See `SECURITY.md` for vulnerability-reporting guidance.
