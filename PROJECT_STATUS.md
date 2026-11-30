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
- SetupHelper's current package-development guidance (updated for v6) confirms the package structure: version, executable setup script, gitHubInfo and services directory; installer must source IncludeHelpers and end through helper functions. Do not vendor SetupHelper itself.
- The package installer must support uninstall/restore and should not perform slow operations inline. The exact service-directory installation pattern is being checked against SetupHelper helpers.
- Victron's dbus-systemcalc-py dummybattery example is a direct reference for the basic battery-service path set and uses DbusDummyService. Existing Victron code should be reused instead of recreating D-Bus plumbing.
- Candidate JK decoder repository schweizp/jkbms_ble is GPL-3.0 and uses bluepy plus MQTT in its existing application. It is Raspberry Pi-oriented but its current code is not a suitable direct drop-in: MQTT and the bluepy dependency are coupled to its implementation. Do not copy/adapt GPL code into this project without an explicit licensing decision.
- BTInfoScreen source could not be found in the user's currently accessible GitHub repositories. Its BLE implementation must be located or inspected from a source the user makes available before claiming code reuse.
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
- Repository and main branch verified before this work.
- Documentation foundation committed.
- Additional BLE source/license research completed; no safe, verified drop-in BLE implementation or dependency strategy selected yet.
- No application code or installation has been created.
- Previous JkMonitor installation experiment on the test Pi encountered packaging/dependency issues; do not continue repairing that package as part of this project.

## Next step
Resolve the BLE implementation/source choice and the Venus OS dependency strategy, then create the smallest complete, installable first version rather than an incomplete or misleading package.