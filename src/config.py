"""Validated configuration for up to two independent JK-BMS devices."""
from __future__ import annotations

import json
import re
from pathlib import Path

CONFIG_PATH = Path("/data/etc/jk-bms-venus-monitor.json")
DEFAULTS = {
    "adapter": "hci0",
    "device_name": "JK-BMS Monitor",
}


def _validate_device(values, index, default_instance=None):
    if not isinstance(values, dict):
        raise ValueError(f"devices[{index}] must be a JSON object")

    address = values.get("address", "")
    if not isinstance(address, str):
        raise ValueError(f"devices[{index}].address must be a string")
    address = address.strip().upper()
    if not re.fullmatch(r"[0-9A-F]{2}(?::[0-9A-F]{2}){5}", address):
        raise ValueError(f"devices[{index}].address must be a valid Bluetooth MAC address")

    adapter = values.get("adapter", DEFAULTS["adapter"])
    if not isinstance(adapter, str) or not re.fullmatch(r"hci[0-9]+", adapter):
        raise ValueError(f"devices[{index}].adapter must be an hci device name such as hci0")

    if "instance" not in values and default_instance is None:
        raise ValueError(f"devices[{index}].instance must be set explicitly and be unique among Venus OS battery services")
    instance = values.get("instance", default_instance)
    if not isinstance(instance, int) or isinstance(instance, bool) or instance < 0:
        raise ValueError(f"devices[{index}].instance must be a non-negative integer")

    default_name = f"{DEFAULTS['device_name']} {index + 1}"
    device_name = values.get("device_name", default_name)
    if not isinstance(device_name, str) or not device_name.strip():
        raise ValueError(f"devices[{index}].device_name must be a non-empty string")

    return {
        "address": address,
        "adapter": adapter,
        "instance": instance,
        "device_name": device_name.strip(),
    }


def load_config(path=CONFIG_PATH):
    """Return one or two validated device configs.

    The legacy top-level single-device format remains supported so an
    existing v0.1.6 configuration can be upgraded without manual migration.
    """
    try:
        values = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        values = {}

    if not isinstance(values, dict):
        raise ValueError("configuration must be a JSON object")

    if "devices" in values:
        devices = values["devices"]
        if not isinstance(devices, list) or not 1 <= len(devices) <= 2:
            raise ValueError("devices must contain one or two JK-BMS entries")
        if values.get("address"):
            raise ValueError("use either the devices list or legacy top-level fields, not both")
        configs = [_validate_device(device, index) for index, device in enumerate(devices)]
    else:
        legacy = dict(DEFAULTS)
        legacy.update(values)
        legacy["instance"] = values.get("instance", 0)
        legacy["device_name"] = values.get("device_name", DEFAULTS["device_name"])
        configs = [_validate_device(legacy, 0, default_instance=0)]
        configs[0]["legacy_single"] = True

    addresses = [device["address"] for device in configs]
    if len(set(addresses)) != len(addresses):
        raise ValueError("each JK-BMS must have a different Bluetooth MAC address")

    instances = [device["instance"] for device in configs]
    if len(set(instances)) != len(instances):
        raise ValueError("each JK-BMS must have a different D-Bus DeviceInstance")

    return configs
