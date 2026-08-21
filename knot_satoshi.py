#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

from knotlib.genesis import mine_genesis
from knotlib.patcher import (
    patch_client_branding,
    patch_regtest_chainparams,
    patch_regtest_rpc_port,
    verify_patched_tree,
    write_manifest,
)
from knotlib.upstream import clone_pinned, verify_checkout

ROOT = Path(__file__).resolve().parent
DEFAULT_CONFIG = ROOT / "knot_satoshi_config.json"


def load_config(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def cmd_genesis(args: argparse.Namespace) -> int:
    cfg = load_config(Path(args.config))
    result = mine_genesis(cfg, max_attempts=args.max_attempts)
    print(result.to_json())
    if args.output:
        Path(args.output).write_text(result.to_json() + "\n", encoding="utf-8")
    return 0


def cmd_prepare(args: argparse.Namespace) -> int:
    cfg = load_config(Path(args.config))
    output = Path(args.output).resolve()
    if args.existing:
        if not output.exists():
            raise RuntimeError(f"--existing requested but directory does not exist: {output}")
        upstream_head = verify_checkout(cfg, output, require_clean=True)
    else:
        upstream_head = clone_pinned(cfg, output)

    genesis = mine_genesis(cfg, max_attempts=args.max_attempts)
    changed: list[str] = []
    changed += patch_regtest_chainparams(output, cfg, genesis)
    changed += patch_regtest_rpc_port(output, cfg)
    changed += patch_client_branding(output, cfg)
    verified = verify_patched_tree(output, cfg, genesis)
    manifest = write_manifest(output, cfg, genesis, changed, upstream_head=upstream_head)

    print(f"Prepared Knot Satoshi private-regtest source: {output}")
    print(f"Upstream: {cfg['upstream']['tag']} @ {upstream_head}")
    print(f"Genesis: {genesis.block_hash}")
    print(f"Merkle:  {genesis.merkle_root}")
    print(f"Static verification: PASS ({len(set(verified))} source files checked)")
    print(f"Manifest: {manifest}")
    return 0


def cmd_verify(args: argparse.Namespace) -> int:
    cfg = load_config(Path(args.config))
    source = Path(args.source).resolve()
    genesis = mine_genesis(cfg)
    checked = verify_patched_tree(source, cfg, genesis)
    print("Knot patched-tree verification: PASS")
    for item in checked:
        print(f"  {item}")
    return 0


def cmd_doctor(args: argparse.Namespace) -> int:
    cfg = load_config(Path(args.config))
    print(f"Knot Satoshi v{cfg['project'].get('version', 'unknown')} doctor")
    print(f"Upstream pin: {cfg['upstream']['tag']} / {cfg['upstream']['expected_commit_prefix']}")
    for tool in ("python3", "git", "cmake", "c++"):
        print(f"{tool:8}: {shutil.which(tool) or 'MISSING'}")
    genesis = mine_genesis(cfg)
    print(f"genesis : {genesis.block_hash} ({genesis.attempts} attempt(s))")
    print(f"magic   : {cfg['network']['message_start_regtest_hex']}")
    print(f"bech32  : {cfg['network']['bech32_hrp_regtest']}")
    print("secrets : none required by this bootstrap")
    return 0


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Knot Satoshi v2.1 regtest-first bootstrap")
    p.add_argument("--config", default=str(DEFAULT_CONFIG))
    sub = p.add_subparsers(dest="command", required=True)

    doctor = sub.add_parser("doctor", help="check local prerequisites and deterministic genesis")
    doctor.set_defaults(func=cmd_doctor)

    genesis = sub.add_parser("genesis", help="mine/print the deterministic Knot genesis")
    genesis.add_argument("--max-attempts", type=int, default=10_000_000)
    genesis.add_argument("--output")
    genesis.set_defaults(func=cmd_genesis)

    prep = sub.add_parser("prepare", help="clone pinned Bitcoin Core and apply targeted Knot private-chain patches")
    prep.add_argument("--output", default="./build/knot-satoshi-core")
    prep.add_argument("--existing", action="store_true", help="patch an already-cloned, clean, verified upstream tree")
    prep.add_argument("--max-attempts", type=int, default=10_000_000)
    prep.set_defaults(func=cmd_prepare)

    verify = sub.add_parser("verify", help="statically verify an already-patched Knot source tree")
    verify.add_argument("--source", default="./build/knot-satoshi-core")
    verify.set_defaults(func=cmd_verify)
    return p.parse_args()


def main() -> int:
    try:
        args = parse_args()
        return args.func(args)
    except (OSError, RuntimeError, subprocess.CalledProcessError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
