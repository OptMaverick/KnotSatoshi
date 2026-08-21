import json
import struct
import unittest
from pathlib import Path

from knotlib.genesis import build_coinbase, compact_size, mine_genesis, sha256d, target_from_bits

ROOT = Path(__file__).resolve().parents[1]


class GenesisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg = json.loads((ROOT / "knot_satoshi_config.json").read_text())

    def test_compact_size(self):
        self.assertEqual(compact_size(1), b"\x01")
        self.assertEqual(compact_size(253), b"\xfd\xfd\x00")

    def test_easy_target(self):
        self.assertGreater(target_from_bits(0x207FFFFF), 0)

    def test_reproduces_bitcoin_2009_genesis(self):
        msg = "The Times 03/Jan/2009 Chancellor on brink of second bailout for banks"
        pub = (
            "04678afdb0fe5548271967f1a67130b7105cd6a828e03909a67962e0ea1f61deb"
            "649f6bc3f4cef38c4f35504e51ec112de5c384df7ba0b8d578a4c702b6bf11d5f"
        )
        tx = build_coinbase(msg, 50 * 100_000_000, pub)
        merkle_raw = sha256d(tx)
        self.assertEqual(merkle_raw[::-1].hex(), "4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b")
        header = struct.pack("<I", 1) + b"\x00" * 32 + merkle_raw + struct.pack("<III", 1231006505, 0x1D00FFFF, 2083236893)
        self.assertEqual(sha256d(header)[::-1].hex(), "000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f")

    def test_genesis_is_deterministic_valid_and_matches_artifact(self):
        a = mine_genesis(self.cfg)
        b = mine_genesis(self.cfg)
        saved = json.loads((ROOT / "knot_genesis.json").read_text())
        self.assertEqual(a.block_hash, b.block_hash)
        self.assertEqual(a.n_nonce, b.n_nonce)
        self.assertEqual(a.block_hash, saved["block_hash"])
        self.assertEqual(a.merkle_root, saved["merkle_root"])
        self.assertEqual(a.header_hex, saved["header_hex"])
        target = int(a.target_hex, 16)
        self.assertLessEqual(int(a.block_hash, 16), target)

    def test_devnet_genesis_is_deterministic_valid_and_matches_artifact(self):
        dev_cfg = {"genesis": self.cfg["public_devnet"]["genesis"]}
        a = mine_genesis(dev_cfg)
        b = mine_genesis(dev_cfg)
        saved = json.loads((ROOT / "knot_devnet_genesis.json").read_text())
        self.assertEqual(a.block_hash, b.block_hash)
        self.assertEqual(a.n_nonce, b.n_nonce)
        self.assertEqual(a.block_hash, saved["block_hash"])
        self.assertEqual(a.merkle_root, saved["merkle_root"])
        self.assertEqual(a.header_hex, saved["header_hex"])
        self.assertEqual(a.block_hash, "000046fcfb35de02387907de903eb9ec42ee519968eaf708e806023b5a29ca22")
        self.assertEqual(a.n_nonce, 145876)
        target = int(a.target_hex, 16)
        self.assertLessEqual(int(a.block_hash, 16), target)


if __name__ == "__main__":
    unittest.main()
