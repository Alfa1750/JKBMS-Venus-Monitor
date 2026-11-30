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

## References
- The BLE implementation in the user's BTInfoScreen project (inspect the actual source before reuse; source is not yet located in accessible repositories).
- Victron velib_python / VeDbusService and the dbus-systemcalc-py dummybattery example.
- dbus-serialbattery for selective reference only; it is not the project's base or dependency.
- SetupHelper package conventions; SetupHelper itself is not copied into this repository.

See [PROJECT_STATUS.md](PROJECT_STATUS.md) and [AGENTS.md](AGENTS.md) for the agreed scope and workflow.
