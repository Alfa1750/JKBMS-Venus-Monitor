# Project status

## Goal
Build a lightweight standalone JK-BMS monitor for Venus OS. Read the JK-BMS over Bluetooth LE and expose its measurement data through a Victron D-Bus battery service so it is visible as a battery monitor.

## Explicit safety boundary
Monitoring only: do not implement or publish CCL/DCL, CVL, DVCC control, or other charge-control signals. The effect on systemcalc and charger regulation must be validated on the test Pi before claiming no regulatory influence.

## Environment
- Test Raspberry Pi only for initial testing.
- Production camper Pi excluded without explicit approval.
- JK-BMS via BLE.

## BT Info Screen source findings
- Saved BT Info Screen configuration.yaml was inspected. It uses external ESPHome component `github://syssi/esphome-jk-bms@main`, `jk_bms_ble`, protocol `JK02_32S`, and `throttle: 5s`.
- Its configured values include voltage, current, power, SOC, min/max/average cell voltage, cell delta, cell 1-4 voltage, MOSFET temperature and temperature sensor 1.
- The migration-plan file confirms the decoder is external to BT Info Screen's own component ZIP; it must be inspected/ported separately. It is not already a native decoder in the BT Info Screen project.

## Upstream decoder inspection
- The upstream repository `syssi/esphome-jk-bms` was opened directly.
- The JK component source files inspected include `jk_bms_ble.cpp`, `jk_bms_ble.h`, protocol constants and a JK02_32S frame/test pair.
- The code includes BLE UUIDs 0xFFE0/0xFFE1, frame handling, command logic and decoding. The upstream test suite contains captured/faker frames and assertions for decoded values, providing a useful verification corpus.
- Upstream license file is Apache License 2.0. Before incorporating derivative source, preserve license and notices and mark modified files appropriately.
- The decoder is C++ and tied to ESPHome BLE/component APIs; it is not directly executable on Venus OS Python. We must port/adapt the protocol decoding logic and separately implement BLE transport in a Python-compatible way. Do not copy the whole ESPHome framework or command/control functions.
- Limit the adaptation to read-only monitoring fields. Exclude all command-write/configuration functionality from this project.

## Proposed minimal data/decoder scope
- Parse JK02_32S BLE frames and validate frame structure/checksum/length according to inspected upstream logic.
- Decode essential read-only values: total voltage, current, SOC, cell-voltage data, temperatures, and capacity data only if the supported packet format provides it reliably.
- Handle incomplete/invalid frames and BLE disconnect/reconnect.
- Use upstream captured test frames as decoder tests after adapting test fixtures appropriately and retaining attribution.

## D-Bus architecture
- Use Victron velib_python / VeDbusService and the Victron dummybattery example as reference.
- Expose only monitoring service paths, not control limits or DVCC signals.

## SetupHelper
- Installer package should have the expected package structure and use SetupHelper helper functions, not vendor SetupHelper itself.
- Installation and uninstall behavior must be reviewed before creating an installable package.

## Excluded
- Charger control, CCL/DCL/CVL, DVCC.
- MQTT/Node-RED dependency.
- Multi-BMS or multi-brand framework in first version.
- JkMonitor/dbus-serialbattery as project base.
- Hardware installs/builds/flash/service changes without explicit approval.

## Research and milestones
1. Inspect upstream JK decoder, protocol frame handling, tests and license (source review underway/partly completed).
2. Determine BLE transport approach compatible with Venus OS and its installed Python/system libraries.
3. Port/adapt only read-only protocol decoder logic, with license notices.
4. Implement minimal D-Bus service and SetupHelper package.
5. Test on test Pi only: BLE, service visibility, values, reconnects and startup.
6. Validate actual systemcalc/DVCC/regulation behavior.

## Current status
- BT Info Screen config and migration-plan inspected; syssi decoder source identified.
- Upstream frame assembly, checksum, JK02_32S offset handling and selected decoded fields reviewed.
- Reference dbus-serialbattery BLE transport uses Bleak, but its dependency is not assumed to be available or easy to install on Venus OS. No stack-reset behavior will be adopted.
- BLE_DECODER_DESIGN.md records findings and the unresolved transport compatibility decision.
- No application code or installation created. No device work performed.

## Next step
Resolve BLE transport compatibility (BlueZ/D-Bus versus verified lightweight dependency), then implement/test the read-only decoder using adapted upstream captured frames before the service layer.
- User reports a clean test Raspberry Pi running Venus OS 3.85 is now prepared. This allows targeted compatibility diagnostics; still no commands will be run remotely or installations performed by the assistant.
- Added VENUS_OS_385_PROBE.md with read-only checks for OS/Python modules/BlueZ adapter and Victron velib_python.

## First decoder utility milestone
- Added `src/jk_frame.py`: independent frame assembler and structural/checksum validation for 300-byte JK frames; handles fragmented notifications, noise, multiple frames and candidate resynchronization.
- Added synthetic unit-test cases in `tests/test_jk_frame.py`. They are authored but have not been run; synthetic frames are not captured BMS data.
- Field decoding, BLE transport, D-Bus service and installer are still not implemented. No device action.

