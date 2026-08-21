# Jupiter / Solana handoff

## Current state

The Jupiter launch is intentionally **paused** until the GitHub repository is published and the repository becomes the canonical engineering reference for Knot Satoshi.

## Important network boundary

The software in this repository describes a Bitcoin-derived Knot private-chain laboratory. A future token created through Jupiter on Solana would be an SPL token on a different network.

They are **not automatically the same asset** and are not automatically redeemable, bridged or interchangeable. Do not claim a bridge, backing, conversion ratio or redemption mechanism unless that mechanism is separately implemented, tested and documented.

## After the GitHub repository is live

1. Put the canonical GitHub URL into `jupiter/project-handoff.json`.
2. Finalize the Jupiter launch parameters separately from consensus parameters in `knot_satoshi_config.json`.
3. Launch only after the token name, symbol, supply, creator allocation/vesting, fees and anti-sniping settings are deliberately reviewed.
4. Immediately record the resulting Solana mint address in `jupiter/project-handoff.json` and in the README.
5. Publish the mint address from the canonical repository before promoting third-party links.
6. Never put a Solana keypair, recovery phrase or private key in this repository.

## What remains deliberately unset

The repository does not pre-authorize a Jupiter market-cap target, transaction fee, vesting percentage, vesting duration, anti-sniping setting, wallet address, treasury address or Solana mint address. Those are launch decisions, not source-code defaults.
