"""Minimal runtime configuration."""
from __future__ import annotations
import json
import re
from pathlib import Path

CONFIG_PATH = Path("/data/etc/jk-bms-venus-monitor.json")
DEFAULTS = {"address": "", "adapter": "hci0", "device_name": "JK-BMS Monitor"}


def load_config(path=CONFIG_PATH):
    try:
        values = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        values = {}
    if not isinstance(values, dict):
        raise ValueError("configuration must be a JSON object")
    config = dict(DEFAULTS)
    config.update(values)
    address = config.get("address", "")
    if not isinstance(address, str):
        raise ValueError("address must be a string")
    address = address.strip().upper()
    if address and not re.fullmatch(r"[0-9A-F]{2}(?::[0-9A-F]{2}){5}", address):
        raise ValueError("address must be a valid Bluetooth MAC address")
    config["address"] = address
    adapter = config.get("adapter", "hci0")
    if not isinstance(adapter, str) or not re.fullmatch(r"hci[0-9]+", adapter):
        raise ValueError("adapter must be an hci device name such as hci0")
    config["adapter"] = adapter
    instance = config.get("instance", 0)
    if not isinstance(instance, int) or isinstance(instance, bool) or instance < 0:
        raise ValueError("instance must be a non-negative integer")
    config["instance"] = instance
    device_name = config.get("device_name", DEFAULTS["device_name"])
    if not isinstance(device_name, str) or not device_name.strip():
        raise ValueError("device_name must be a non-empty string")
    config["device_name"] = device_name.strip()
    return config
