import unittest
from pathlib import Path
from unittest.mock import patch

from modules.igi2_converter_bridge import build_mef_export_command, find_igi2conv


class ConverterBridgeTests(unittest.TestCase):
    def test_builds_argument_list_without_shell(self):
        command = build_mef_export_command(
            Path("C:/Tools/igi2conv.exe"),
            Path("C:/Game Folder/environment/model.mef"),
            Path("C:/Exports/model.obj"),
        )
        self.assertEqual(command[1:3], ["mef", "export"])
        self.assertTrue(command[-3].lower().endswith("model.mef"))
        self.assertEqual(command[-2], "-o")
        self.assertTrue(command[-1].endswith("model.obj"))

    def test_rejects_non_environment_model(self):
        with self.assertRaises(ValueError):
            build_mef_export_command("igi2conv.exe", "models/character.mef", "out.obj")

    def test_rejects_non_model_extension(self):
        with self.assertRaises(ValueError):
            build_mef_export_command("igi2conv.exe", "objects.qvm", "out.obj")

    def test_rejects_overwriting_source(self):
        with self.assertRaises(ValueError):
            build_mef_export_command("igi2conv.exe", "environment/model.mef", "environment/model.mef")

    def test_detects_converter_in_game_root(self):
        with patch("modules.igi2_converter_bridge.Path.is_file", return_value=True):
            result = find_igi2conv("C:/IGI2")
        self.assertIsNotNone(result)
        self.assertTrue(str(result).lower().endswith("igi2conv.exe"))


if __name__ == "__main__":
    unittest.main()
