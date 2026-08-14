#!/usr/bin/env python3
"""Create a minimal Oxide Station two-player patch from a verified CTR BIN."""

from __future__ import annotations

import hashlib
import mmap
import os
from pathlib import Path
import shutil
import struct
import sys

SECTOR_SIZE = 2352
SYNC = bytes.fromhex("00FFFFFFFFFFFFFFFFFFFF00")
ORIGINAL_MD5 = "ab95bfca8a4bb3d90daa6519acf6e944"
BEFORE = bytes.fromhex("0D0058007800FEFFED010000DA050000")
AFTER = bytes.fromhex("0D0058007800FFFFED010000DA050000")


def file_md5(path: Path) -> str:
    digest = hashlib.md5()
    with path.open("rb") as handle:
        while chunk := handle.read(8 * 1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def make_tables() -> tuple[list[int], list[int], list[int]]:
    edc = [0] * 256
    ecc_forward = [0] * 256
    ecc_backward = [0] * 256
    for index in range(256):
        value = index
        for _ in range(8):
            value = (value >> 1) ^ (0xD8018001 if value & 1 else 0)
        edc[index] = value
        value = index << 1
        if value & 0x100:
            value ^= 0x11D
        ecc_forward[index] = value
        ecc_backward[index ^ value] = index
    return edc, ecc_forward, ecc_backward


EDC_LUT, ECC_FORWARD, ECC_BACKWARD = make_tables()


def compute_edc(data: bytes | bytearray) -> int:
    value = 0
    for byte in data:
        value = (value >> 8) ^ EDC_LUT[(value ^ byte) & 0xFF]
    return value


def compute_ecc(
    source: bytes | bytearray,
    major_count: int,
    minor_count: int,
    major_multiplier: int,
    minor_increment: int,
) -> bytearray:
    size = major_count * minor_count
    result = bytearray(major_count * 2)
    for major in range(major_count):
        index = (major >> 1) * major_multiplier + (major & 1)
        ecc_a = ecc_b = 0
        for _ in range(minor_count):
            temporary = source[index]
            index = (index + minor_increment) % size
            ecc_a ^= temporary
            ecc_b ^= temporary
            ecc_a = ECC_FORWARD[ecc_a]
        ecc_a = ECC_BACKWARD[ECC_FORWARD[ecc_a] ^ ecc_b]
        result[major] = ecc_a
        result[major + major_count] = ecc_a ^ ecc_b
    return result


def regenerate_mode2_form1(sector: bytearray) -> None:
    if len(sector) != SECTOR_SIZE:
        raise ValueError("target sector is not 2,352 bytes")
    if sector[:12] != SYNC or sector[15] != 2:
        raise ValueError("target is not a raw Mode 2 sector")
    if sector[18] & 0x20:
        raise ValueError("target unexpectedly lies in a Mode 2 Form 2 sector")
    sector[0x818:0x81C] = struct.pack(
        "<I", compute_edc(sector[0x10:0x818])
    )
    saved_address = sector[0x0C:0x10]
    sector[0x0C:0x10] = b"\0\0\0\0"
    sector[0x81C:0x8C8] = compute_ecc(
        sector[0x0C:0x81C], 86, 24, 2, 86
    )
    sector[0x8C8:0x930] = compute_ecc(
        sector[0x0C:0x8C8], 52, 43, 86, 88
    )
    sector[0x0C:0x10] = saved_address


def find_all(image: mmap.mmap, signature: bytes) -> list[int]:
    matches = []
    start = 0
    while True:
        position = image.find(signature, start)
        if position < 0:
            return matches
        matches.append(position)
        start = position + 1


def patch(source: Path, output: Path) -> None:
    if source.resolve() == output.resolve():
        raise ValueError("source and output paths must be different")
    if not source.is_file():
        raise FileNotFoundError(f"source image not found: {source}")
    if output.exists():
        raise FileExistsError(
            f"output already exists; choose a new path: {output}"
        )
    source_md5 = file_md5(source)
    if source_md5 != ORIGINAL_MD5:
        raise ValueError(
            f"unsupported source MD5 {source_md5}; expected {ORIGINAL_MD5}"
        )
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, output)
    try:
        with output.open("r+b") as handle, mmap.mmap(
            handle.fileno(), 0
        ) as image:
            matches = find_all(image, BEFORE)
            if len(matches) != 1:
                raise ValueError(
                    "expected exactly one Oxide Station record, "
                    f"found {len(matches)}"
                )
            position = matches[0]
            sector_start = (position // SECTOR_SIZE) * SECTOR_SIZE
            within_sector = position - sector_start
            if not 24 <= within_sector < 24 + 2048:
                raise ValueError("record is outside Form 1 user data")
            sector = bytearray(
                image[sector_start : sector_start + SECTOR_SIZE]
            )
            sector[within_sector : within_sector + len(BEFORE)] = AFTER
            regenerate_mode2_form1(sector)
            image[sector_start : sector_start + SECTOR_SIZE] = sector
            image.flush()
    except Exception:
        output.unlink(missing_ok=True)
        raise
    print(
        f"Patched raw offset 0x{position:X}, "
        f"sector {position // SECTOR_SIZE}"
    )
    print(f"Output bytes: {os.path.getsize(output)}")
    print(f"Output MD5: {file_md5(output)}")


def main(arguments: list[str]) -> int:
    if len(arguments) != 3:
        print(
            "Usage: python ctr_oxide_station_patch.py "
            "<source.bin> <output.bin>",
            file=sys.stderr,
        )
        return 2
    try:
        patch(Path(arguments[1]), Path(arguments[2]))
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

