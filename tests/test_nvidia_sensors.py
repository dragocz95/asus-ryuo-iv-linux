import importlib.util
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("ryuo_lcd", Path(__file__).parents[1] / "ryuo-lcd.py")
ryuo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ryuo)


class NvidiaSensorsTests(unittest.TestCase):
    def test_converts_units_and_preserves_payload_types(self):
        with patch.object(ryuo.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, "42, 17, 30, 79.25, 2100\n")):
            self.assertEqual(ryuo.get_nvidia_sensors(), {
                "temperature": "42.0", "usage": 17, "load": 17,
                "fan": 30, "power": 79, "speed": 2100, "voltage": 0.0,
            })

    def test_unsupported_optional_fields_do_not_hide_temperature(self):
        with patch.object(ryuo.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, "45, 0, [N/A], N/A, 180\n")):
            sensors = ryuo.get_nvidia_sensors()
            self.assertEqual(sensors["temperature"], "45.0")
            self.assertEqual((sensors["fan"], sensors["power"]), (0, 0))

    def test_unavailable_or_invalid_reading_leaves_amd_path_available(self):
        for error in (FileNotFoundError(), subprocess.TimeoutExpired("nvidia-smi", 1),
                      subprocess.CalledProcessError(1, "nvidia-smi")):
            with self.subTest(error=type(error).__name__), patch.object(ryuo.subprocess, "run", side_effect=error):
                self.assertIsNone(ryuo.get_nvidia_sensors())
        for output in ("", "42, 17", "N/A, 0, 0, 0, 0", "nan, 0, 0, 0, 0", "999, 0, 0, 0, 0"):
            with self.subTest(output=output), patch.object(ryuo.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, output)):
                self.assertIsNone(ryuo.get_nvidia_sensors())


if __name__ == "__main__":
    unittest.main()
