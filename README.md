# JK-BMS Venus Monitor

A standalone, lightweight Venus OS monitor for one JK-BMS over Bluetooth LE, publishing read-only measurement data through a Victron battery D-Bus service.

## Scope
- One JK-BMS, initial protocol JK02_32S.
- BLE transport candidate using BlueZ D-Bus (not yet validated).
- Read-only monitoring values; no CCL/DCL/CVL, DVCC or other charge-control paths.
- Venus OS 3.85 target, initial validation on a clean test Raspberry Pi only.
- No MQTT, Node-RED, dbus-serialbattery or Bleak dependency.

## Current implementation
- Frame assembler and checksum validation: `src/jk_frame.py`.
- JK02_32S decoder: `src/jk02_32s.py`.
- Restricted read-request builder: `src/jk_requests.py` (0x96 and 0x97 only).
- Direct BlueZ D-Bus transport scaffold with reconnect/freshness handling: `src/bluez_transport.py` (not runtime-tested).
- Configuration validation: `src/config.py`.
- Measurement-only D-Bus service scaffold: `src/dbus_service.py`.
- Application entry point: `src/main.py`.

## Important status
The code is a development scaffold, not an installable release. Tests are synthetic and have not been executed. BLE, D-Bus registration, systemcalc/regulation behavior, reconnects and SetupHelper packaging remain unvalidated. No test Pi operations have been performed.

## Safety and development rules
- Never publish charger-control signals.
- Never operate on the production camper Pi.
- Builds, tests, installation, service starts and device operations require explicit user approval.
- Do not claim that absence of control paths guarantees no influence on systemcalc or charger regulation until validated on the test Pi.

## Documentation
- [AGENTS.md](AGENTS.md) — project rules.
- [PROJECT_STATUS.md](PROJECT_STATUS.md) — current status and remaining work.
- [CHANGELOG.md](CHANGELOG.md) — milestone history.
- [BLE_DECODER_DESIGN.md](BLE_DECODER_DESIGN.md) — protocol and transport design.
- [DECODER_SCAFFOLD.md](DECODER_SCAFFOLD.md) — decoder limitations.
- [VENUS_OS_385_PROBE.md](VENUS_OS_385_PROBE.md) — environment probe.


## SetupHelper package work (pre-release)
Initial package files have been added (`version`, `gitHubInfo`, `setup`, `services/`, and `config.example.json`). This is still a development package, not ready for installation: SetupHelper automatic install behavior, service placement/path, config editing workflow and runtime compatibility must be verified before use. The service will create an empty-address config template on first launch and stop; the MAC must be configured before it can connect.


SetupHelper pre-release note: the setup script now explicitly invokes the documented `INSTALL_SERVICES` action after sourcing IncludeHelpers. This remains untested on Venus OS; do not install until package/service path and runtime lifecycle have been reviewed.


Application lifecycle note: a terminal exception escaping the BLE worker now requests GLib main-loop termination. This is a static code correction and has not been runtime-tested.


D-Bus review note: ProcessVersion reports `0.1.0`. The fixed service name is intended for a single monitor instance; DeviceInstance collisions and custom path consumption must be validated on the test Pi. TimeToGo remains unavailable (-1).


BLE transport static review: write mode is selected based on the characteristic's advertised write capabilities. This remains unverified on hardware.


BLE lifecycle static review: disconnect cleanup now tracks whether the connection was actually established before requesting Device1.Disconnect.


BLE write-mode follow-up: periodic polling now uses the same capability-selected mode as initial requests; still unverified at runtime.


Service configuration behavior: the run script creates a config template if absent and waits for a MAC-shaped address before launching Python. Configure `/data/etc/jk-bms-venus-monitor.json` and restart the service. This gate has not been runtime-tested.


D-Bus static review: consumed amp-hours now uses Victron's documented `/ConsumedAmphours` path. Runtime compatibility remains unverified.


