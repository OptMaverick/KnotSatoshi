# Upgrade from the June 30, 2026 prototype

The June 30 package proved the bootstrap concept but used broad source-tree string replacement. v2.0 removed that mechanism; v2.1 hardens the same regtest-first design into an executable integration gate.

The current migration path is:

1. pin Bitcoin Core `v30.3` and verify its release tag/commit before patching;
2. reject dirty or unexpectedly-shaped upstream trees;
3. generate the deterministic Knot private genesis;
4. patch only explicit regtest consensus/network/RPC/branding locations;
5. separate P2P magic, ports, Base58, extended-key and Bech32 namespaces;
6. disable inherited Bitcoin-regtest AssumeUTXO commitments;
7. compile and prove two-node sync, local wallet mining, cross-node transfer and restart persistence;
8. keep every wallet secret outside source control;
9. treat public testnet/mainnet as separate audited milestones.

The Knot genesis hash remains unchanged from v2.0. The private P2P magic changes in v2.1 because no public/live Knot network had been launched from v2.0. Existing local v2.0 lab datadirs should be reset before using v2.1.
