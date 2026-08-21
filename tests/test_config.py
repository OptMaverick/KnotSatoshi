import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ConfigTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg = json.loads((ROOT / "knot_satoshi_config.json").read_text())

    def test_no_secret_material_in_config(self):
        text = (ROOT / "knot_satoshi_config.json").read_text().lower()
        for forbidden in ("seed phrase", "mnemonic", "private_key", "private key", "xprv"):
            self.assertNotIn(forbidden, text)

    def test_upstream_is_current_30x_patch_release(self):
        self.assertEqual(self.cfg["upstream"]["tag"], "v30.3")
        self.assertEqual(self.cfg["upstream"]["expected_commit_prefix"], "49faec4")

    def test_network_identity(self):
        net = self.cfg["network"]
        self.assertEqual(self.cfg["project"]["ticker"], "KNOT")
        self.assertNotEqual(net["regtest_p2p_port"], 18444)
        self.assertNotEqual(net["regtest_rpc_port"], 18443)
        self.assertNotEqual(net["message_start_regtest_hex"], "fa bf b5 da")
        self.assertEqual(net["bech32_hrp_regtest"], "rknot")

    def test_message_magic_derivation_and_collision_avoidance(self):
        net = self.cfg["network"]
        expected = hashlib.sha256(b"Knot Satoshi regtest v5").digest()[:4].hex(" ")
        self.assertEqual(net["message_start_regtest_hex"], expected)
        known_bitcoin = {
            "f9 be b4 d9",
            "0b 11 09 07",
            "1c 16 3f 28",
            "fa bf b5 da",
        }
        self.assertNotIn(expected, known_bitcoin)

    def test_ports_do_not_collide(self):
        ports = [
            self.cfg["lab"]["node1_p2p_port"],
            self.cfg["lab"]["node1_rpc_port"],
            self.cfg["lab"]["node2_p2p_port"],
            self.cfg["lab"]["node2_rpc_port"],
        ]
        self.assertEqual(len(ports), len(set(ports)))
        self.assertTrue(all(1024 < p < 65536 for p in ports))

    def test_extended_key_versions_are_distinct_from_bitcoin_regtest(self):
        net = self.cfg["network"]
        self.assertNotEqual(net["ext_public_key_regtest"], [0x04, 0x35, 0x87, 0xCF])
        self.assertNotEqual(net["ext_secret_key_regtest"], [0x04, 0x35, 0x83, 0x94])
        self.assertEqual(len(net["ext_public_key_regtest"]), 4)
        self.assertEqual(len(net["ext_secret_key_regtest"]), 4)


if __name__ == "__main__":
    unittest.main()
