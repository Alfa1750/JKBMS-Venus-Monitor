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
        self.cell_paths = []
        self.cell_count = 0
        for path, value, getter in (
            ("/Mgmt/ProcessName", __file__, None),
            ("/Mgmt/ProcessVersion", "0.1.5", None),
            ("/Mgmt/Connection", "Bluetooth LE JK-BMS", None),
            ("/DeviceInstance", int(instance), None),
            ("/ProductId", 0xB001, None),
            ("/ProductName", "JK-BMS Monitor", None),
            ("/FirmwareVersion", 0, None),
            ("/HardwareVersion", 0, None),
            ("/Connected", 0, None),
            ("/CustomName", name, None),
            ("/Soc", 0, None),
            ("/Capacity", 0.0, None),
            ("/ConsumedAmphours", 0.0, None),
            ("/TimeToGo", -1, None),
            ("/Dc/0/Voltage", 0.0, lambda p, v: "{:.2f}V".format(v)),
            ("/Dc/0/Current", 0.0, lambda p, v: "{:.2f}A".format(v)),
            ("/Dc/0/Power", 0.0, lambda p, v: "{:.0f}W".format(v)),
            ("/Dc/0/Temperature", 0.0, None),
            ("/System/NrOfCellsPerBattery", 0, None),
            ("/System/MinCellVoltage", 0.0, lambda p, v: "{:.3f}V".format(v)),
            ("/System/MaxCellVoltage", 0.0, lambda p, v: "{:.3f}V".format(v)),
            ("/System/CellVoltageDeviation", 0.0, lambda p, v: "{:.3f}V".format(v)),
        ):
            if getter is None:
                self.service.add_path(path, value)
            else:
                self.service.add_path(path, value, gettextcallback=getter)
        # Explicit registration after paths are added; VeDbusService defaults to auto-register.
        self.service.register()

    def _ensure_cell_paths(self, count):
        if self.cell_paths or count <= 0:
            return
        self.cell_count = count
        for i in range(1, count + 1):
            path = "/Voltages/Cell{}".format(i)
            self.service.add_path(path, 0.0, gettextcallback=lambda p, v: "{:.3f}V".format(v))
            self.cell_paths.append(path)
        for path, getter in (
            ("/Voltages/Sum", lambda p, v: "{:.2f}V".format(v)),
            ("/Voltages/Diff", lambda p, v: "{:.3f}V".format(v)),
            ("/Voltages/Min", lambda p, v: "{:.3f}V".format(v)),
            ("/Voltages/Max", lambda p, v: "{:.3f}V".format(v)),
        ):
            self.service.add_path(path, 0.0, gettextcallback=getter)

    def update(self, measurements):
        def apply():
            m = measurements
            cells = m.cell_voltages
            self._ensure_cell_paths(len(cells))
            values = {
                "/Connected": 1,
                "/Soc": m.soc,
                "/Capacity": m.full_capacity_ah,
                "/ConsumedAmphours": max(0.0, m.full_capacity_ah - m.remaining_capacity_ah),
                "/Dc/0/Voltage": m.voltage,
                "/Dc/0/Current": m.current,
                "/Dc/0/Power": m.power,
                "/Dc/0/Temperature": m.mos_temperature_c if m.mos_temperature_c is not None else 0.0,
                "/System/NrOfCellsPerBattery": len(cells),
                "/System/MinCellVoltage": m.min_cell_voltage if m.min_cell_voltage is not None else 0.0,
                "/System/MaxCellVoltage": m.max_cell_voltage if m.max_cell_voltage is not None else 0.0,
                "/System/CellVoltageDeviation": m.delta_cell_voltage if m.delta_cell_voltage is not None else 0.0,
            }
            for path, value in values.items():
                self.service[path] = value
            if self.cell_paths and len(cells) == self.cell_count:
                for path, voltage in zip(self.cell_paths, cells):
                    self.service[path] = voltage
                self.service["/Voltages/Sum"] = sum(cells)
                self.service["/Voltages/Diff"] = m.delta_cell_voltage if m.delta_cell_voltage is not None else 0.0
                self.service["/Voltages/Min"] = m.min_cell_voltage if m.min_cell_voltage is not None else 0.0
                self.service["/Voltages/Max"] = m.max_cell_voltage if m.max_cell_voltage is not None else 0.0
            return False
        GLib.idle_add(apply)

    def set_disconnected(self):
        def apply():
            self.service["/Connected"] = 0
            return False
        GLib.idle_add(apply)
