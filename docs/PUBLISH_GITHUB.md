# GitHub publication checklist

Knot Satoshi should establish its public engineering reference before any token launch.

## Before publishing

1. Run the local validation gate:
   ```bash
   make doctor
   make test
   python3 scripts/repo_audit.py
   python3 knot_satoshi.py genesis
   ```
2. Confirm `BUILD_PROOF_LOCAL.json` still reflects the latest validated core package.
3. Confirm no wallet database, seed phrase, private key, WIF, xprv, `.env`, signing key or live API token is present.
4. Review `SECURITY.md`, `docs/AUDIT.md` and `docs/WALLET_AND_REWARDS.md`.
5. Publish the repository from the contents of this directory. Do not commit local build outputs or node datadirs.

## First GitHub run

After the repository exists:

1. Let `Knot bootstrap CI` run on the first push.
2. Manually run `Knot full lab integration` from GitHub Actions.
3. Do not describe the private regtest chain as mainnet or production-ready unless the public-network audit gates are completed.
4. Record the repository URL in `jupiter/project-handoff.json`.

## Recommended repository description

> Knot Satoshi — regtest-first Bitcoin-derived chain bootstrap with deterministic genesis, isolated network identity, two-node validation tooling and fail-closed upstream patching.

## Repository topics

Suggested topics: `bitcoin-core`, `blockchain`, `regtest`, `proof-of-work`, `python`, `cryptocurrency`, `distributed-systems`, `knot-satoshi`.
