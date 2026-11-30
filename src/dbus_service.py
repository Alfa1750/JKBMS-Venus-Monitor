"""Measurement-only Victron battery D-Bus service."""
from __future__ import annotations
import os
import platform
import sys
from gi.repository import GLib
from dbus.mainloop.glib import DBusGMainLoop

VELIB = "/opt/victronenergy/dbus-systemcalc-py/ext/velib_python"
if VELIB not in sys.path:
    sys.path.insert(0, VELIB)
from vedbus import VeDbusService


class JKDbusService:
    """Expose monitor measurements; deliberately no battery-control paths."""

    def __init__(self, instance=0, name="JK-BMS Monitor"):
        DBusGMainLoop(set_as_default=True)
        self.service = VeDbusService("com.victronenergy.battery.jkbmsmon", register=False)
        for path, value in (
            ("/Mgmt/ProcessName", __file__),
            ("/Mgmt/ProcessVersion", "development"),
            ("/Mgmt/Connection", "Bluetooth LE JK-BMS"),
            ("/DeviceInstance", int(instance)),
            ("/ProductId", 0),
            ("/ProductName", "JK-BMS Monitor"),
            ("/FirmwareVersion", 0),
            ("/HardwareVersion", 0),
            ("/Connected", 0),
            ("/CustomName", name),
            ("/Soc", None),
            ("/Capacity", None),
            ("/ConsumedAh", None),
            ("/TimeToGo", None),
            ("/Dc/0/Voltage", None),
            ("/Dc/0/Current", None),
            ("/Dc/0/Power", None),
            ("/Dc/0/Temperature", None),
            ("/System/MinCellVoltage", None),
            ("/System/MaxCellVoltage", None),
            ("/System/CellVoltageDeviation", None),
        ):
            self.service.add_path(path, value)
        # Explicit registration after paths are added; VeDbusService defaults to auto-register.\n        self.service.register()

    def update(self, measurements):
        def apply():
            m = measurements
            values = {
                "/Connected": 1,
                "/Soc": m.soc,
                "/Capacity": m.full_capacity_ah,
                "/ConsumedAh": max(0.0, m.full_capacity_ah - m.remaining_capacity_ah),
                "/Dc/0/Voltage": m.voltage,
                "/Dc/0/Current": m.current,
                "/Dc/0/Power": m.power,
                "/Dc/0/Temperature": m.mos_temperature_c,
                "/System/MinCellVoltage": m.min_cell_voltage,
                "/System/MaxCellVoltage": m.max_cell_voltage,
                "/System/CellVoltageDeviation": m.delta_cell_voltage,
            }
            for path, value in values.items():
                self.service[path] = value
            return False
        GLib.idle_add(apply)

    def set_disconnected(self):
        def apply():
            self.service["/Connected"] = 0
            return False
        GLib.idle_add(apply)
