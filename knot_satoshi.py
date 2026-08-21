#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

from knotlib.devnet import patch_knottest_network, verify_knottest_tree, write_devnet_manifest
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


def devnet_genesis_config(cfg: dict) -> dict:
    return {"genesis": cfg["public_devnet"]["genesis"]}


def cmd_genesis(args: argparse.Namespace) -> int:
    cfg = load_config(Path(args.config))
    result = mine_genesis(cfg, max_attempts=args.max_attempts)
    print(result.to_json())
    if args.output:
        Path(args.output).write_text(result.to_json() + "\n", encoding="utf-8")
    return 0


def cmd_devnet_genesis(args: argparse.Namespace) -> int:
    cfg = load_config(Path(args.config))
    result = mine_genesis(devnet_genesis_config(cfg), max_attempts=args.max_attempts)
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

    regtest_genesis = mine_genesis(cfg, max_attempts=args.max_attempts)
    devnet_genesis = mine_genesis(devnet_genesis_config(cfg), max_attempts=args.max_attempts)

    private_changed: list[str] = []
    private_changed += patch_regtest_chainparams(output, cfg, regtest_genesis)
    private_changed += patch_regtest_rpc_port(output, cfg)
    private_changed += patch_client_branding(output, cfg)
    devnet_changed = patch_knottest_network(output, cfg, devnet_genesis)

    private_verified = verify_patched_tree(output, cfg, regtest_genesis)
    devnet_verified = verify_knottest_tree(output, cfg, devnet_genesis)

    private_manifest = write_manifest(
        output,
        cfg,
        regtest_genesis,
        private_changed,
        upstream_head=upstream_head,
    )
    devnet_manifest = write_devnet_manifest(
        output,
        cfg,
        devnet_genesis,
        devnet_changed,
        upstream_head=upstream_head,
    )

    print(f"Prepared Knot Satoshi source tree: {output}")
    print(f"Upstream: {cfg['upstream']['tag']} @ {upstream_head}")
    print(f"Private-regtest genesis: {regtest_genesis.block_hash}")
    print(f"Knot devnet genesis:     {devnet_genesis.block_hash}")
    print(f"Private verification: PASS ({len(set(private_verified))} source files checked)")
    print(f"Devnet verification:  PASS ({len(set(devnet_verified))} source files checked)")
    print(f"Private manifest: {private_manifest}")
    print(f"Devnet manifest:  {devnet_manifest}")
    return 0


def cmd_verify(args: argparse.Namespace) -> int:
    cfg = load_config(Path(args.config))
    source = Path(args.source).resolve()
    regtest_genesis = mine_genesis(cfg)
    devnet_genesis = mine_genesis(devnet_genesis_config(cfg))
    private_checked = verify_patched_tree(source, cfg, regtest_genesis)
    devnet_checked = verify_knottest_tree(source, cfg, devnet_genesis)
    print("Knot patched-tree verification: PASS")
    print("  private-regtest:")
    for item in private_checked:
        print(f"    {item}")
    print("  knottest devnet:")
    for item in devnet_checked:
        print(f"    {item}")
    return 0


def cmd_doctor(args: argparse.Namespace) -> int:
    cfg = load_config(Path(args.config))
    print(f"Knot Satoshi v{cfg['project'].get('version', 'unknown')} doctor")
    print(f"Upstream pin: {cfg['upstream']['tag']} / {cfg['upstream']['expected_commit_prefix']}")
    for tool in ("python3", "git", "cmake", "c++"):
        print(f"{tool:8}: {shutil.which(tool) or 'MISSING'}")

    regtest_genesis = mine_genesis(cfg)
    devnet_genesis = mine_genesis(devnet_genesis_config(cfg))
    dev = cfg["public_devnet"]

    print(f"regtest genesis : {regtest_genesis.block_hash} ({regtest_genesis.attempts} attempt(s))")
    print(f"regtest magic   : {cfg['network']['message_start_regtest_hex']}")
    print(f"regtest bech32  : {cfg['network']['bech32_hrp_regtest']}")
    print(f"devnet selector : -chain={dev['chain_selector']}")
    print(f"devnet genesis  : {devnet_genesis.block_hash} ({devnet_genesis.attempts} attempt(s))")
    print(f"devnet magic    : {dev['message_start_hex']}")
    print(f"devnet bech32   : {dev['bech32_hrp']}")
    print(f"devnet seeds    : {len(dev.get('dns_seeds', []))} DNS / {len(dev.get('fixed_seeds', []))} fixed")
    print("secrets         : none required by this bootstrap")
    return 0


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Knot Satoshi regtest lab + dedicated knottest devnet bootstrap")
    p.add_argument("--config", default=str(DEFAULT_CONFIG))
    sub = p.add_subparsers(dest="command", required=True)

    doctor = sub.add_parser("doctor", help="check prerequisites and both deterministic genesis identities")
    doctor.set_defaults(func=cmd_doctor)

    genesis = sub.add_parser("genesis", help="mine/print the deterministic private-regtest genesis")
    genesis.add_argument("--max-attempts", type=int, default=10_000_000)
    genesis.add_argument("--output")
    genesis.set_defaults(func=cmd_genesis)

    devnet_genesis = sub.add_parser("devnet-genesis", help="mine/print the deterministic knottest devnet genesis")
    devnet_genesis.add_argument("--max-attempts", type=int, default=10_000_000)
    devnet_genesis.add_argument("--output")
    devnet_genesis.set_defaults(func=cmd_devnet_genesis)

    prep = sub.add_parser("prepare", help="clone pinned Bitcoin Core and apply private-regtest + knottest patches")
    prep.add_argument("--output", default="./build/knot-satoshi-core")
    prep.add_argument("--existing", action="store_true", help="patch an already-cloned, clean, verified upstream tree")
    prep.add_argument("--max-attempts", type=int, default=10_000_000)
    prep.set_defaults(func=cmd_prepare)

    verify = sub.add_parser("verify", help="statically verify private-regtest and knottest patches")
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