## JK02_32S field-decoder milestone
- Added `src/jk02_32s.py` for read-only extraction of voltage/current/power, SOC, capacity, temperature, cell voltages/min/max/delta/indexes, balancing current/status, cycle count and SOH.
- Added synthetic decoder tests; tests remain unexecuted by design. These synthetic tests do not validate against a real captured frame.
- Added source-package initializer and attribution notice for field-layout adaptation from syssi/esphome-jk-bms (Apache-2.0).
- Runtime transport and D-Bus/SetupHelper integration remain unresolved pending the Venus OS 3.85 environment probe.

## Venus OS 3.85 compatibility probe results (user-provided)
- Python 3.12.15 at /usr/bin/python3; modules `dbus`, `gi`, `dbus_fast`, and `asyncio` are available; `bleak` is absent.
- BlueZ controller is present, powered and operating in central role; reported BlueZ version is 5.72.
- Victron `velib_python` directory and system D-Bus socket are present.
- The probe's BusyBox `head -30` command failed due to option syntax only; it did not affect other probe checks.
- This confirms the baseline for a native BlueZ D-Bus transport and Victron D-Bus service without assuming Bleak or installing dependencies. GATT behavior, permission/service behavior and systemcalc/regulation effects remain unverified.

## Restricted JK read-request milestone
- Added `src/jk_requests.py` with an allowlist-only builder for protocol requests 0x96 and 0x97; unsupported command values are rejected.
- Added synthetic request-frame tests. They have not been executed.
- BLE transport implementation is still pending; request framing is isolated from transport.

## Request frame structure review
- Reviewed the upstream command-frame structure: 20 bytes, preamble, register/address at byte 4, length at byte 5, payload bytes 6–18, checksum at byte 19.
- Corrected the local read-request builder to emit zero-length, zero-payload read requests for the allowlisted 0x96/0x97 registers. Synthetic tests updated; not executed.
- The ACK timing, BLE connection flow and request acceptance remain unverified on hardware.


## Corrected implementation inventory (2026-11-30)
- Frame assembler, JK02_32S decoder, and restricted read-request builder are present under `src/`, with synthetic test files under `tests/`.
- These tests are not executed. They do not prove BLE operation or decoder accuracy against a captured live frame.
- Direct BlueZ D-Bus transport scaffold is implemented in `src/bluez_transport.py`; it remains unverified and is not yet a production-ready reconnect loop. Device/service/characteristic selection was tightened to scope to the configured device and matching JK service.
- Remaining work: finish transport lifecycle and protocol freshness, application/service lifecycle, D-Bus measurement-only battery service, configuration hardening, SetupHelper installer/uninstaller, static review, and documentation. No installation, build, test run, or device operation has been performed.


## BLE transport scaffold (not validated)
- Added `src/bluez_transport.py` as an isolated direct-BlueZ D-Bus transport candidate, using dbus-fast, GATT discovery, notification handling, frame assembly and allowlisted 0x96/0x97 request writes only.
- Added minimal configuration loader and entry-point scaffold in `src/config.py` and `src/main.py`.
- This is an incomplete scaffold: notification callback/proxy behavior, GATT discovery timing, device addressing, permissions and all runtime behavior are unverified. The entry point currently logs measurements only; no Victron D-Bus publishing is wired.
- No tests, builds, installations, service starts or device operations were run.


## Transport review progress (2026-11-30)
- Static review found and corrected the discovery selection to avoid choosing a matching characteristic from another BLE device or unrelated service; the configured peripheral and JK service path are now used for scoping.
- Added a valid-frame freshness timestamp in the transport callback.
- This is still only static code review. No tests or runtime operations have been performed. The BLE transport scaffold is not yet suitable for installation.


## BLE lifecycle review (2026-11-30)
- Replaced one-shot transport loop with a reconnect-loop scaffold and session cleanup that stops notification attempts, disconnects the peripheral, drops the D-Bus connection reference, and clears frame assembly state.
- Still unverified: dbus-fast Properties signal wiring, permission model, GATT connect/disconnect semantics, request cadence and behavior on Venus OS. This code remains a scaffold; no tests or Pi operations.


## Measurement-only D-Bus service scaffold (2026-11-30)
- Added `src/dbus_service.py` using the target's Victron velib_python `VeDbusService` pattern and GLib scheduling. Paths are limited to identity/management, connection state and measurement/monitoring values (SOC, capacity, consumed Ah, voltage/current/power, temperature and cell statistics); no charge/discharge voltage/current limit, DVCC or control paths are published.
- Integrated D-Bus updates with the BLE transport callback in `src/main.py`, using a separate BLE worker thread and GLib main loop.
- This is unvalidated scaffold code. Service naming, API compatibility, update threading, D-Bus permissions and systemcalc interaction need test-Pi validation. No tests/build/install/device activity performed.


## Static review correction (2026-11-30)
- Corrected the dbus-fast PropertiesChanged handler signature in `src/bluez_transport.py`: the callback now receives the changed-properties dictionary and invalidated list, and unwraps the Value property safely.
- Static review continues to reveal integration risks, so this is not yet a release candidate. No test/build/installation or Pi activity.
