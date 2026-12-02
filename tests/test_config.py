import json
import tempfile
import unittest
from pathlib import Path

from src.config import load_config


class ConfigTests(unittest.TestCase):
    def load_values(self, values):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.json"
            path.write_text(json.dumps(values), encoding="utf-8")
            return load_config(path)

    def test_loads_legacy_v016_single_device_config(self):
        devices = self.load_values({
            "address": "aa:bb:cc:dd:ee:01",
            "adapter": "hci0",
            "instance": 4,
            "device_name": "House Battery",
        })
        self.assertEqual(len(devices), 1)
        self.assertEqual(devices[0]["address"], "AA:BB:CC:DD:EE:01")
        self.assertEqual(devices[0]["instance"], 4)
        self.assertEqual(devices[0]["device_name"], "House Battery")
        self.assertTrue(devices[0]["legacy_single"])

    def test_loads_two_independent_devices(self):
        devices = self.load_values({
            "devices": [
                {"address": "AA:BB:CC:DD:EE:01", "instance": 2},
                {"address": "AA:BB:CC:DD:EE:02", "instance": 3},
            ]
        })
        self.assertEqual(len(devices), 2)
        self.assertEqual([device["instance"] for device in devices], [2, 3])
        self.assertEqual([device["adapter"] for device in devices], ["hci0", "hci0"])

    def test_rejects_duplicate_bluetooth_addresses(self):
        with self.assertRaisesRegex(ValueError, "different Bluetooth MAC"):
            self.load_values({
                "devices": [
                    {"address": "AA:BB:CC:DD:EE:01", "instance": 0},
                    {"address": "aa:bb:cc:dd:ee:01", "instance": 1},
                ]
            })

    def test_rejects_duplicate_device_instances(self):
        with self.assertRaisesRegex(ValueError, "different D-Bus DeviceInstance"):
            self.load_values({
                "devices": [
                    {"address": "AA:BB:CC:DD:EE:01", "instance": 1},
                    {"address": "AA:BB:CC:DD:EE:02", "instance": 1},
                ]
            })

    def test_requires_explicit_instances_for_new_devices_config(self):
        with self.assertRaisesRegex(ValueError, "set explicitly"):
            self.load_values({
                "devices": [
                    {"address": "AA:BB:CC:DD:EE:01"},
                    {"address": "AA:BB:CC:DD:EE:02", "instance": 1},
                ]
            })

    def test_rejects_empty_or_more_than_two_devices(self):
        for devices in ([], [{ "address": "AA:BB:CC:DD:EE:01" }] * 3):
            with self.subTest(devices=devices):
                with self.assertRaisesRegex(ValueError, "one or two"):
                    self.load_values({"devices": devices})

    def test_rejects_mixed_legacy_and_devices_configuration(self):
        with self.assertRaisesRegex(ValueError, "either the devices list"):
            self.load_values({
                "address": "AA:BB:CC:DD:EE:01",
                "devices": [{"address": "AA:BB:CC:DD:EE:02"}],
            })


if __name__ == "__main__":
    unittest.main()
