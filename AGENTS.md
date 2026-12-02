# Project rules — JK-BMS Venus Monitor

## Purpose
Create a small, standalone Venus OS application that reads a JK-BMS over Bluetooth LE and publishes monitoring data as a Victron D-Bus battery service.

## Safety and scope
- Development and testing must initially be limited to the designated test Raspberry Pi.
- Never alter the camper's production Raspberry Pi without the user's explicit approval.
- Never start installations, builds, flashes, services, background processes, or make changes to equipment without explicit user approval.
- Do not publish charger-control or BMS-control functionality: no charge/discharge current limits (CCL/DCL), voltage limits (CVL), DVCC control, or other control signals.
- Verify the service's behavior on the target Venus OS version before claiming it cannot influence regulation.

## Technical direction
- JK-BMS BLE is the data source.
- Investigate and reuse the proven BLE approach/decoder from the user's BTInfoScreen project only after inspecting its actual code.
- Prefer a compact Python implementation.
- Use Victron's velib_python / VeDbusService as the initial D-Bus implementation reference.
- Study dbus-serialbattery only as a reference for relevant D-Bus conventions and paths; it is not the codebase or dependency.
- The confirmed v0.1.6 baseline supports one JK-BMS. Version v0.1.7 is explicitly authorized to extend this to two independent JK-BMS devices; see `V0.1.7_MULTI_BMS_PLAN.md`.
- Keep v0.1.7 focused on exactly two BMS devices; do not introduce a broad compatibility framework or elaborate configuration/UI.
- No MQTT, Node-RED dependency or dbus-serialbattery dependency.

## Workflow
- Before changes, inspect the repository, branch, and current contents and read applicable project documentation.
- Keep PROJECT_STATUS.md and CHANGELOG.md up to date as work progresses.
- Make bounded changes and explain what was changed.
- After every GitHub change/commit, verify the commit and reread the changed files.
- Do not switch to a different workflow/tooling environment if the direct GitHub connection is unavailable; report the limitation.


## Version baseline and milestone protection
- **Version 0.1.3 is the confirmed functional fallback baseline.** The user tested it on Venus OS: it connects to the JK-BMS, receives telemetry, and appears as a battery on the Venus OS display.
- **Do not modify version 0.1.3 in any way.** Treat its release code/package state as immutable; it is the known-working fallback.
- All future development and changes must start as version **0.1.4 or later**, never overwrite or amend 0.1.3.
- The 0.1.3 limitation is repeated BLE disconnect/reconnect cycles (with repeated audible BMS connection beeps). This is the issue to investigate and solve in later versions.


## Version 0.1.6 protection and v0.1.7 scope
- Branch `recovery-v0.1.6` is the protected recovery baseline. Never commit changes to it.
- All v0.1.7 development takes place on `main`, starting from the exact v0.1.6 baseline.
- v0.1.7 is authorized to support two independent JK-BMS devices. Preserve all existing read-only and safety boundaries.
- Follow `V0.1.7_MULTI_BMS_PLAN.md` for required isolation, unique D-Bus identities/instances and validation criteria.
