# Test matrix

| Gate | v2.1 status | Where |
|---|---|---|
| Bitcoin 2009 genesis reproduction | PASS locally | `tests/test_genesis.py` |
| Knot genesis deterministic + artifact match | PASS locally | `tests/test_genesis.py` |
| Network identity/magic/ports/key-prefix checks | PASS locally | `tests/test_config.py` |
| Fail-closed targeted patcher | PASS locally | `tests/test_patcher.py` |
| Static patched-tree identity audit | PASS on fixture | `verify_patched_tree()` |
| Shell syntax | PASS locally | `tests/test_scripts.py` |
| Repository secret-pattern audit | PASS locally | `scripts/repo_audit.py` |
| Exact upstream v30.3 tag/commit verification | implemented | `knotlib/upstream.py` |
| Real v30.3 compile | pending connected runner | `.github/workflows/lab-integration.yml` |
| Two-node P2P/genesis/height proof | pending connected runner | `scripts/lab_verify.sh` |
| Wallet mining + cross-node transfer | pending connected runner | `scripts/lab_transfer.sh` |
| Restart persistence | pending connected runner | `scripts/lab_e2e.sh` |
| Reorg functional case | not yet | roadmap |
| Full upstream suite triage | not yet | roadmap |
| External security review | not yet | audit checklist |
