"""Measurement-only Victron battery D-Bus service."""
from __future__ import annotations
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
        self.service_name = "com.victronenergy.battery.jkbmsmon"
        self.service = VeDbusService(self.service_name, register=False)
        for path, value in (
            ("/Mgmt/ProcessName", __file__),
            ("/Mgmt/ProcessVersion", "0.1.3"),
            ("/Mgmt/Connection", "Bluetooth LE JK-BMS"),
            ("/DeviceInstance", int(instance)),
            ("/ProductId", 0xB001),
            ("/ProductName", "JK-BMS Monitor"),
            ("/FirmwareVersion", 0),
            ("/HardwareVersion", 0),
            ("/Connected", 0),
            ("/CustomName", name),
            ("/Soc", 0),
            ("/Capacity", 0.0),
            ("/ConsumedAmphours", 0.0),
            ("/TimeToGo", -1),
            ("/Dc/0/Voltage", 0.0),
            ("/Dc/0/Current", 0.0),
            ("/Dc/0/Power", 0.0),
            ("/Dc/0/Temperature", 0.0),
            ("/System/MinCellVoltage", 0.0),
            ("/System/MaxCellVoltage", 0.0),
            ("/System/CellVoltageDeviation", 0.0),
        ):
            self.service.add_path(path, value)
        # Explicit registration after paths are added; VeDbusService defaults to auto-register.
        self.service.register()

    def update(self, measurements):
        def apply():
            m = measurements
            values = {
                "/Connected": 1,
                "/Soc": m.soc,
                "/Capacity": m.full_capacity_ah,
                "/ConsumedAmphours": max(0.0, m.full_capacity_ah - m.remaining_capacity_ah),
                "/Dc/0/Voltage": m.voltage,
                "/Dc/0/Current": m.current,
                "/Dc/0/Power": m.power,
                "/Dc/0/Temperature": m.mos_temperature_c if m.mos_temperature_c is not None else 0.0,
                "/System/MinCellVoltage": m.min_cell_voltage if m.min_cell_voltage is not None else 0.0,
                "/System/MaxCellVoltage": m.max_cell_voltage if m.max_cell_voltage is not None else 0.0,
                "/System/CellVoltageDeviation": m.delta_cell_voltage if m.delta_cell_voltage is not None else 0.0,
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

