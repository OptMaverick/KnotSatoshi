from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .genesis import GenesisResult
from .patcher import PatchError


def _replace_once(text: str, pattern: str, replacement: str, *, label: str, flags: int = 0) -> str:
    new, count = re.subn(pattern, replacement, text, count=1, flags=flags)
    if count != 1:
        raise PatchError(f"Expected exactly one {label} match; found {count}")
    return new


def _replace_literal_once(text: str, old: str, new: str, *, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise PatchError(f"Expected exactly one {label} match; found {count}")
    return text.replace(old, new, 1)


def _byte_array(values: list[int]) -> str:
    if len(values) != 4 or any((not isinstance(v, int) or v < 0 or v > 255) for v in values):
        raise PatchError("extended-key version must be an array of four bytes")
    return "{" + ", ".join(f"0x{v:02X}" for v in values) + "}"


def _message_bytes(config: dict[str, Any]) -> list[int]:
    parts = str(config["public_devnet"]["message_start_hex"]).split()
    if len(parts) != 4:
        raise PatchError("public_devnet.message_start_hex must contain exactly four bytes")
    values = [int(part, 16) for part in parts]
    if any(v < 0 or v > 255 for v in values):
        raise PatchError("invalid public devnet message-start byte")
    return values


def _knottest_block(whole: str) -> str:
    start_token = "class CKnotTestParams : public CTestNet4Params"
    end_token = "/**\n * Signet: test network with an additional consensus parameter (see BIP325).\n */"
    start = whole.find(start_token)
    if start < 0:
        raise PatchError("Could not find the Knot devnet parameter block")
    end = whole.find(end_token, start)
    if end < 0:
        raise PatchError("Could not isolate the end of the Knot devnet parameter block")
    return whole[start:end]


def patch_knottest_network(source_root: Path, config: dict[str, Any], genesis: GenesisResult) -> list[str]:
    """Add a dedicated -chain=knottest development network to the pinned Bitcoin Core tree.

    This is intentionally a resettable public-devnet candidate. It has no DNS/fixed seeds,
    no assumed chainwork, and no value-bearing/mainnet claim.
    """
    dev = config["public_devnet"]
    changed: list[str] = []

    # 1. ChainType enum.
    path = source_root / "src" / "util" / "chaintype.h"
    text = path.read_text(encoding="utf-8")
    text = _replace_literal_once(
        text,
        "    TESTNET4,\n};",
        "    TESTNET4,\n    KNOTTEST,\n};",
        label="ChainType KNOTTEST enum insertion",
    )
    path.write_text(text, encoding="utf-8")
    changed.append(str(path.relative_to(source_root)))

    # 2. ChainType string conversion in both directions.
    path = source_root / "src" / "util" / "chaintype.cpp"
    text = path.read_text(encoding="utf-8")
    text = _replace_literal_once(
        text,
        '    case ChainType::TESTNET4:\n        return "testnet4";\n',
        '    case ChainType::TESTNET4:\n        return "testnet4";\n    case ChainType::KNOTTEST:\n        return "knottest";\n',
        label="ChainTypeToString KNOTTEST case",
    )
    text = _replace_literal_once(
        text,
        '    } else if (chain == "testnet4") {\n        return ChainType::TESTNET4;\n',
        '    } else if (chain == "testnet4") {\n        return ChainType::TESTNET4;\n    } else if (chain == "knottest") {\n        return ChainType::KNOTTEST;\n',
        label="ChainTypeFromString KNOTTEST case",
    )
    path.write_text(text, encoding="utf-8")
    changed.append(str(path.relative_to(source_root)))

    # 3. Advertise knottest as a valid -chain value.
    path = source_root / "src" / "chainparamsbase.h"
    text = path.read_text(encoding="utf-8")
    text = _replace_literal_once(
        text,
        '#define LIST_CHAIN_NAMES "main, test, testnet4, signet, regtest"',
        '#define LIST_CHAIN_NAMES "main, test, testnet4, knottest, signet, regtest"',
        label="LIST_CHAIN_NAMES KNOTTEST entry",
    )
    path.write_text(text, encoding="utf-8")
    changed.append(str(path.relative_to(source_root)))

    # 4. Allow [knottest] as a config-file network section.
    path = source_root / "src" / "common" / "args.cpp"
    text = path.read_text(encoding="utf-8")
    text = _replace_literal_once(
        text,
        "        ChainTypeToString(ChainType::TESTNET4),\n",
        "        ChainTypeToString(ChainType::TESTNET4),\n        ChainTypeToString(ChainType::KNOTTEST),\n",
        label="recognized knottest config section",
    )
    path.write_text(text, encoding="utf-8")
    changed.append(str(path.relative_to(source_root)))

    # 5. Give the chain its own data directory and RPC port.
    path = source_root / "src" / "chainparamsbase.cpp"
    text = path.read_text(encoding="utf-8")
    text = _replace_literal_once(
        text,
        '    case ChainType::TESTNET4:\n        return std::make_unique<CBaseChainParams>("testnet4", 48332);\n',
        '    case ChainType::TESTNET4:\n        return std::make_unique<CBaseChainParams>("testnet4", 48332);\n'
        f'    case ChainType::KNOTTEST:\n        return std::make_unique<CBaseChainParams>("{dev["data_dir"]}", {int(dev["default_rpc_port"])});\n',
        label="KNOTTEST base params",
    )
    path.write_text(text, encoding="utf-8")
    changed.append(str(path.relative_to(source_root)))

    # 6. Expose a factory for the dedicated chain params.
    path = source_root / "src" / "kernel" / "chainparams.h"
    text = path.read_text(encoding="utf-8")
    text = _replace_literal_once(
        text,
        "    static std::unique_ptr<const CChainParams> TestNet4();\n",
        "    static std::unique_ptr<const CChainParams> TestNet4();\n    static std::unique_ptr<const CChainParams> KnotTest();\n",
        label="CChainParams::KnotTest declaration",
    )
    path.write_text(text, encoding="utf-8")
    changed.append(str(path.relative_to(source_root)))

    # 7. Route -chain=knottest through the top-level chain factory.
    path = source_root / "src" / "chainparams.cpp"
    text = path.read_text(encoding="utf-8")
    text = _replace_literal_once(
        text,
        "    case ChainType::TESTNET4:\n        return CChainParams::TestNet4();\n",
        "    case ChainType::TESTNET4:\n        return CChainParams::TestNet4();\n    case ChainType::KNOTTEST:\n        return CChainParams::KnotTest();\n",
        label="CreateChainParams KNOTTEST case",
    )
    path.write_text(text, encoding="utf-8")
    changed.append(str(path.relative_to(source_root)))

    # 8. Add the actual dedicated network parameters. Inherit modern activation
    # defaults from Testnet4, then replace every network identity/chain-assumption
    # field that must not leak from Bitcoin testnet4.
    path = source_root / "src" / "kernel" / "chainparams.cpp"
    text = path.read_text(encoding="utf-8")
    msg = _message_bytes(config)
    escaped_message = genesis.timestamp_message.replace("\\", "\\\\").replace('"', '\\"')
    msg_lines = "\n".join(
        f"        pchMessageStart[{i}] = 0x{value:02x};" for i, value in enumerate(msg)
    )
    knot_class = f'''/**
 * Knot Satoshi resettable public development network.
 *
 * This is deliberately not mainnet. It has no DNS/fixed seeds, no assumed
 * chainwork, and an intentionally easy/no-retarget PoW policy so operators can
 * validate networking and wallet behavior before a durable public testnet is set.
 */
class CKnotTestParams : public CTestNet4Params {{
public:
    CKnotTestParams() : CTestNet4Params()
    {{
        m_chain_type = ChainType::KNOTTEST;
        consensus.script_flag_exceptions.clear();
        consensus.nSubsidyHalvingInterval = {int(dev['subsidy_halving_interval'])};
        consensus.BIP34Height = 1;
        consensus.BIP34Hash = uint256{{}};
        consensus.BIP65Height = 1;
        consensus.BIP66Height = 1;
        consensus.CSVHeight = 1;
        consensus.SegwitHeight = 1;
        consensus.MinBIP9WarningHeight = 0;
        consensus.powLimit = uint256{{"{dev['pow_limit_hex']}"}};
        consensus.nPowTargetTimespan = {int(dev['pow_target_timespan_seconds'])};
        consensus.nPowTargetSpacing = {int(dev['pow_target_spacing_seconds'])};
        consensus.fPowAllowMinDifficultyBlocks = {'true' if dev['pow_allow_min_difficulty_blocks'] else 'false'};
        consensus.enforce_BIP94 = {'true' if dev['pow_enforce_bip94'] else 'false'};
        consensus.fPowNoRetargeting = {'true' if dev['pow_no_retargeting'] else 'false'};
        consensus.nMinimumChainWork = uint256{{}};
        consensus.defaultAssumeValid = uint256{{}};

{msg_lines}
        nDefaultPort = {int(dev['default_p2p_port'])};
        nPruneAfterHeight = 1000;
        m_assumed_blockchain_size = 0;
        m_assumed_chain_state_size = 0;

        const char* knot_test_genesis_msg = "{escaped_message}";
        const CScript knot_test_genesis_script = CScript() << "{genesis.output_pubkey_hex}"_hex << OP_CHECKSIG;
        genesis = CreateGenesisBlock(knot_test_genesis_msg, knot_test_genesis_script,
                                     {genesis.n_time}, {genesis.n_nonce}, 0x{genesis.n_bits_hex},
                                     {genesis.n_version}, {genesis.reward_sats}LL);
        consensus.hashGenesisBlock = genesis.GetHash();
        assert(consensus.hashGenesisBlock == uint256{{"{genesis.block_hash}"}});
        assert(genesis.hashMerkleRoot == uint256{{"{genesis.merkle_root}"}});

        vSeeds.clear();
        vFixedSeeds.clear();

        base58Prefixes[PUBKEY_ADDRESS] = std::vector<unsigned char>(1,{int(dev['pubkey_address'])});
        base58Prefixes[SCRIPT_ADDRESS] = std::vector<unsigned char>(1,{int(dev['script_address'])});
        base58Prefixes[SECRET_KEY] = std::vector<unsigned char>(1,{int(dev['secret_key'])});
        base58Prefixes[EXT_PUBLIC_KEY] = {_byte_array(dev['ext_public_key'])};
        base58Prefixes[EXT_SECRET_KEY] = {_byte_array(dev['ext_secret_key'])};
        bech32_hrp = "{dev['bech32_hrp']}";

        m_assumeutxo_data = {{}};
        chainTxData = ChainTxData{{
            .nTime = {genesis.n_time},
            .tx_count = 0,
            .dTxRate = 0.0,
        }};
    }}
}};
'''
    signet_marker = "/**\n * Signet: test network with an additional consensus parameter (see BIP325).\n */\nclass SigNetParams"
    text = _replace_literal_once(
        text,
        signet_marker,
        knot_class + "\n" + signet_marker,
        label="CKnotTestParams class insertion",
    )

    factory_marker = "std::unique_ptr<const CChainParams> CChainParams::SigNet(const SigNetOptions& options)"
    knot_factory = '''std::unique_ptr<const CChainParams> CChainParams::KnotTest()
{
    return std::make_unique<const CKnotTestParams>();
}

'''
    text = _replace_literal_once(
        text,
        factory_marker,
        knot_factory + factory_marker,
        label="CChainParams::KnotTest factory",
    )

    text = _replace_literal_once(
        text,
        "    const auto testnet4_msg = CChainParams::TestNet4()->MessageStart();\n",
        "    const auto testnet4_msg = CChainParams::TestNet4()->MessageStart();\n    const auto knottest_msg = CChainParams::KnotTest()->MessageStart();\n",
        label="GetNetworkForMagic knottest message",
    )
    text = _replace_literal_once(
        text,
        "    } else if (std::ranges::equal(message, testnet4_msg)) {\n        return ChainType::TESTNET4;\n    } else if (std::ranges::equal(message, regtest_msg)) {\n",
        "    } else if (std::ranges::equal(message, testnet4_msg)) {\n        return ChainType::TESTNET4;\n    } else if (std::ranges::equal(message, knottest_msg)) {\n        return ChainType::KNOTTEST;\n    } else if (std::ranges::equal(message, regtest_msg)) {\n",
        label="GetNetworkForMagic KNOTTEST case",
    )
    path.write_text(text, encoding="utf-8")
    changed.append(str(path.relative_to(source_root)))

    return sorted(set(changed))


def verify_knottest_tree(source_root: Path, config: dict[str, Any], genesis: GenesisResult) -> list[str]:
    dev = config["public_devnet"]
    paths = {
        "chaintype_h": source_root / "src" / "util" / "chaintype.h",
        "chaintype_cpp": source_root / "src" / "util" / "chaintype.cpp",
        "base_h": source_root / "src" / "chainparamsbase.h",
        "args": source_root / "src" / "common" / "args.cpp",
        "base_cpp": source_root / "src" / "chainparamsbase.cpp",
        "kernel_h": source_root / "src" / "kernel" / "chainparams.h",
        "chain_cpp": source_root / "src" / "chainparams.cpp",
        "kernel_cpp": source_root / "src" / "kernel" / "chainparams.cpp",
    }
    if not all(path.exists() for path in paths.values()):
        raise PatchError("Knot devnet verification: patched tree is missing an expected source file")

    contents = {name: path.read_text(encoding="utf-8") for name, path in paths.items()}
    knot_block = _knottest_block(contents["kernel_cpp"])

    expected_global = [
        (contents["chaintype_h"], "KNOTTEST,", "KNOTTEST enum"),
        (contents["chaintype_cpp"], 'return "knottest";', "KNOTTEST chain string"),
        (contents["chaintype_cpp"], 'chain == "knottest"', "KNOTTEST parser"),
        (contents["base_h"], "knottest", "KNOTTEST allowed chain name"),
        (contents["args"], "ChainTypeToString(ChainType::KNOTTEST)", "KNOTTEST config section"),
        (contents["base_cpp"], f'CBaseChainParams>("{dev["data_dir"]}", {int(dev["default_rpc_port"])})', "KNOTTEST RPC/data dir"),
        (contents["kernel_h"], "CChainParams> KnotTest();", "KNOTTEST factory declaration"),
        (contents["chain_cpp"], "case ChainType::KNOTTEST:", "KNOTTEST top-level factory switch"),
        (contents["kernel_cpp"], "CChainParams::KnotTest()", "KNOTTEST factory implementation"),
        (contents["kernel_cpp"], "return ChainType::KNOTTEST;", "KNOTTEST magic lookup"),
    ]
    for haystack, needle, label in expected_global:
        if needle not in haystack:
            raise PatchError(f"Knot devnet verification failed: missing {label}")

    expected_block = [
        ("m_chain_type = ChainType::KNOTTEST;", "chain identity"),
        (f'nDefaultPort = {int(dev["default_p2p_port"])};', "P2P port"),
        (f'bech32_hrp = "{dev["bech32_hrp"]}";', "Bech32 HRP"),
        (f'consensus.powLimit = uint256{{"{dev["pow_limit_hex"]}"}};', "PoW limit"),
        (f'consensus.nPowTargetSpacing = {int(dev["pow_target_spacing_seconds"])};', "PoW spacing"),
        (f'consensus.fPowNoRetargeting = {"true" if dev["pow_no_retargeting"] else "false"};', "retarget policy"),
        (genesis.block_hash, "devnet genesis hash"),
        (genesis.merkle_root, "devnet genesis merkle root"),
        ("vSeeds.clear();", "DNS seed clearing"),
        ("vFixedSeeds.clear();", "fixed seed clearing"),
        ("m_assumeutxo_data = {};", "AssumeUTXO clearing"),
        ("consensus.nMinimumChainWork = uint256{};", "minimum-chainwork clearing"),
        ("consensus.defaultAssumeValid = uint256{};", "assume-valid clearing"),
    ]
    for needle, label in expected_block:
        if needle not in knot_block:
            raise PatchError(f"Knot devnet verification failed: missing {label}")

    for i, value in enumerate(_message_bytes(config)):
        if f"pchMessageStart[{i}] = 0x{value:02x};" not in knot_block:
            raise PatchError("Knot devnet verification failed: message-start mismatch")

    if "vSeeds.emplace_back" in knot_block:
        raise PatchError("Knot devnet verification failed: inherited DNS seed entry retained in Knot block")

    return [str(path.relative_to(source_root)) for path in paths.values()]


def write_devnet_manifest(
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
        "public_devnet": config["public_devnet"],
        "genesis": genesis.to_dict(),
        "changed_files": sorted(set(changed)),
        "stage": "resettable-public-devnet-candidate",
        "chain_selector": config["public_devnet"]["chain_selector"],
        "dns_seeds_configured": bool(config["public_devnet"].get("dns_seeds")),
        "fixed_seeds_configured": bool(config["public_devnet"].get("fixed_seeds")),
        "internet_bootstrap_ready": False,
        "value_bearing_mainnet_ready": False,
        "private_keys_embedded": False,
        "automatic_founder_reward": False,
    }
    path = source_root / "KNOT_DEVNET_MANIFEST.json"
    path.write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")
    return path
