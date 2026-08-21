from __future__ import annotations

import hashlib
import json
import struct
from dataclasses import dataclass, asdict
from typing import Any


def sha256d(data: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()


def compact_size(n: int) -> bytes:
    if n < 0:
        raise ValueError("compact_size cannot encode a negative value")
    if n < 253:
        return bytes([n])
    if n <= 0xFFFF:
        return b"\xfd" + struct.pack("<H", n)
    if n <= 0xFFFFFFFF:
        return b"\xfe" + struct.pack("<I", n)
    return b"\xff" + struct.pack("<Q", n)


def script_num(n: int) -> bytes:
    if n == 0:
        return b""
    negative = n < 0
    value = abs(n)
    out = bytearray()
    while value:
        out.append(value & 0xFF)
        value >>= 8
    if out[-1] & 0x80:
        out.append(0x80 if negative else 0)
    elif negative:
        out[-1] |= 0x80
    return bytes(out)


def push_data(data: bytes) -> bytes:
    length = len(data)
    if length < 0x4C:
        return bytes([length]) + data
    if length <= 0xFF:
        return b"\x4c" + bytes([length]) + data
    if length <= 0xFFFF:
        return b"\x4d" + struct.pack("<H", length) + data
    raise ValueError("genesis push is unexpectedly large")


def push_script_num(n: int) -> bytes:
    if n == 0:
        return b"\x00"
    if 1 <= n <= 16:
        return bytes([0x50 + n])
    return push_data(script_num(n))


def target_from_bits(bits: int) -> int:
    exponent = bits >> 24
    mantissa = bits & 0x007FFFFF
    if bits & 0x00800000:
        raise ValueError("negative compact targets are unsupported")
    if exponent <= 3:
        return mantissa >> (8 * (3 - exponent))
    return mantissa << (8 * (exponent - 3))


@dataclass(frozen=True)
class GenesisResult:
    timestamp_message: str
    n_time: int
    n_bits_hex: str
    n_nonce: int
    n_version: int
    reward_sats: int
    output_pubkey_hex: str
    merkle_root: str
    block_hash: str
    coinbase_txid: str
    header_hex: str
    target_hex: str
    attempts: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, sort_keys=True)


def build_coinbase(timestamp_message: str, reward_sats: int, pubkey_hex: str) -> bytes:
    message = timestamp_message.encode("utf-8")
    # Mirrors Bitcoin's genesis convention: nBits integer, CScriptNum(4), timestamp bytes.
    # Bitcoin Core uses the integer overload for 486604799, then the CScriptNum
    # object overload for 4. The latter pushes the serialized byte 0x04 rather
    # than using the small-integer opcode OP_4. This detail is consensus-critical.
    script_sig = push_script_num(486604799) + push_data(script_num(4)) + push_data(message)
    pubkey = bytes.fromhex(pubkey_hex)
    if len(pubkey) not in (33, 65):
        raise ValueError("genesis output_pubkey_hex must be a compressed or uncompressed public key")
    script_pubkey = push_data(pubkey) + b"\xac"  # OP_CHECKSIG

    tx = bytearray()
    tx += struct.pack("<I", 1)
    tx += compact_size(1)
    tx += b"\x00" * 32
    tx += struct.pack("<I", 0xFFFFFFFF)
    tx += compact_size(len(script_sig)) + script_sig
    tx += struct.pack("<I", 0xFFFFFFFF)
    tx += compact_size(1)
    tx += struct.pack("<q", reward_sats)
    tx += compact_size(len(script_pubkey)) + script_pubkey
    tx += struct.pack("<I", 0)
    return bytes(tx)


def mine_genesis(config: dict[str, Any], max_attempts: int = 10_000_000) -> GenesisResult:
    g = config["genesis"]
    bits = int(str(g["n_bits"]), 16)
    target = target_from_bits(bits)
    coinbase = build_coinbase(g["timestamp_message"], int(g["reward_sats"]), g["output_pubkey_hex"])
    tx_hash_raw = sha256d(coinbase)
    merkle_display = tx_hash_raw[::-1].hex()
    nonce_start = int(g.get("n_nonce_start", 0))

    for attempt in range(max_attempts):
        nonce = (nonce_start + attempt) & 0xFFFFFFFF
        header = (
            struct.pack("<I", int(g.get("n_version", 1)))
            + b"\x00" * 32
            + tx_hash_raw
            + struct.pack("<I", int(g["n_time"]))
            + struct.pack("<I", bits)
            + struct.pack("<I", nonce)
        )
        digest = sha256d(header)
        # Bitcoin's uint256 comparison interprets the serialized hash as little-endian.
        if int.from_bytes(digest, "little") <= target:
            return GenesisResult(
                timestamp_message=g["timestamp_message"],
                n_time=int(g["n_time"]),
                n_bits_hex=f"{bits:08x}",
                n_nonce=nonce,
                n_version=int(g.get("n_version", 1)),
                reward_sats=int(g["reward_sats"]),
                output_pubkey_hex=g["output_pubkey_hex"],
                merkle_root=merkle_display,
                block_hash=digest[::-1].hex(),
                coinbase_txid=merkle_display,
                header_hex=header.hex(),
                target_hex=f"{target:064x}",
                attempts=attempt + 1,
            )
    raise RuntimeError(f"No valid genesis nonce found in {max_attempts:,} attempts")
