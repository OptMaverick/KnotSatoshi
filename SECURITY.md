# Security policy

Knot Satoshi v2.1 is experimental private-network software.

- Never commit a seed phrase, private key, WIF, xprv or wallet database.
- Do not paste live wallet secrets into issues, CI variables or pull requests.
- If a secret is accidentally committed, treat it as compromised and move funds; deleting Git history is not sufficient.
- The lab RPC interfaces are intended to bind only to loopback and use Bitcoin Core's local cookie authentication.
- Do not expose the private-regtest RPC ports to the public Internet.
- Do not use the v2.1 private-regtest configuration to custody assets with external monetary value.
- Run `python3 scripts/repo_audit.py` before publishing changes.

Security-sensitive changes to consensus, wallet handling, P2P identity or release signing require focused review before public testnet promotion.
