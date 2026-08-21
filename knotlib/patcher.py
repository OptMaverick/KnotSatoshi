from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .genesis import GenesisResult


class PatchError(RuntimeError):
    pass


def _replace_once(text: str, pattern: str, replacement: str, *, label: str, flags: int = 0) -> str:
    new, count = re.subn(pattern, replacement, text, count=1, flags=flags)
    if count != 1:
        raise PatchError(f"Expected exactly one {label} match; found {count}")
    return new


def _message_bytes(config: dict[str, Any]) -> list[int]:
    parts = str(config["network"]["message_start_regtest_hex"]).split()
    if len(parts) != 4:
        raise PatchError("message_start_regtest_hex must contain exactly four bytes")
    values = [int(p, 16) for p in parts]
    if any(v < 0 or v > 255 for v in values):
        raise PatchError("invalid message-start byte")
    return values


def _byte_array(values: list[int]) -> str:
    if len(values) != 4 or any((not isinstance(v, int) or v < 0 or v > 255) for v in values):
        raise PatchError("extended-key version must be an array of four bytes")
    return "{" + ", ".join(f"0x{v:02X}" for v in values) + "}"


def _regtest_block(whole: str) -> tuple[int, int, str]:
    start_token = "class CRegTestParams : public CChainParams"
    start = whole.find(start_token)
    if start < 0:
        raise PatchError("Could not find the v30.x CRegTestParams block")

    candidates = [
        "std::unique_ptr<const CChainParams> CChainParams::SigNet",
        "std::unique_ptr<const CChainParams> CChainParams::RegTest",
    ]
    ends = [whole.find(token, start) for token in candidates]
    ends = [e for e in ends if e >= 0]
    if not ends:
        raise PatchError("Could not isolate the end of the v30.x regtest parameter block")
    end = min(ends)
    return start, end, whole[start:end]


