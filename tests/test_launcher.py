"""Unit tests for ppsspp-uhd-launcher."""

from __future__ import annotations

import tempfile
import unittest
import zipfile
from pathlib import Path

from src.ini_tuner import apply_ini_settings, apply_preset_to_ini
from src.iso_scanner import extract_zip_isos, scan_isos
from src.presets import build_graphics_settings


class TestPresetsAndIniTuner(unittest.TestCase):
    def test_builds_uhd_120_vulkan_settings(self) -> None:
        settings = build_graphics_settings("uhd-120", "vulkan")
        self.assertEqual(settings["InternalResolution"], "8")
        self.assertEqual(settings["ForceMaxEmulatedFPS"], "120")
        self.assertEqual(settings["GraphicsBackend"], "3")

    def test_preserves_unrelated_ini_sections_and_creates_backup(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ini = Path(tmp) / "ppsspp.ini"
            ini.write_text("[General]\nEnableCheats = True\n[Graphics]\nInternalResolution = 1\n", encoding="utf-8")

            _, backup = apply_preset_to_ini("uhd-60", "direct3d11", ini_override=str(ini))
            self.assertIsNotNone(backup)
            self.assertTrue(backup.exists())

            updated = ini.read_text(encoding="utf-8")
            self.assertIn("EnableCheats = True", updated)
            self.assertIn("InternalResolution = 8", updated)
            self.assertIn("GraphicsBackend = 2", updated)

    def test_creates_new_ini_when_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ini = Path(tmp) / "nested" / "ppsspp.ini"
            backup = apply_ini_settings(ini, {"InternalResolution": "8"})
            self.assertIsNone(backup)
            self.assertIn("InternalResolution = 8", ini.read_text(encoding="utf-8"))


class TestIsoScanner(unittest.TestCase):
    def test_scans_iso_and_cso_only(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Tekken6.iso").write_bytes(b"0" * 1024)
            (root / "GodOfWar.cso").write_bytes(b"0" * 2048)
            (root / "notes.txt").write_text("ignore", encoding="utf-8")

            games = scan_isos(root)
            self.assertEqual([g.title for g in games], ["GodOfWar", "Tekken6"])

    def test_extracts_iso_from_zip_safely(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            zpath = root / "game.zip"
            with zipfile.ZipFile(zpath, "w") as zf:
                zf.writestr("nested/Tekken6.iso", b"ISO_DATA")
                zf.writestr("readme.txt", b"ignore")

            extracted = extract_zip_isos(zpath, root)
            self.assertEqual(len(extracted), 1)
            self.assertEqual(extracted[0].name, "Tekken6.iso")
            self.assertEqual(extracted[0].read_bytes(), b"ISO_DATA")


if __name__ == "__main__":
    unittest.main()
