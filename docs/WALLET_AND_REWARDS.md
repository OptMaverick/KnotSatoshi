# Wallets and rewards

## Private lab

Knot v2.1 uses Bitcoin Core's local descriptor-wallet machinery. The lab creates a wallet named `knot-treasury-lab` inside node 1's private datadir and a separate receiving wallet on node 2.

No wallet private key, seed phrase, WIF or xprv belongs in GitHub. The node's cookie-authenticated RPC interface is bound to loopback in the lab scripts.

## Mining

The lab retains easy no-retarget regtest Proof of Work and a 50-unit genesis/subsidy convention for engineering tests. Running a validating node alone does not earn rewards; rewards are created when blocks are mined to a locally generated address.

The genesis coinbase is not treated as a founder payout mechanism. v2.1 contains no automatic creator percentage, premine or hard-coded treasury address.

## Future public economics

A public Knot testnet/mainnet must explicitly choose subsidy schedule, halving interval, target spacing/difficulty behavior and any treasury policy. Those choices should be reviewed as consensus/economic rules rather than added implicitly to a GitHub wallet configuration.
