"""Tests for the patcher's pure data and sector-code helpers."""

import importlib.util
from pathlib import Path
import unittest

MODULE = Path(__file__).parents[1] / "src" / "ctr_oxide_station_patch.py"
SPEC = importlib.util.spec_from_file_location("ctr_patch", MODULE)
assert SPEC and SPEC.loader
ctr_patch = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ctr_patch)


class PatchTests(unittest.TestCase):
    def test_only_unlock_byte_changes(self):
        changed = [
            i
            for i, (before, after) in enumerate(
                zip(ctr_patch.BEFORE, ctr_patch.AFTER)
            )
            if before != after
        ]
        self.assertEqual(changed, [6])
        self.assertEqual(ctr_patch.BEFORE[6:8], b"\xfe\xff")
        self.assertEqual(ctr_patch.AFTER[6:8], b"\xff\xff")

    def test_sector_regeneration_is_stable(self):
        sector = bytearray(ctr_patch.SECTOR_SIZE)
        sector[:12] = ctr_patch.SYNC
        sector[12:16] = b"\x00\x02\x00\x02"
        sector[16:24] = b"\x01\x00\x08\x00\x01\x00\x08\x00"
        for index in range(2048):
            sector[24 + index] = (index * 37 + 11) & 0xFF
        ctr_patch.regenerate_mode2_form1(sector)
        first = bytes(sector)
        ctr_patch.regenerate_mode2_form1(sector)
        self.assertEqual(bytes(sector), first)

    def test_form2_is_rejected(self):
        sector = bytearray(ctr_patch.SECTOR_SIZE)
        sector[:12] = ctr_patch.SYNC
        sector[15] = 2
        sector[18] = 0x20
        with self.assertRaisesRegex(ValueError, "Form 2"):
            ctr_patch.regenerate_mode2_form1(sector)


if __name__ == "__main__":
    unittest.main()

