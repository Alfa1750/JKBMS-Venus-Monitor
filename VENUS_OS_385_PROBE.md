# Venus OS 3.85 — read-only compatibility probe

This probe only reads system information. It does not install packages, change configuration, start services, or connect to a JK-BMS.

Run the commands below over SSH on the clean test Pi and paste the complete output back.

```sh
echo '=== Venus OS ==='
cat /etc/os-release 2>/dev/null
cat /opt/victronenergy/version 2>/dev/null
uname -a

echo '=== Python ==='
python3 --version
command -v python3
python3 - <<'PY'
import sys
print("executable:", sys.executable)
print("version:", sys.version)
mods = ["dbus", "gi", "bleak", "dbus_fast", "asyncio"]
for name in mods:
    try:
        m = __import__(name)
        print(name, "OK", getattr(m, "__file__", "(built-in)"))
    except Exception as e:
        print(name, "UNAVAILABLE", repr(e))
PY

echo '=== Bluetooth tools / adapter ==='
command -v bluetoothctl
bluetoothctl list
bluetoothctl show

echo '=== BlueZ daemon ==='
bluetoothd --version 2>/dev/null
ps | grep '[b]luetoothd'

echo '=== Victron velib_python ==='
ls -ld /opt/victronenergy/dbus-systemcalc-py/ext/velib_python 2>/dev/null
ls /opt/victronenergy/dbus-systemcalc-py/ext/velib_python 2>/dev/null | head -30

echo '=== D-Bus service and runtime ==='
ls -l /var/run/dbus/system_bus_socket 2>/dev/null
```

## Interpretation
This is intended to establish the Python runtime, BlueZ controller/daemon availability, installed bindings and Victron D-Bus library path before choosing the transport. No result should be treated as confirmation of BLE GATT connectivity to the JK-BMS yet.
