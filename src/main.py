"""Standalone dual-device JK monitor entry point."""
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
DBUS_SERVICE_PREFIX = "com.victronenergy.battery.jkbmsmon"


def _service_name(config):
    if config.get("legacy_single"):
        # Keep the existing v0.1.6 D-Bus identity for legacy single-device configs.
        return DBUS_SERVICE_PREFIX
    # A stable MAC-derived suffix gives each physical BMS its own bus name.
    suffix = config["address"].replace(":", "").lower()
    return f"{DBUS_SERVICE_PREFIX}_{suffix}"


def main():
    configs = load_config()
    services = []

    # Register all battery services before starting BLE workers. A registration
    # failure therefore prevents a partially initialized multi-device monitor.
    for config in configs:
        service = JKDbusService(
            instance=config["instance"],
            name=config["device_name"],
            service_name=_service_name(config),
        )
        services.append((config, service))

    main_loop = GLib.MainLoop()

    async def run_device(config, dbus_service):
        address = config["address"]
        while True:
            transport = BluezJKTransport(
                address,
                dbus_service.update,
                config["adapter"],
                dbus_service.set_disconnected,
                dbus_service.set_bms_name,
            )
            try:
                await transport.run()
            except asyncio.CancelledError:
                raise
            except Exception:
                # A terminal failure for one device must not stop the other BMS.
                log.exception("BLE worker terminated for JK-BMS %s; restarting its transport", address)
            finally:
                dbus_service.set_disconnected()
            # Also recover if run() ever returns unexpectedly instead of entering
            # its own reconnect loop. The other device task remains unaffected.
            await asyncio.sleep(5)

    async def run_all_devices():
        await asyncio.gather(
            *(run_device(config, service) for config, service in services)
        )
        # Only quit the application when every device worker has terminated.
        GLib.idle_add(main_loop.quit)

    def transport_worker():
        try:
            asyncio.run(run_all_devices())
        except Exception:
            log.exception("BLE worker supervisor terminated")
            GLib.idle_add(main_loop.quit)

    thread = threading.Thread(target=transport_worker, name="jk-ble-supervisor", daemon=True)
    thread.start()
    main_loop.run()


if __name__ == "__main__":
    main()
