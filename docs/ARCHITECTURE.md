# Knot Satoshi v2.1 architecture

## A. Bootstrap repository

This repository contains the Knot bootstrap, tests and orchestration scripts — not a vendored Bitcoin Core tree. A build begins from the pinned upstream tag and commit, then applies a small deterministic patch set.

## B. Private Knot chain

The first executable target deliberately uses Bitcoin Core's `regtest` selector as a private-chain laboratory. The resulting chain has its own genesis, message magic, P2P/RPC defaults and address/key namespaces while retaining Bitcoin Core's mature validation, wallet and RPC implementation.

Two separate processes use separate datadirs. Node 1 creates a local descriptor treasury wallet. Node 2 creates a separate receiving wallet. Neither wallet secret is embedded in this repository.

## C. Proof gates

The E2E proof requires all of the following:

1. both nodes report the configured Knot genesis at height 0;
2. both nodes establish at least one P2P connection;
3. both nodes reach the same height;
4. a locally-created address uses the `rknot` HRP;
5. node 1 mines spendable private-chain rewards;
6. node 2 receives and confirms a transfer;
7. after shutdown/restart the prior height remains unchanged.

## D. Why this is not mainnet yet

A public chain should not merely expose a renamed regtest network. Promotion requires a dedicated public chain identity, public difficulty/activation policy, seed/bootstrap design, release signing, reproducible builds, functional/fuzz coverage and independent security review.

Any founder/dev treasury or premine rule is intentionally absent. If later proposed, it must be explicit consensus code and public economic policy rather than a hidden payout address.
