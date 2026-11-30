"""Minimal runtime configuration."""
from __future__ import annotations
import json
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
    address = config.get("address", "").strip()
    if address and len(address.split(":")) != 6:
        raise ValueError("address must be a Bluetooth MAC address")
    return config
