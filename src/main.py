"""Application entry point placeholder pending the D-Bus service integration."""
from __future__ import annotations
import asyncio
import logging
from .config import load_config
from .bluez_transport import BluezJKTransport

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("jk-bms-monitor")


async def main():
    config = load_config()
    if not config["address"]:
        raise RuntimeError("Set the JK-BMS Bluetooth MAC address in the configuration file.")
    # Temporary sink: D-Bus publishing is deliberately not yet wired.
    def received(data):
        log.info("Received valid JK frame: SOC=%s voltage=%s current=%s",
                 data.soc, data.voltage, data.current)
    transport = BluezJKTransport(config["address"], received, config["adapter"])
    await transport.run()


if __name__ == "__main__":
    asyncio.run(main())
