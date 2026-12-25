import unittest
from pathlib import Path


class DiagnosticTests(unittest.TestCase):
    def test_rebuild_licensed_nrom(self):
        source = Path("fixtures/controller.py")
        self.assertTrue(source.is_file(), "missing NES diagnostic source")
        self.assertIn("# SPDX-License-Identifier: MIT", source.read_text().splitlines())
        self.assertTrue(Path("LICENSE").read_text().startswith("MIT License"))
        from fixtures.controller import image

        rom = image()
        self.assertEqual(rom[:16], b"NES\x1a\x01\x01" + bytes(10))
        self.assertEqual(len(rom), 16 + 16384 + 8192)
        self.assertEqual(rom[16 + 16384 - 4:16 + 16384 - 2], b"\x00\xc0")
        self.assertEqual(rom[16], 0x78)  # SEI at reset
        self.assertEqual(image(), rom)
