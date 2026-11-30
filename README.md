# JK-BMS Venus Monitor

A small standalone application for Venus OS that reads a JK-BMS over Bluetooth LE and publishes monitoring data through a Victron D-Bus battery service.

## Scope
- One JK-BMS over BLE.
- Minimal Python application.
- Voltage, current, power, SOC and other reliable monitoring values.
- Victron D-Bus battery service.
- Test Raspberry Pi only for initial validation.

## BLE reference
BT Info Screen's saved configuration was inspected. It uses the external `syssi/esphome-jk-bms` ESPHome component, `jk_bms_ble`, protocol `JK02_32S`, throttled to 5 seconds. The BT Info Screen migration plan confirms the protocol decoder itself is external and has not been migrated into the project's own code. Upstream decoder inspection and license review are underway before any port.

## Safety boundary
Monitoring only: no charger-control functionality, CCL/DCL, CVL, DVCC control or other control signals. Actual behavior must be validated on the test system.

## Package approach
The intended package is SetupHelper/PackageManager-compatible, with installation and uninstall handling. SetupHelper itself is not copied into this repository.

See [PROJECT_STATUS.md](PROJECT_STATUS.md) and [AGENTS.md](AGENTS.md).