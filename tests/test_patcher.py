import json
import tempfile
import unittest
from pathlib import Path

from knotlib.genesis import mine_genesis
from knotlib.patcher import (
    PatchError,
    patch_client_branding,
    patch_regtest_chainparams,
    patch_regtest_rpc_port,
    verify_patched_tree,
)

ROOT = Path(__file__).resolve().parents[1]


CHAINPARAMS_FIXTURE = r'''class CRegTestParams : public CChainParams
{
public:
    explicit CRegTestParams(const RegTestOptions& opts)
    {
        consensus.nSubsidyHalvingInterval = 150;
        consensus.nPowTargetSpacing = 10 * 60;
        consensus.fPowNoRetargeting = true;
        pchMessageStart[0] = 0xfa;
        pchMessageStart[1] = 0xbf;
        pchMessageStart[2] = 0xb5;
        pchMessageStart[3] = 0xda;
        nDefaultPort = 18444;
        genesis = CreateGenesisBlock(1296688602, 2, 0x207fffff, 1, 50 * COIN);
        consensus.hashGenesisBlock = genesis.GetHash();
        assert(consensus.hashGenesisBlock == uint256{"0f9188f13cb7b2c71f2a335e3a4fc328bf5beb436012afca590b1a11466e2206"});
        assert(genesis.hashMerkleRoot == uint256{"4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b"});
        m_assumeutxo_data = {
            {
                .height = 110,
                .hash_serialized = AssumeutxoHash{uint256{"aaaa"}},
                .m_chain_tx_count = 111,
                .blockhash = consteval_ctor(uint256{"bbbb"}),
            },
        };
        chainTxData = ChainTxData{
            .nTime = 0,
            .tx_count = 0,
            .dTxRate = 0.001,
        };
        base58Prefixes[PUBKEY_ADDRESS] = std::vector<unsigned char>(1,111);
        base58Prefixes[SCRIPT_ADDRESS] = std::vector<unsigned char>(1,196);
        base58Prefixes[SECRET_KEY] = std::vector<unsigned char>(1,239);
        base58Prefixes[EXT_PUBLIC_KEY] = {0x04, 0x35, 0x87, 0xCF};
        base58Prefixes[EXT_SECRET_KEY] = {0x04, 0x35, 0x83, 0x94};
        bech32_hrp = "bcrt";
    }
};
std::unique_ptr<const CChainParams> CChainParams::SigNet(const SigNetOptions& options)
{
}
'''

CMAKE_FIXTURE = r'''set(CLIENT_NAME "Bitcoin Core")
set(CLIENT_VERSION_MAJOR 30)
project(BitcoinCore
  VERSION ${CLIENT_VERSION_MAJOR}.${CLIENT_VERSION_MINOR}.${CLIENT_VERSION_BUILD}
  DESCRIPTION "Bitcoin client software"
  HOMEPAGE_URL "https://bitcoincore.org/"
  LANGUAGES NONE
)
'''


class PatcherTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg = json.loads((ROOT / "knot_satoshi_config.json").read_text())
        cls.genesis = mine_genesis(cls.cfg)

    def _fixture_root(self, d: str) -> Path:
        root = Path(d)
        (root / "src/kernel").mkdir(parents=True)
        (root / "src/kernel/chainparams.cpp").write_text(CHAINPARAMS_FIXTURE)
        (root / "src/chainparamsbase.cpp").write_text('case ChainType::REGTEST:\n    return std::make_unique<CBaseChainParams>("regtest", 18443);\n')
        (root / "CMakeLists.txt").write_text(CMAKE_FIXTURE)
        return root

    def test_targeted_regtest_patch_and_static_verifier(self):
        with tempfile.TemporaryDirectory() as d:
            root = self._fixture_root(d)
            patch_regtest_chainparams(root, self.cfg, self.genesis)
            patch_regtest_rpc_port(root, self.cfg)
            patch_client_branding(root, self.cfg)
            checked = verify_patched_tree(root, self.cfg, self.genesis)
            self.assertEqual(len(checked), 3)
            chain = (root / "src/kernel/chainparams.cpp").read_text()
            base = (root / "src/chainparamsbase.cpp").read_text()
            cmake = (root / "CMakeLists.txt").read_text()
            self.assertIn("nDefaultPort = 49444;", chain)
            self.assertIn('bech32_hrp = "rknot";', chain)
            self.assertIn("m_assumeutxo_data = {};", chain)
            self.assertIn(self.genesis.block_hash, chain)
            self.assertIn('CBaseChainParams>("regtest", 49443)', base)
            self.assertIn('set(CLIENT_NAME "Knot Satoshi Core")', cmake)
            self.assertNotIn('bech32_hrp = "bcrt";', chain)

    def test_patcher_fails_closed_if_expected_upstream_shape_changes(self):
        with tempfile.TemporaryDirectory() as d:
            root = self._fixture_root(d)
            chain = root / "src/kernel/chainparams.cpp"
            chain.write_text(chain.read_text().replace("nDefaultPort = 18444;", "nDefaultPort = 9999;"))
            with self.assertRaises(PatchError):
                patch_regtest_chainparams(root, self.cfg, self.genesis)


if __name__ == "__main__":
    unittest.main()
