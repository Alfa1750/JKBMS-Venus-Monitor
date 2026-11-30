# Project status

## Goal
Build a lightweight standalone JK-BMS monitor for Venus OS. Read the JK-BMS using Bluetooth LE and expose its measurement data through a Victron D-Bus battery service so it is visible as a battery monitor.

## Explicit safety boundary
This is intended as a monitoring service, not a BMS control service. Do not implement or publish CCL/DCL, CVL, DVCC control, or other charge-control signals. The exact effect of the service on systemcalc and charger regulation must be validated on the test Pi and the target Venus OS version before making any safety claim.

## Initial environment
- Test Raspberry Pi with Venus OS only.
- Production camper Pi excluded unless the user explicitly authorizes testing there.
- JK-BMS, BLE.

## Architecture direction
Initially investigate a single compact Python application:
1. BLE connection, data reception and decoding.
2. D-Bus battery-service registration and data updates.

Use Victron velib_python / VeDbusService and a Victron battery-service example as the starting point for D-Bus. Study dbus-serialbattery selectively as reference material only; do not install it or use it as the project base.

## Initial data scope
- Battery voltage
- Battery current
- Battery power (if derived or available)
- State of charge
- Temperature and other useful monitoring values where reliably available
- Connection loss handling and reconnection
- Startup/service behavior on Venus OS

## Out of scope for first version
- Charger control and charge/discharge limits
- CCL/DCL/CVL, DVCC control
- MQTT and Node-RED dependency
- Multi-BMS support
- Support for multiple BMS brands
- Elaborate UI/configuration
- Installing or repairing JkMonitor/dbus-serialbattery as the project basis

## Research findings (2026-11-30)
- SetupHelper package convention checked against upstream PackageDevelopmentGuidelines and the user's prior SetupHelper v9.7 reference. A package needs version, executable setup, gitHubInfo and a services directory. Do not vendor SetupHelper itself.
- Our prior VantourerDisplayBridge setup script is a useful project-local reference for preflight checks, guarded install failure behavior and service installation via endScript.
- Victron's dbus-systemcalc-py dummybattery example and velib_python/VeDbusService are identified as promising existing D-Bus starting points. Use existing Victron software rather than inventing the D-Bus implementation.
- BTInfoScreen source could not be found in the user's currently accessible GitHub repositories (VantourerDisplayBridge and VictronDisplay7 were checked as available projects). Its BLE implementation must be located or inspected from a source the user makes available before claiming code reuse.
- aiobmsble is a potential external BLE library, but the prior JkMonitor experiment encountered pip/native build dependency problems (dbus-fast metadata/build). Avoid a pip-based installation dependency until its Venus OS compatibility is verified.

## Research and milestones
1. Inspect the BTInfoScreen BLE implementation and decoder (source still needs locating).
2. Inspect Victron velib_python battery-service examples and required D-Bus paths.
3. Review dbus-serialbattery selectively for useful conventions.
4. Investigate existing JK-BMS BLE libraries/protocol implementations and licensing/dependency compatibility.
5. Define the minimal D-Bus service and verify safety boundaries.
6. Implement a minimal prototype.
7. Test on the test Pi: BLE data, service visibility, values, reconnects and startup.
8. Validate behavior regarding systemcalc/DVCC/charger regulation.

## Current status
- Repository created and confirmed accessible via the direct GitHub connection.
- Initial project scope and architecture agreed.
- Documentation foundation committed.
- No application code or installation has been created.
- Previous JkMonitor installation experiment on the test Pi encountered packaging/dependency issues; do not continue repairing that package as part of this project.

## Next step
Continue research into JK BLE code/library choices and a SetupHelper-compatible package dependency strategy before committing the first functional version.
