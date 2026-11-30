# Project status

## Goal
Build a lightweight standalone JK-BMS monitor for Venus OS. Read the JK-BMS over Bluetooth LE and expose its measurement data through a Victron D-Bus battery service so it is visible as a battery monitor.

## Explicit safety boundary
This is intended as a monitoring service, not a BMS control service. Do not implement or publish CCL/DCL, CVL, DVCC control, or other charge-control signals. The exact effect of the service on systemcalc and charger regulation must be validated on the test Pi and the target Venus OS version before making any safety claim.

## Initial environment
- Test Raspberry Pi with Venus OS only.
- Production camper Pi excluded unless the user explicitly authorizes testing there.
- JK-BMS, BLE.

## Architecture direction
1. JK-BMS BLE data reception and decoder.
2. D-Bus battery-service registration and updates.

Use Victron velib_python / VeDbusService and a Victron battery-service example as the D-Bus reference. dbus-serialbattery is reference-only, not a dependency or project base.

## BLE source findings: BT Info Screen
- The BT Info Screen configuration.yaml saved in the user's Library was directly inspected.
- It explicitly uses the external ESPHome component `github://syssi/esphome-jk-bms@main`, component `jk_bms_ble`.
- Its JK configuration is `protocol_version: JK02_32S` and `throttle: 5s`.
- The config exposes total voltage, current, power, SOC, min/max/average cell voltage, cell delta, cell 1-4 voltages, MOSFET temperature and temperature sensor 1.
- The migration plan for BT Info Screen explicitly notes that the JK decoder is not in the project's own component ZIP: it comes from the external `jk_bms_ble` component and needs to be examined/ported separately; it should not be assumed to have already been ported into the ESP-IDF project.
- Therefore BT Info Screen is an important verified reference, but it does not mean that a native Python BLE decoder already exists in that project. The upstream syssi decoder is the actual protocol implementation source used by the configuration.
- The upstream syssi/esphome-jk-bms repository contains the component implementation and protocol/frame tests. Its license and exact relevant files must be checked before porting/adapting code into this Python/Venus OS project.
- No decoder code has been ported yet.

## Initial data scope
- Battery voltage, current and power
- SOC
- Temperature and useful cell-voltage data if reliably supported
- Connection loss handling and reconnection
- Startup/service behavior on Venus OS

## Out of scope
- Charger control and charge/discharge limits
- CCL/DCL/CVL, DVCC control
- MQTT and Node-RED dependency
- Multi-BMS support and broad multi-brand framework
- Elaborate UI/configuration
- Installing or repairing JkMonitor/dbus-serialbattery as the project basis

## SetupHelper research
- Package-development guidance indicates package structure with version, executable setup, gitHubInfo and services; installer should use SetupHelper helper functions, not vendor SetupHelper itself.
- Installation and uninstall handling must be designed and inspected before making an installer.

## Victron D-Bus
- Victron dbus-systemcalc-py dummybattery is the initial service-path reference.
- Use existing Victron velib_python / VeDbusService conventions rather than recreating the D-Bus framework.

## Other BLE library research
- schweizp/jkbms_ble was reviewed but not adopted: GPL-3.0 and its current bluepy/MQTT coupling make it unsuitable as a drop-in for this project.
- aiobmsble is not selected; the previous installation experiment had dependency/build complications.

## Research and milestones
1. Inspect BT Info Screen's JK component usage and migration notes (done from saved source files).
2. Inspect upstream syssi jk_bms_ble decoder, protocol frame handling, tests and license (in progress).
3. Identify the smallest safe Python BLE transport/decoder implementation suitable for Venus OS.
4. Define minimal D-Bus service and safety boundaries.
5. Implement a minimal prototype.
6. Test only on test Pi: BLE data, service visibility, values, reconnects and startup.
7. Validate behavior regarding systemcalc/DVCC/charger regulation.

## Current status
- Documentation foundation and earlier research commits exist.
- BT Info Screen configuration and migration-plan files from the user's Library were inspected.
- Confirmed BT Info Screen uses syssi's external JK-BMS ESPHome component, protocol JK02_32S, throttled at 5s.
- No application code or installation created.
- No device work performed.

## Next step
Inspect the upstream jk_bms_ble decoder implementation, protocol frame structures, supported fields, tests and license, then determine a compact port/adaptation strategy.