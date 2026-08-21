import json
import tempfile
import unittest
from pathlib import Path

from knotlib.devnet import patch_knottest_network, verify_knottest_tree
from knotlib.genesis import mine_genesis
from knotlib.patcher import PatchError

ROOT = Path(__file__).resolve().parents[1]


CHAINTYPE_H = '''enum class ChainType {
    MAIN,
    TESTNET,
    SIGNET,
    REGTEST,
    TESTNET4,
};
'''

CHAINTYPE_CPP = '''std::string ChainTypeToString(ChainType chain)
{
    switch (chain) {
    case ChainType::TESTNET4:
        return "testnet4";
    case ChainType::SIGNET:
        return "signet";
    }
}
std::optional<ChainType> ChainTypeFromString(std::string_view chain)
{
    if (chain == "main") {
        return ChainType::MAIN;
    } else if (chain == "testnet4") {
        return ChainType::TESTNET4;
    } else if (chain == "signet") {
        return ChainType::SIGNET;
    }
}
'''

BASE_H = '#define LIST_CHAIN_NAMES "main, test, testnet4, signet, regtest"\n'

ARGS_CPP = '''static const std::set<std::string> available_sections{
        ChainTypeToString(ChainType::REGTEST),
        ChainTypeToString(ChainType::SIGNET),
        ChainTypeToString(ChainType::TESTNET),
        ChainTypeToString(ChainType::TESTNET4),
        ChainTypeToString(ChainType::MAIN),
    };
'''

BASE_CPP = '''switch (chain) {
    case ChainType::TESTNET4:
        return std::make_unique<CBaseChainParams>("testnet4", 48332);
    case ChainType::SIGNET:
        return std::make_unique<CBaseChainParams>("signet", 38332);
}
'''

KERNEL_H = '''class CChainParams {
public:
    static std::unique_ptr<const CChainParams> TestNet4();
    static std::unique_ptr<const CChainParams> SigNet(const SigNetOptions& options);
};
'''

CHAIN_CPP = '''std::unique_ptr<const CChainParams> CreateChainParams(const ArgsManager& args, const ChainType chain)
{
    switch (chain) {
    case ChainType::TESTNET4:
        return CChainParams::TestNet4();
    case ChainType::SIGNET:
        return CChainParams::SigNet({});
    }
}
'''

KERNEL_CPP = '''using namespace util::hex_literals;
class CTestNet4Params : public CChainParams {
public:
    CTestNet4Params() {}
};

/**
 * Signet: test network with an additional consensus parameter (see BIP325).
 */
class SigNetParams : public CChainParams {
};

std::unique_ptr<const CChainParams> CChainParams::SigNet(const SigNetOptions& options)
{
    return std::make_unique<const SigNetParams>(options);
}

std::optional<ChainType> GetNetworkForMagic(const MessageStartChars& message)
{
    const auto mainnet_msg = CChainParams::Main()->MessageStart();
    const auto testnet_msg = CChainParams::TestNet()->MessageStart();
    const auto testnet4_msg = CChainParams::TestNet4()->MessageStart();
    const auto regtest_msg = CChainParams::RegTest({})->MessageStart();
    const auto signet_msg = CChainParams::SigNet({})->MessageStart();

    if (std::ranges::equal(message, mainnet_msg)) {
        return ChainType::MAIN;
    } else if (std::ranges::equal(message, testnet_msg)) {
        return ChainType::TESTNET;
    } else if (std::ranges::equal(message, testnet4_msg)) {
        return ChainType::TESTNET4;
    } else if (std::ranges::equal(message, regtest_msg)) {
        return ChainType::REGTEST;
    } else if (std::ranges::equal(message, signet_msg)) {
        return ChainType::SIGNET;
    }
    return std::nullopt;
}
'''


class DevnetPatcherTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg = json.loads((ROOT / "knot_satoshi_config.json").read_text())
        cls.genesis = mine_genesis({"genesis": cls.cfg["public_devnet"]["genesis"]})

    def _fixture_root(self, directory: str) -> Path:
        root = Path(directory)
        files = {
            "src/util/chaintype.h": CHAINTYPE_H,
            "src/util/chaintype.cpp": CHAINTYPE_CPP,
            "src/chainparamsbase.h": BASE_H,
            "src/common/args.cpp": ARGS_CPP,
            "src/chainparamsbase.cpp": BASE_CPP,
            "src/kernel/chainparams.h": KERNEL_H,
            "src/chainparams.cpp": CHAIN_CPP,
            "src/kernel/chainparams.cpp": KERNEL_CPP,
        }
        for name, content in files.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
        return root

    def test_dedicated_knottest_patch_and_verifier(self):
        with tempfile.TemporaryDirectory() as d:
            root = self._fixture_root(d)
            changed = patch_knottest_network(root, self.cfg, self.genesis)
            checked = verify_knottest_tree(root, self.cfg, self.genesis)
            self.assertEqual(len(changed), 8)
            self.assertEqual(len(checked), 8)

            chaintype = (root / "src/util/chaintype.cpp").read_text()
            kernel = (root / "src/kernel/chainparams.cpp").read_text()
            base = (root / "src/chainparamsbase.cpp").read_text()
            chain = (root / "src/chainparams.cpp").read_text()

            self.assertIn('return "knottest";', chaintype)
            self.assertIn('chain == "knottest"', chaintype)
            self.assertIn("class CKnotTestParams : public CTestNet4Params", kernel)
            self.assertIn(self.genesis.block_hash, kernel)
            self.assertIn('bech32_hrp = "tknot";', kernel)
            self.assertIn("vSeeds.clear();", kernel)
            self.assertIn('CBaseChainParams>("knottest", 59443)', base)
            self.assertIn("case ChainType::KNOTTEST:", chain)

    def test_devnet_patcher_fails_closed_on_upstream_shape_change(self):
        with tempfile.TemporaryDirectory() as d:
            root = self._fixture_root(d)
            base_h = root / "src/chainparamsbase.h"
            base_h.write_text(base_h.read_text().replace("main, test, testnet4, signet, regtest", "main, changed"))
            with self.assertRaises(PatchError):
                patch_knottest_network(root, self.cfg, self.genesis)


if __name__ == "__main__":
    unittest.main()