SetupHelper install note: the setup script now explicitly requests both `INSTALL_FILES` and `INSTALL_SERVICES`. This is a static correction; package installation and service lifecycle are not yet tested.


SetupHelper note: the setup script uses SetupHelper's standard install/uninstall prompt and lifecycle mechanism (`standardPromptAndActions='yes'`). This has been checked against upstream guidance but remains unexecuted on Venus OS.


## Controlled test Pi handoff (2026-11-30)
The static-review pass is considered sufficient for an initial controlled installation attempt on the designated clean Venus OS 3.85 test Pi. This is not a release or runtime-validation claim. BLE, D-Bus, systemcalc/regulation behavior, service lifecycle and uninstall/config preservation remain to be verified. No installation or device operation has been performed; explicit user approval is required.


Current release package version: **v0.1.6** (prepared on branch `v0.1.6`). This project uses its own version sequence.

Version 0.1.1 includes a correction to await the asynchronous BlueZ characteristic flags getter. Version 0.1.2 adds explicit logging of BLE transport exceptions to expose the underlying reconnect failure. Version 0.1.3 fixes the D-Bus byte-array argument type used for BLE read requests.


## Confirmed functional milestone — v0.1.3 (2026-11-30)
**v0.1.3 is the confirmed functional fallback baseline.** The user tested it on Venus OS: it connects to the JK-BMS, receives live telemetry and appears as a battery on the Venus OS display.

> **Version 0.1.3 is frozen and must not be modified.** Keep this version as the known-working fallback. All further development starts at **0.1.4** or later.

Known limitation of 0.1.3: the BLE connection repeatedly disconnects and reconnects, triggering repeated audible connection beeps from the JK-BMS. The BLE lifecycle/request handling will be investigated against the user's BTInfoScreen project; the cause is not yet confirmed.


## v0.1.4 experiment
Development branch `v0.1.4` removes recurring 0x96/0x97 polling after the initial request sequence, relying on JK-BMS notifications while retaining the existing telemetry watchdog/reconnect handling. This is an untested stability experiment; the frozen 0.1.3 fallback remains unchanged.


## v0.1.4 — initial live test result (2026-11-30)
The user reports a positive initial test: JK-BMS connection beeps stopped and telemetry continued updating, including visible changes after connecting a charger. No reconnects were observed during these observations. This supports the reduced-polling experiment but is not yet a long-duration test.


## v0.1.5 — prepared update
- Voltage/current display formatting: 2 decimals; power: whole watts. This is display formatting only, not a change to raw measurement values.
- Individual cells and aggregate paths published in the `/Voltages/CellN` format, with count, sum, min, max and difference paths.
- This code update is not yet runtime-verified or installed. v0.1.4 remains the positively observed stability baseline; v0.1.3 remains frozen as fallback.


## v0.1.5 test results and v0.1.6 update
The user reports the v0.1.5 voltage/current formatting is working (example 13.41 V / 9.88 A), while individual cell voltages still do not appear in the detail view. Consumed Ah still sometimes shows excessive decimals. The previous TimeToGo display was malformed because the v0.1.5 service initialized it to -1 and never updated it.

v0.1.6 addresses consumed Ah formatting, TimeToGo publication and device identity. TimeToGo is estimated to empty only during discharge from remaining Ah and discharge current; otherwise the D-Bus value is set to the 864000-second maximum. The name from the JK type-0x03 device-info frame is published as the battery's custom name. This code is not yet runtime-validated.


## v0.1.6 — confirmed live test (2026-12-01)
After the user correctly confirmed the update installation (the Pi had initially remained on v0.1.5), the live test confirmed:
- Battery identity shown as **Boot 1 100Ah**.
- Consumed Ah shown with two decimals (42.08 Ah in screenshot).
- TimeToGo shown as **10d 0h** rather than malformed negative minutes.
- Dedicated **Cell Voltages** page entry visible.

The user reports all v0.1.6 changes are working. Positive live validation based on screenshots and user observation; no device operations performed by the assistant.