def patch_regtest_chainparams(source_root: Path, config: dict[str, Any], genesis: GenesisResult) -> list[str]:
    path = source_root / "src" / "kernel" / "chainparams.cpp"
    if not path.exists():
        raise PatchError(f"Missing expected Bitcoin Core file: {path}")

    whole = path.read_text(encoding="utf-8")
    start, end, block = _regtest_block(whole)
    net = config["network"]

    msg = _message_bytes(config)
    msg_replacement = "\n".join(
        f"        pchMessageStart[{i}] = 0x{value:02x};" for i, value in enumerate(msg)
    )
    block = _replace_once(
        block,
        r"\s*pchMessageStart\[0\]\s*=\s*0x[0-9a-fA-F]+;\s*\n\s*pchMessageStart\[1\]\s*=\s*0x[0-9a-fA-F]+;\s*\n\s*pchMessageStart\[2\]\s*=\s*0x[0-9a-fA-F]+;\s*\n\s*pchMessageStart\[3\]\s*=\s*0x[0-9a-fA-F]+;",
        "\n" + msg_replacement,
        label="regtest message-start",
    )
    block = _replace_once(
        block,
        r"nDefaultPort\s*=\s*18444;",
        f"nDefaultPort = {int(net['regtest_p2p_port'])};",
        label="regtest P2P port",
    )

    block = _replace_once(
        block,
        r"consensus\.nSubsidyHalvingInterval\s*=\s*150;",
        f"consensus.nSubsidyHalvingInterval = {int(net['subsidy_halving_interval'])};",
        label="regtest subsidy halving interval",
    )
    spacing = int(net["pow_target_spacing_seconds"])
    block = _replace_once(
        block,
        r"consensus\.nPowTargetSpacing\s*=\s*10\s*\*\s*60;",
        f"consensus.nPowTargetSpacing = {spacing};",
        label="regtest PoW target spacing",
    )
    block = _replace_once(
        block,
        r"consensus\.fPowNoRetargeting\s*=\s*true;",
        f"consensus.fPowNoRetargeting = {'true' if net['pow_no_retargeting'] else 'false'};",
        label="regtest PoW retarget switch",
    )

    escaped_message = genesis.timestamp_message.replace("\\", "\\\\").replace('"', '\\"')
    genesis_snippet = f'''const char* knot_genesis_msg = "{escaped_message}";
        const CScript knot_genesis_script = CScript() << "{genesis.output_pubkey_hex}"_hex << OP_CHECKSIG;
        genesis = CreateGenesisBlock(knot_genesis_msg, knot_genesis_script,
                                     {genesis.n_time}, {genesis.n_nonce}, 0x{genesis.n_bits_hex},
                                     {genesis.n_version}, {genesis.reward_sats}LL);
        consensus.hashGenesisBlock = genesis.GetHash();
        assert(consensus.hashGenesisBlock == uint256{{"{genesis.block_hash}"}});
        assert(genesis.hashMerkleRoot == uint256{{"{genesis.merkle_root}"}});'''
    block = _replace_once(
        block,
        r"genesis\s*=\s*CreateGenesisBlock\(1296688602,\s*2,\s*0x207fffff,\s*1,\s*50\s*\*\s*COIN\);\s*\n\s*consensus\.hashGenesisBlock\s*=\s*genesis\.GetHash\(\);\s*\n\s*assert\(consensus\.hashGenesisBlock\s*==\s*uint256\{\"0f9188f13cb7b2c71f2a335e3a4fc328bf5beb436012afca590b1a11466e2206\"\}\);\s*\n\s*assert\(genesis\.hashMerkleRoot\s*==\s*uint256\{\"4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b\"\}\);",
        genesis_snippet,
        label="regtest genesis",
        flags=re.MULTILINE,
    )

    block = _replace_once(
        block,
        r"m_assumeutxo_data\s*=\s*\{.*?\n\s*\};\s*\n\s*chainTxData\s*=",
        "m_assumeutxo_data = {};\n\n        chainTxData =",
        label="regtest assumeutxo table",
        flags=re.DOTALL,
    )

    block = _replace_once(
        block,
        r"base58Prefixes\[PUBKEY_ADDRESS\]\s*=\s*std::vector<unsigned char>\(1,111\);",
        f"base58Prefixes[PUBKEY_ADDRESS] = std::vector<unsigned char>(1,{int(net['pubkey_address_regtest'])});",
        label="regtest pubkey prefix",
    )
    block = _replace_once(
        block,
        r"base58Prefixes\[SCRIPT_ADDRESS\]\s*=\s*std::vector<unsigned char>\(1,196\);",
        f"base58Prefixes[SCRIPT_ADDRESS] = std::vector<unsigned char>(1,{int(net['script_address_regtest'])});",
        label="regtest script prefix",
    )
    block = _replace_once(
        block,
        r"base58Prefixes\[SECRET_KEY\]\s*=\s*std::vector<unsigned char>\(1,239\);",
        f"base58Prefixes[SECRET_KEY] = std::vector<unsigned char>(1,{int(net['secret_key_regtest'])});",
        label="regtest secret prefix",
    )
    block = _replace_once(
        block,
        r"base58Prefixes\[EXT_PUBLIC_KEY\]\s*=\s*\{0x04,\s*0x35,\s*0x87,\s*0xCF\};",
        f"base58Prefixes[EXT_PUBLIC_KEY] = {_byte_array(net['ext_public_key_regtest'])};",
        label="regtest extended public-key prefix",
    )
    block = _replace_once(
        block,
        r"base58Prefixes\[EXT_SECRET_KEY\]\s*=\s*\{0x04,\s*0x35,\s*0x83,\s*0x94\};",
        f"base58Prefixes[EXT_SECRET_KEY] = {_byte_array(net['ext_secret_key_regtest'])};",
        label="regtest extended secret-key prefix",
    )
    block = _replace_once(
        block,
        r'bech32_hrp\s*=\s*"bcrt";',
        f'bech32_hrp = "{net["bech32_hrp_regtest"]}";',
        label="regtest bech32 HRP",
    )

    whole = whole[:start] + block + whole[end:]
    path.write_text(whole, encoding="utf-8")
    return [str(path.relative_to(source_root))]


def patch_regtest_rpc_port(source_root: Path, config: dict[str, Any]) -> list[str]:
    path = source_root / "src" / "chainparamsbase.cpp"
    if not path.exists():
        raise PatchError(f"Missing expected Bitcoin Core file: {path}")
    text = path.read_text(encoding="utf-8")
    text = _replace_once(
        text,
        r'return\s+std::make_unique<CBaseChainParams>\("regtest",\s*18443\);',
        f'return std::make_unique<CBaseChainParams>("regtest", {int(config["network"]["regtest_rpc_port"])});',
        label="regtest RPC port",
    )
    path.write_text(text, encoding="utf-8")
    return [str(path.relative_to(source_root))]


