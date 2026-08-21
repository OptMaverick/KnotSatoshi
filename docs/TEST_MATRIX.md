# Test matrix

| Gate | v2.1 status | Where |
|---|---|---|
| Bitcoin 2009 genesis reproduction | PASS | `tests/test_genesis.py` |
| Knot genesis deterministic + artifact match | PASS | `tests/test_genesis.py` |
| Network identity/magic/ports/key-prefix checks | PASS | `tests/test_config.py` |
| Fail-closed targeted patcher | PASS | `tests/test_patcher.py` |
| Static patched-tree identity audit | PASS | `verify_patched_tree()` |
| Shell syntax | PASS | `tests/test_scripts.py` |
| Repository secret-pattern audit | PASS | `scripts/repo_audit.py` |
| Exact upstream v30.3 tag/commit verification | PASS in integration gate | `knotlib/upstream.py` |
| Real v30.3 compile | **PASS on GitHub Actions** | `.github/workflows/lab-integration.yml` |
| Two-node P2P/genesis/height proof | **PASS on GitHub Actions** | `scripts/lab_verify.sh` |
| Wallet mining + cross-node transfer | **PASS on GitHub Actions** | `scripts/lab_transfer.sh` |
| Restart persistence | **PASS on GitHub Actions** | `scripts/lab_e2e.sh` |
| Reorg functional case | not yet | roadmap |
| Mempool/propagation functional cases | not yet | roadmap |
| Full upstream suite triage | not yet | roadmap |
| Reproducible signed release | not yet | roadmap |
| External security review | not yet | audit checklist |

The v2.1 GitHub validation record, including the successful workflow run IDs and validated commit, is in [`VALIDATION.md`](VALIDATION.md).
