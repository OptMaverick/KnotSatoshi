# Knot Satoshi v2.0 release notes

Date: 2026-08-20

This release upgrades the June 30 bootstrap prototype into a regtest-first engineering package aimed at proving a distinct Knot chain end to end before public-value deployment.

## Verified in-package

- Seven Python unit tests pass.
- Bitcoin's original 2009 genesis merkle root and block hash are reproduced byte-for-byte by the new genesis serializer.
- Knot private genesis is deterministic from the JSON configuration.
- The v30.x targeted patcher changes only the intended regtest chain-parameter and RPC-port locations in its fixture test.
- The patcher clears Bitcoin regtest AssumeUTXO snapshot commitments when changing genesis.
- No seed phrase/private key/xprv is required or stored by the bootstrap.
- All included shell scripts pass `bash -n` syntax validation.

## Knot private genesis in this release

- Hash: `5b97f9c441bfa67d531609c66718af24421c05f816a2bd618ba5100adf6c56b6`
- Merkle root: `fe62077abe5e91309fde18160a5771474fba83da054cb4bbec1d8b80549c1229`
- Time: `1787268600`
- Bits: `207fffff`
- Nonce: `0`
- Message: `Knot Satoshi genesis: not your key, not your knot.`

## Upstream target

- Bitcoin Core tag: `v30.2`
- Expected release commit prefix: `4d7d5f6`

The actual upstream clone/compile was not performed in the packaging runtime because that container cannot resolve GitHub. The package therefore remains a tested bootstrap artifact, not a claim that a compiled Knot binary has already been produced here.

## Next proof gate

On a networked Linux machine: run `prepare`, build, start the two-node lab, verify both nodes share the Knot genesis/height, mine to the local treasury lab wallet, transfer to the second node's wallet, restart/reindex, and record the full upstream commit plus functional-test results.
