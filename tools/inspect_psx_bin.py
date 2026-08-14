#!/usr/bin/env python3
"""Read-only inspection of a raw PlayStation ISO9660 BIN."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import struct

SECTOR_SIZE = 2352
SYNC = bytes.fromhex("00FFFFFFFFFFFFFFFFFFFF00")


def user_data(handle, logical_block: int) -> bytes:
    handle.seek(logical_block * SECTOR_SIZE)
    sector = handle.read(SECTOR_SIZE)
    if len(sector) != SECTOR_SIZE or sector[:12] != SYNC:
        raise ValueError(f"invalid raw sector at LBA {logical_block}")
    mode = sector[15]
    if mode == 1:
        return sector[16:2064]
    if mode == 2:
        return sector[24:2072]
    raise ValueError(f"unsupported sector mode {mode}")


def u32(data: bytes, offset: int) -> int:
    return struct.unpack_from("<I", data, offset)[0]


def record_name(record: bytes) -> str:
    raw = record[33 : 33 + record[32]]
    if raw == b"\x00":
        return "."
    if raw == b"\x01":
        return ".."
    return raw.decode("ascii", "replace").split(";")[0]


def walk(handle, lba: int, size: int, prefix: str = "") -> None:
    data = b"".join(
        user_data(handle, lba + i)
        for i in range((size + 2047) // 2048)
    )[:size]
    position = 0
    while position < len(data):
        length = data[position]
        if not length:
            position = ((position // 2048) + 1) * 2048
            continue
        record = data[position : position + length]
        name = record_name(record)
        extent, file_size, flags = u32(record, 2), u32(record, 10), record[25]
        if name not in (".", ".."):
            path = f"{prefix}/{name}"
            print(
                f"{'DIR ' if flags & 2 else 'FILE'} "
                f"{extent:7d} {file_size:9d} {path}"
            )
            if flags & 2:
                walk(handle, extent, file_size, path)
        position += length


def inspect(path: Path) -> None:
    digest = hashlib.md5()
    with path.open("rb") as handle:
        first = handle.read(SECTOR_SIZE)
        size = path.stat().st_size
        print(f"bytes {size} sectors {size // SECTOR_SIZE}")
        print(f"sector_mode {first[15]} sync {first[:12].hex()}")
        handle.seek(0)
        while chunk := handle.read(8 * 1024 * 1024):
            digest.update(chunk)
        print(f"md5 {digest.hexdigest()}")
        descriptor = user_data(handle, 16)
        volume = descriptor[40:72].decode("ascii", "replace").strip()
        print(f"pvd {descriptor[:7]!r} volume {volume}")
        root = descriptor[156 : 156 + descriptor[156]]
        walk(handle, u32(root, 2), u32(root, 10))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Inspect a raw PlayStation ISO9660 BIN."
    )
    parser.add_argument("image", type=Path)
    inspect(parser.parse_args().image)


if __name__ == "__main__":
    main()

