# JK-BMS Venus Monitor

A small standalone application for Venus OS that reads a JK-BMS over Bluetooth LE and publishes monitoring data through a Victron D-Bus battery service.

## Scope
- One JK-BMS over BLE.
- Minimal Python application.
- Battery voltage, current, power, SOC and other reliable monitoring values.
- D-Bus battery service using Victron velib_python as the initial reference.
- Initial development and testing on a separate test Raspberry Pi only.

## Safety boundary
Monitoring only: no charger-control functionality, CCL/DCL, CVL, DVCC control or other control signals. Actual behavior must be validated on the test system before any deployment beyond it.

## Package approach
The intended package is SetupHelper/PackageManager-compatible, including installation and uninstall handling. SetupHelper itself is not copied into this repository.

## BLE source status
The BTInfoScreen BLE implementation remains the preferred source to inspect for reuse, but it has not yet been located in the accessible repositories. The schweizp/jkbms_ble code was reviewed as a reference but not adopted due its GPL-3.0 license and coupled bluepy/MQTT implementation.

See [PROJECT_STATUS.md](PROJECT_STATUS.md) and [AGENTS.md](AGENTS.md) for scope, constraints, and current status.