# Test matrix

| Gate | Status | Where |
|---|---|---|
| Bitcoin 2009 genesis reproduction | PASS | `tests/test_genesis.py` |
| Private Knot genesis deterministic + artifact match | PASS | `tests/test_genesis.py` |
| Private network identity/magic/ports/key-prefix checks | PASS | `tests/test_config.py` |
| Private fail-closed targeted patcher | PASS | `tests/test_patcher.py` |
| Private static patched-tree identity audit | PASS | `verify_patched_tree()` |
| Devnet genesis deterministic + artifact match | PASS | `tests/test_genesis.py` / `knot_devnet_genesis.json` |
| Dedicated `knottest` identity/magic/ports/key-prefix checks | PASS | `tests/test_config.py` |
| Dedicated chain-selector fail-closed patcher | PASS | `tests/test_devnet_patcher.py` |
| Dedicated `knottest` static patched-tree audit | PASS | `verify_knottest_tree()` |
| Shell syntax under `scripts/` and `deploy/` | PASS | `tests/test_scripts.py` |
| Repository secret-pattern audit | PASS | `scripts/repo_audit.py` |
| Exact upstream v30.3 tag/commit verification | PASS in integration gate | `knotlib/upstream.py` |
| Real v30.3 compile with private + devnet patches | **PASS on GitHub Actions** | `.github/workflows/lab-integration.yml` |
| Private two-node P2P/genesis/height proof | **PASS on GitHub Actions** | `scripts/lab_verify.sh` |
| Private wallet mining + cross-node transfer | **PASS on GitHub Actions** | `scripts/lab_transfer.sh` |
| Private restart persistence | **PASS on GitHub Actions** | `scripts/lab_e2e.sh` |
| Dedicated `-chain=knottest` accepted by built node/CLI | **PASS on GitHub Actions** | `scripts/knottest_smoke.sh` |
| `knottest` exact genesis on two nodes | **PASS on GitHub Actions** | `scripts/knottest_smoke.sh` |
| `tknot` address generation | **PASS on GitHub Actions** | `scripts/knottest_smoke.sh` |
| `knottest` two-node P2P connection | **PASS on GitHub Actions** | `scripts/knottest_smoke.sh` |
| `knottest` mined-block propagation | **PASS on GitHub Actions** | `scripts/knottest_smoke.sh` |
| Public-VPS internet P2P | waiting for Node Alpha/Beta | `docs/PUBLIC_DEVNET_DEPLOY.md` |
| Devnet restart/reindex case | not yet | roadmap |
| Devnet reorg case | not yet | roadmap |
| Devnet mempool/transaction propagation case | not yet | roadmap |
| Full upstream suite triage | not yet | roadmap |
| Reproducible signed release | not yet | roadmap |
| External security review | not yet | audit checklist |

The original v2.1 GitHub validation record is in [`VALIDATION.md`](VALIDATION.md). Phase 3A added the dedicated `knottest` compile and two-node block-propagation gate to the same full integration workflow before the Phase 3A code was merged.

Pull requests touching `deploy/` trigger full lab integration. The shell syntax test checks `.sh` files recursively with `bash -n`, without running them. Neither check replaces live-host deployment validation.
