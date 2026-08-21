# Knot Satoshi v2.1 validation record

This page records the executable publication gate that passed before Knot Satoshi v2.1 was merged to `main`.

## Validated revision

- Pull request: `#2` — `Publish Knot Satoshi v2.1 validated package`
- Validated PR head: `afcfc623a2c93d1c973cf1876c3086fc3d0d11fe`
- Squash-merged to `main`: `d191c46651ec47c27826f4eb3312b5e68c14d068`
- Validation date: 2026-08-21

## GitHub Actions gates

### Knot bootstrap CI

- Workflow run: `32525218175`
- Run number: `10`
- Conclusion: **PASS**
- Job: `bootstrap-tests`
- Passed steps:
  - Python unit tests
  - repository secret-pattern audit
  - bootstrap doctor check
  - deterministic genesis generation

Run: https://github.com/OptMaverick/KnotSatoshi/actions/runs/32525218175

### Knot full lab integration

- Workflow run: `32525218196`
- Run number: `5`
- Conclusion: **PASS**
- Job: `build-and-e2e`
- Passed steps:
  - checkout repository
  - install Bitcoin Core build dependencies
  - run bootstrap tests
  - prepare pinned Bitcoin Core `v30.3` source
  - build the node and CLI
  - run the two-node wallet/mining/transfer/restart proof

Run: https://github.com/OptMaverick/KnotSatoshi/actions/runs/32525218196

## What the full lab proves

The passing integration job demonstrates that a fresh GitHub-hosted Ubuntu runner can bootstrap from this repository, fetch the pinned upstream source, apply the Knot patch set, compile the resulting node and CLI, start two isolated Knot regtest nodes, exercise local wallets and mining, transfer a transaction between the nodes, restart them, and confirm that chain state persists.

## What it does not prove

This validation does **not** make v2.1 a public mainnet or establish production security. It does not replace full upstream test-suite triage, reorg and mempool functional coverage, fuzzing, reproducible signed releases, public-network consensus design, or independent external review. Those remain explicit roadmap gates.