def patch_client_branding(source_root: Path, config: dict[str, Any]) -> list[str]:
    """Apply minimal, non-consensus branding without renaming upstream source symbols/binaries."""
    path = source_root / "CMakeLists.txt"
    if not path.exists():
        raise PatchError(f"Missing expected Bitcoin Core file: {path}")
    text = path.read_text(encoding="utf-8")
    client_name = config["project"]["client_name"]
    text = _replace_once(
        text,
        r'set\(CLIENT_NAME\s+"Bitcoin Core"\)',
        f'set(CLIENT_NAME "{client_name}")',
        label="CMake CLIENT_NAME",
    )
    text = _replace_once(
        text,
        r'DESCRIPTION\s+"Bitcoin client software"',
        'DESCRIPTION "Knot Satoshi private-chain node software"',
        label="CMake project description",
    )
    path.write_text(text, encoding="utf-8")
    return [str(path.relative_to(source_root))]


def verify_patched_tree(source_root: Path, config: dict[str, Any], genesis: GenesisResult) -> list[str]:
    """Static post-patch audit. Raises PatchError on any identity/consensus mismatch."""
    chain_path = source_root / "src" / "kernel" / "chainparams.cpp"
    base_path = source_root / "src" / "chainparamsbase.cpp"
    cmake_path = source_root / "CMakeLists.txt"
    if not all(p.exists() for p in (chain_path, base_path, cmake_path)):
        raise PatchError("Patched tree is missing an expected source file")

    whole = chain_path.read_text(encoding="utf-8")
    _, _, block = _regtest_block(whole)
    base = base_path.read_text(encoding="utf-8")
    cmake = cmake_path.read_text(encoding="utf-8")
    net = config["network"]

    expected = [
        (genesis.block_hash, "Knot genesis hash"),
        (genesis.merkle_root, "Knot genesis merkle root"),
        (f'nDefaultPort = {int(net["regtest_p2p_port"])};', "Knot P2P port"),
        (f'bech32_hrp = "{net["bech32_hrp_regtest"]}";', "Knot Bech32 HRP"),
        ("m_assumeutxo_data = {};", "empty Knot AssumeUTXO table"),
        (f'consensus.nSubsidyHalvingInterval = {int(net["subsidy_halving_interval"])};', "subsidy schedule"),
        (f'consensus.nPowTargetSpacing = {int(net["pow_target_spacing_seconds"])};', "PoW spacing"),
        (f'CBaseChainParams>("regtest", {int(net["regtest_rpc_port"])})', "Knot RPC port"),
        (f'set(CLIENT_NAME "{config["project"]["client_name"]}")', "client branding"),
    ]
    for needle, label in expected:
        haystack = base if "RPC" in label else cmake if "branding" in label else block
        if needle not in haystack:
            raise PatchError(f"Static verification failed: missing {label}")

    for i, b in enumerate(_message_bytes(config)):
        if f"pchMessageStart[{i}] = 0x{b:02x};" not in block:
            raise PatchError("Static verification failed: message-start mismatch")

    bitcoin_regtest_forbidden = [
        'bech32_hrp = "bcrt";',
        'nDefaultPort = 18444;',
        'CreateGenesisBlock(1296688602, 2, 0x207fffff, 1, 50 * COIN)',
        'uint256{"0f9188f13cb7b2c71f2a335e3a4fc328bf5beb436012afca590b1a11466e2206"}',
    ]
    for forbidden in bitcoin_regtest_forbidden:
        if forbidden in block:
            raise PatchError(f"Static verification failed: retained Bitcoin regtest identity: {forbidden}")

    return [
        str(chain_path.relative_to(source_root)),
        str(base_path.relative_to(source_root)),
        str(cmake_path.relative_to(source_root)),
    ]


def write_manifest(
    source_root: Path,
    config: dict[str, Any],
    genesis: GenesisResult,
    changed: list[str],
    *,
    upstream_head: str | None = None,
) -> Path:
    manifest = {
        "project": config["project"],
        "upstream": {**config["upstream"], "resolved_head": upstream_head},
        "network": config["network"],
        "genesis": genesis.to_dict(),
        "changed_files": sorted(set(changed)),
        "stage": "private-regtest-lab",
        "static_post_patch_verification": True,
        "value_bearing_mainnet_ready": False,
        "private_keys_embedded": False,
        "automatic_founder_reward": False,
    }
    path = source_root / "KNOT_SATOSHI_MANIFEST.json"
    path.write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")
    return path
