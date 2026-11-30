"""Standalone JK monitor entry point."""
from __future__ import annotations
import asyncio
import logging
import threading
from gi.repository import GLib

from .config import load_config
from .bluez_transport import BluezJKTransport
from .dbus_service import JKDbusService

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("jk-bms-monitor")


def main():
    config = load_config()
    if not config["address"]:
        raise RuntimeError("Set the JK-BMS Bluetooth MAC address in the configuration file.")
    dbus_service = JKDbusService(instance=config.get("instance", 0), name=config.get("device_name", "JK-BMS Monitor"))

    def received(data):
        dbus_service.update(data)

    def transport_worker():
        async def run():
            transport = BluezJKTransport(config["address"], received, config["adapter"], dbus_service.set_disconnected)
            try:
                await transport.run()
            finally:
                dbus_service.set_disconnected()
        try:
            asyncio.run(run())
        except Exception:
            log.exception("BLE transport terminated")

    thread = threading.Thread(target=transport_worker, name="jk-ble", daemon=True)
    thread.start()
    GLib.MainLoop().run()


if __name__ == "__main__":
    main()
