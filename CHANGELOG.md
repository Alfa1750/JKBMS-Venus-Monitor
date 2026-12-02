# Changelog

## 2026-12-02 — BLE/HCI connection failure diagnostics documented

- Added `BLE_DIAGNOSTIC_2026-12-02.md` to capture the user's read-only test-Pi observations for both JK-BMS devices, the v0.1.7 BlueZ connection failures, Cypress UART controller identification, kernel HCI errors and dbus-ble-sensors 0.35 inspection.
- Confirmed observations include both BMS devices visible in BlueZ but disconnected, D-Bus battery service registration, repeated `le-connection-abort-by-local`, and kernel `hci0` timeouts/HCI frame errors.
- Recorded dbus-ble-sensors 0.35 raw-HCI scan-control symbols and `ContinuousScan=0`. The binary inspection does not establish active scan cadence or causation.
- Raw-HCI interference with BlueZ is recorded strictly as an unproven hypothesis. The document explicitly protects dbus-ble-sensors because Mopeka and Ruuvi depend on it.
- Next work is source-level investigation of the exact 0.35 scan lifecycle and identification of the controller UART protocol driver/firmware path. Read-only diagnostics only until the user authorizes a specific experiment.
- Documentation only. No tests, builds, installations, service operations, Bluetooth resets or device changes were performed.

## 2026-11-30 — BT Info Screen and upstream JK decoder inspection
- Inspected saved BT Info Screen configuration and migration-plan files.
- Confirmed BT Info Screen uses syssi/esphome-jk-bms, component jk_bms_ble, protocol JK02_32S, throttle 5s; its decoder is external rather than already migrated into the project's own component ZIP.
- Inspected upstream jk_bms_ble C++ source/header, protocol constants, JK02_32S captured frame/test and LICENSE.
- Upstream license identified as Apache-2.0. A derivative port must retain required license/notice and modification markings.
- Decoder implementation is C++ and ESPHome-specific; port/adaptation and BLE transport remain separate technical tasks.
- Scope remains read-only monitoring; exclude protocol write/command functionality.
- No implementation, installation or hardware test performed.

## 2026-11-30 — BLE decoder design and transport research
- Reviewed upstream JK02_32S frame assembly, preamble, 300-byte frame handling, additive checksum, message-type dispatch and offset scheme.
- Identified read-only data fields to prioritize and write/control functionality to exclude.
- Inspected dbus-serialbattery BLE transport reference: it uses Bleak; dependency availability on Venus OS remains unverified. Stack-reset behavior is explicitly excluded.
- Added BLE_DECODER_DESIGN.md. No implementation or live device test.

## 2026-11-30 — Venus OS 3.85 test target prepared
- User reports a freshly installed clean test Pi running Venus OS 3.85.
- Added a read-only diagnostic probe document to establish Python, Bluetooth/BlueZ and Victron D-Bus library availability. No installs or device actions performed.

## 2026-11-30 — Decoder framing scaffold
- Added transport-independent 300-byte JK frame validation and notification assembly.
- Added synthetic tests for validation, fragmentation, noise, multiple frames and invalid-frame resynchronization. Tests not executed.
- Clearly marked scaffold as synthetic; captured JK-BMS fixtures and field decoding remain outstanding.

## 2026-11-30 — JK02_32S field decoder scaffold
- Added a read-only Python decoder for the core JK02_32S monitoring fields and cell statistics.
- Added synthetic tests for basic value extraction and frame-type rejection; not run.
- Added package initializer and attribution/license reference for upstream protocol mapping.
- Live/captured frame verification, transport, D-Bus and install package still outstanding.

## 2026-11-30 — Venus OS 3.85 compatibility probe results
- User-provided probe confirms Python 3.12.15, dbus-python, GI, dbus-fast, BlueZ 5.72/controller central role, Victron velib_python and system D-Bus socket.
- Bleak is not installed; project will avoid assuming it and investigate direct BlueZ D-Bus access.
- Probe command `head -30` encountered a BusyBox syntax error, with no impact on other results.
- GATT, D-Bus service registration and systemcalc behavior remain unverified.

## Restricted JK read-request milestone
- Added `src/jk_requests.py` with an allowlist-only builder for protocol requests 0x96 and 0x97; unsupported command values are rejected.
- Added synthetic request-frame tests. They have not been executed.
- BLE transport implementation is still pending; request framing is isolated from transport.

## Request frame structure review
- Reviewed the upstream command-frame structure: 20 bytes, preamble, register/address at byte 4, length at byte 5, payload bytes 6–18, checksum at byte 19.
- Corrected the local read-request builder to emit zero-length, zero-payload read requests for the allowlisted 0x96/0x97 registers. Synthetic tests updated; not executed.
- The ACK timing, BLE connection flow and request acceptance remain unverified on hardware.


## 2026-11-30 — Direct BlueZ transport scaffold
- Added isolated `dbus-fast`/BlueZ GATT transport candidate and minimal configuration/entry-point scaffolding.
- Transport writes are restricted through the request builder to 0x96 and 0x97 read requests.
- Runtime verification, D-Bus service integration, installer and tests remain outstanding; no test/build/install/device activity was performed.


## 2026-11-30 — BLE transport static review follow-up
- Scoped discovered JK characteristic to the configured peripheral and matching service path to reduce risk of binding to another device's GATT objects.
- Added last-valid-frame timestamp tracking.
- These are static-review corrections only; tests and live BLE remain unperformed.


## 2026-11-30 — BLE lifecycle scaffold
- Added a reconnect-loop structure and session cleanup to the BlueZ transport candidate.
- Static code only; D-Bus signal compatibility, BLE behavior, test results and device validation remain unverified.


## 2026-11-30 — Measurement-only D-Bus service scaffold
- Added a VeDbusService-based battery monitor publishing basic identity and measurement paths only, excluding battery regulation/control paths.
- Integrated decoded BLE measurements into the D-Bus service via GLib scheduling.
- Static code only; no tests, builds, installations or live Pi checks performed.


## 2026-11-30 — BlueZ callback correction
- Corrected the PropertiesChanged callback argument handling in the transport scaffold to process characteristic Value updates.
- Static code review only; transport behavior remains unverified.


## 2026-11-30 — Static review: lifecycle and config
- Corrected the BlueZ PropertiesChanged callback signature and filtered notifications to the GattCharacteristic1 Value signal.
- Added transport disconnect status propagation and a 20-second valid-telemetry watchdog that forces session reconnect.
- Tightened configuration validation for MAC address, adapter, instance and display name.
- Static code review only; runtime validation remains pending.


## 2026-11-30 — D-Bus/package static review
- Identified D-Bus service-name/instance collision handling, initial None-path compatibility and incomplete measurement publication as release review items.
- Rechecked SetupHelper v6+ package guidelines; packaging requires helper-based install/uninstall lifecycle rather than copying the helper framework.
- No runtime validation performed.


## 2026-11-30 — D-Bus registration correction
- Corrected `VeDbusService` construction to disable auto-registration and register explicitly after adding paths, based on the upstream API source.
- Static code correction only; no runtime validation performed.


## 2026-11-30 — BLE adapter scoping
- Scoped the configured JK peripheral match to the selected BlueZ adapter object path and added a powered-state guard.
- Static review correction only; no tests or runtime operations performed.


## 2026-11-30 — Decoder offset cross-check
- Cross-checked the JK02_32S field offsets, enabled-cell bitmask and 32-cell layout against upstream syssi decoder source.
- No decoder code changes; static source comparison only.


## 2026-11-30 — BLE signal cleanup
- Added explicit unsubscribe of the dbus-fast PropertiesChanged callback during transport session cleanup.
- Confirmed the paired signal subscription/unsubscription API in dbus-fast documentation. Static only; no tests or runtime operations performed.


## 2026-11-30 — D-Bus numeric initial values
- Replaced None initial values for numeric D-Bus measurement paths with safe numeric defaults and an unknown TimeToGo sentinel.
- Optional decoded temperature/cell-statistics values are normalized to numeric defaults when absent. Static review only; runtime behavior remains unverified.


## 2026-11-30 — D-Bus metadata cleanup
- Removed unused imports, made the service-name identity explicit and set a project-specific nonzero ProductId placeholder pending target validation.
- Static review only; no tests or runtime validation.


## 2026-11-30 — BLE connection setup timeout
- Added a 60-second bound to initial BLE connection setup/discovery.
- Static review only; no tests or runtime verification.


## 2026-11-30 — SetupHelper package skeleton
- Added initial package metadata, setup script, service run/log scripts and config example.
- Service creates a persistent empty-MAC configuration template on first start and exits safely.
- Static work only; SetupHelper integration and runtime remain unverified.


## 2026-11-30 — SetupHelper service action corrected
- Verified SetupHelper's documented service installation action against upstream CommonResources and ServiceResources.
- Setup script now calls `endScript INSTALL_SERVICES` after IncludeHelpers.
- No installation or runtime operation performed.


## 2026-11-30 — Main loop termination fix
- Fixed terminal BLE worker exception handling so the GLib main loop exits instead of remaining idle indefinitely.
- Static code review only; runtime unverified.


## 2026-11-30 — D-Bus metadata consistency
- D-Bus ProcessVersion now reports package version `0.1d1` instead of `development`.
- Instance collision, custom path compatibility, and disconnect presentation remain unverified.


## 2026-11-30 — BLE write mode compatibility
- The BLE transport now uses BlueZ command-mode writes when the characteristic only advertises write-without-response; otherwise regular request-mode writes remain.
- Static code change only, not runtime-validated.


## 2026-11-30 — BLE cleanup state tracking
- Transport cleanup now tracks whether Device1.Connect succeeded and avoids issuing disconnect calls for unconnected sessions.
- Static review change; runtime unverified.


## 2026-11-30 — BLE polling write-mode follow-up
- Periodic polling requests now use the same negotiated write mode as initial requests.
- Static code correction; no runtime validation.


## 2026-11-30 — Service wait for configuration
- Run script creates a template if missing and waits for a MAC-shaped address to avoid restart churn while configuration is incomplete.
- Static-only change; not tested on target.


## 2026-11-30 — Canonical battery consumed-Ah path
- Corrected D-Bus consumed amp-hours path from `/ConsumedAh` to Victron's documented `/ConsumedAmphours`.
- Static-only change; no test or runtime validation.


## 2026-11-30 — Further D-Bus review
- `/DeviceInstance` default 0 is retained as provisional only; uniqueness must be checked on the target.
- TimeToGo remains unavailable and custom cell-stat paths are not validated.
- No runtime operations performed.


## 2026-11-30 — SetupHelper file-install action correction
- Static review found that `setup` called `INSTALL_SERVICES` without `INSTALL_FILES`.
- Added `INSTALL_FILES` to the SetupHelper endScript action list. Static readback verified; no install or runtime operation performed.


## 2026-11-30 — SetupHelper standard prompt/lifecycle correction
- Found that the setup script did not enable SetupHelper's standard install/uninstall prompt mechanism.
- Updated setup to set `standardPromptAndActions='yes'` before sourcing IncludeHelpers, matching upstream genericSetupScript.
- Static correction only; not executed.


## 2026-11-30 — Controlled test Pi handoff
- Static-review pass and SetupHelper package skeleton are considered sufficient to begin the first controlled installation attempt on the designated clean Venus OS 3.85 test Pi.
- Remaining validation is now test-target work: package installation, configuration, BLE telemetry, D-Bus service registration and values, systemcalc/regulation behavior, service lifecycle, and uninstall/config preservation.
- No installation, test, service start, build or device operation has been performed. Explicit user approval remains required.


## 2026-11-30 — Version baseline set to 0.1.0
- Established this repository's independent version sequence at 0.1.0, replacing the inherited development suffix.
- Package version metadata and D-Bus ProcessVersion aligned.


## 2026-11-30 — First test-Pi BLE startup correction
- User log showed D-Bus service registration followed by a `dbus-fast` coroutine property-getter warning during BLE setup; GUI v2 showed the device but no live measurements.
- Static inspection found characteristic flags accessed without awaiting the async getter. Corrected to `await self.characteristic.get_flags()`.
- User-provided process listing confirmed the monitor Python process and runit supervision were active; the configured MAC-address wait had been passed.
- Code correction committed; no further installation, restart, BLE operation or runtime validation has yet been performed.


## 2026-11-30 — Patch version 0.1.1
- Bumped package metadata and D-Bus ProcessVersion to 0.1.1 for the targeted BLE property-getter fix, allowing the installed SetupHelper package to recognize an update.
- Update installation and live BLE validation remain pending.


## 2026-11-30 — Diagnostic patch 0.1.2
- Added exception logging in the BLE reconnect loop so the underlying connection/discovery/transport exception is recorded instead of silently swallowed. This should distinguish the cause from secondary D-Bus reader EOFError warnings during cleanup.
- Bumped package and D-Bus ProcessVersion to 0.1.2. Static GitHub changes only; not tested or installed.


## 2026-11-30 — BLE byte-array write correction (0.1.3)
- Test-Pi traceback identified the BLE write argument type mismatch: Python list passed to dbus-fast where byte-array marshalling expects bytes-like data.
- Removed `list(...)` conversion around `build_read_request()` for both initial and periodic writes; builder already returns `bytes`.
- Version and D-Bus ProcessVersion bumped to 0.1.3. Static GitHub changes only; not tested or installed.


## 2026-11-30 — Milestone: 0.1.3 confirmed functional and frozen
- User confirmed live test of v0.1.3: it successfully connects to the JK-BMS and receives telemetry; the monitor is selectable/visible as a battery on Venus OS/display.
- This is the first confirmed functional fallback milestone for the project.
- **Freeze v0.1.3:** do not modify this version or its source/package under the 0.1.3 label. Preserve it as the known-working fallback.
- All subsequent development starts at **v0.1.4**.
- Known issue remains: recurring BLE disconnect/reconnect cycles, with repeated audible connection beeps from the JK-BMS.
- Investigation should compare the monitor's BLE session/request lifecycle with the BTInfoScreen implementation; no root cause is yet established.
- This documentation update only; no code, tests, builds, installations or hardware operations were performed.


## 2026-11-30 — BLE stability comparison (research only)
- Current monitor v0.1.3 periodically sends both read requests 0x96 and 0x97 every five seconds after initial requests.
- BTInfoScreen relies on upstream syssi ESPHome JK-BMS behavior: initial device-information request on notification registration; status request until the status stream begins; once valid status data is received, the update loop no longer continuously re-requests status.
- Protocol reference describes automatic periodic frame 0x02 streaming after the initial command sequence.
- This supports a leading hypothesis that unnecessary recurring polling in our transport may contribute to session instability. It is not proven to be the root cause.
- Proposed v0.1.4 experiment: isolate and reduce/stop recurring requests after telemetry starts, while retaining the frozen 0.1.3 fallback and avoiding unrelated changes in the first test.
- Secondary research item: verify BlueZ GATT characteristic selection, since protocol documentation describes separate write and notify handles even where UUIDs match.
- Research/documentation only; no code or device operations.

## 2026-11-30 — v0.1.4 reduced polling experiment
- Created branch `v0.1.4` from the frozen `main` baseline (v0.1.3).
- Removed recurring 0x96/0x97 writes from the healthy-session loop. Initial read requests remain; subsequent telemetry is expected through notifications.
- Retained watchdog timeout and reconnect handling to limit the scope of the experiment.
- Updated package and D-Bus ProcessVersion metadata to 0.1.4.
- Static code change only; no tests, build, install, service start or device operation performed.


## 2026-11-30 — v0.1.4 first live stability confirmation
- User reports the JK-BMS connection beeps have stopped.
- Live telemetry continues to update; connecting a charger produces immediate visible changes, including small charging-current variations.
- User reports confidence that the BLE connection stays up continuously, with no observed reconnects during the test.
- Positive initial real-world validation of the reduced recurring-polling experiment. Long-duration endurance remains to be established.


## 2026-11-30 — v0.1.5 planned presentation/data completeness items
- Plan to clean up numeric presentation precision (voltage/current; avoid long floating-point representations such as 9.883000000000001; likely display/publish rounded to 2 decimals without modifying raw decoder values or calculations).
- Plan to investigate why individual cell voltages are not visible in Venus OS detail view although minimum and maximum cell voltage are displayed; trace decoder data and D-Bus publication paths.
- No code changes or tests yet. v0.1.4 is the current positive live-test version and v0.1.3 remains frozen as fallback.


## 2026-11-30 — v0.1.5 implementation prepared
- D-Bus gettext formatting callbacks: voltage/current display to 2 decimals, power to whole watts; underlying values remain unrounded.
- Individual cell voltages published as `/Voltages/Cell1..N`, dynamically added from the decoded cell count, formatted to 3 decimals.
- Added cell-count and aggregate voltage paths: `/System/NrOfCellsPerBattery`, `/Voltages/Sum`, `/Voltages/Diff`, `/Voltages/Min`, and `/Voltages/Max`.
- Package and SetupHelper metadata bumped to v0.1.5.
- Not tested or installed. Runtime GUI visibility of individual cell paths remains to be verified. v0.1.4 remains unchanged; v0.1.3 remains frozen.


## 2026-12-01 — v0.1.5 live observations; v0.1.6 planned changes
- User reports that the v0.1.5 voltage/current rounding is visibly working (example 13.41 V / 9.88 A).
- Individual cells still do not appear in the detail view during the user test; GUI consumption of cell paths remains to be verified.
- Consumed Ah occasionally has too many decimal places; planned display formatting is 2 decimals.
- TimeToGo showed a malformed display. Inspection confirmed v0.1.5 had /TimeToGo=-1 and did not update it. v0.1.6 computes seconds to empty only while discharging (current below -0.1 A), using remaining Ah and current, capped at 864000 seconds. While charging, near-zero current, unavailable capacity, or disconnected, publish 864000 seconds. This is a simple estimate to zero capacity, not a discharge-floor estimate.
- v0.1.6 decodes JK device name from type-0x03 bytes 46..61 and updates D-Bus /CustomName, preserving configured name as fallback if no name frame is received.
- Code and documentation only; not tested, built or installed. v0.1.4 remains unchanged; v0.1.3 remains frozen.


## 2026-12-01 — v0.1.6 confirmed live test
- Installation confirmation was initially missed, leaving the Pi on v0.1.5. After the user correctly confirmed installation, D-Bus showed v0.1.6 and the GUI changes became visible.
- GUI battery identity: **Boot 1 100Ah**.
- Consumed Ah formatting: **42.08 Ah** (2 decimals).
- TimeToGo display: **10d 0h**, replacing malformed negative-minute output.
- Dedicated **Cell Voltages** page entry is visible in the GUI.
- User confirms the v0.1.6 changes are working. Positive live validation; no assistant device operations.


## 2026-12-02 — v0.1.6 protected; v0.1.7 dual-BMS development started
- Created branch `recovery-v0.1.6` directly from the confirmed v0.1.6 main commit before development planning. This branch is the protected recovery baseline; do not modify it.
- Main remains based on the same v0.1.6 source and is designated for v0.1.7 development.
- Added `V0.1.7_MULTI_BMS_PLAN.md` defining the scope: two independent JK-BMS BLE sessions and D-Bus battery services, unique DeviceInstances, per-device identity/telemetry/reconnect isolation, and preservation of read-only monitoring.
- No runtime source code has been changed for v0.1.7. No tests, builds, installs, service starts or device operations were performed.


## 2026-12-02 — v0.1.7 dual-device implementation pass 1
- `src/config.py` now accepts a `devices` array with one or two independently validated BMS entries. Bluetooth MAC addresses and DeviceInstance values must be unique. Existing v0.1.6 top-level single-device configuration remains supported and is normalized as one device.
- `src/dbus_service.py` accepts a configurable service name and reports ProcessVersion 0.1.7. Measurement paths and read-only behavior remain unchanged.
- `src/main.py` registers one D-Bus service per configured BMS and supervises independent transport objects/tasks under one asyncio event loop. A terminal worker failure is isolated from the other BMS; normal transport reconnect behavior remains in `BluezJKTransport`.
- Multi-device D-Bus service names use a stable suffix derived from the Bluetooth MAC. Legacy single-device configuration retains the existing service name.
- SetupHelper run script now waits for at least one valid MAC in either legacy or multi-device JSON. The new example config shows two BMS entries with distinct instances. Package metadata is set to v0.1.7.
- README, project status and this plan/changelog updated. Every changed GitHub file was reread after its commit.
- Static source work only. No tests, builds, installs, service starts or Pi/device operations were performed.
- Remaining static review: verify the BlueZ same-adapter concurrent discovery/session behavior assumptions, D-Bus naming/DeviceInstance conventions, config error handling/restart behavior, and ensure the service lifecycle remains isolated under one-worker failure. Runtime behavior remains unverified.


## 2026-12-02 — v0.1.7 BLE diagnostic isolation follow-up
- Updated the BLE reconnect exception log to include the specific JK-BMS Bluetooth MAC and adapter. This makes concurrent reconnect attempts distinguishable in logs without changing connection behavior.
- GitHub commit verified and `src/bluez_transport.py` reread. No tests or runtime operations performed.


## 2026-12-02 — v0.1.7 per-device worker restart safeguard
- Wrapped each configured transport in its own supervisor loop. If a transport unexpectedly returns or raises outside its internal reconnect loop, that BMS transport is recreated after a five-second delay.
- Other BMS workers continue independently during this recovery. Cancellation still propagates normally.
- GitHub commit verified and `src/main.py` reread. No tests or runtime operations performed.


## 2026-12-02 — v0.1.7 configuration test coverage added
- Added `tests/test_config.py` covering legacy v0.1.6 configuration compatibility, two-device configuration, duplicate Bluetooth MAC rejection, duplicate DeviceInstance rejection, invalid device counts and mixed-format rejection.
- Tests were added but deliberately not executed. User approval is required before running tests.


## 2026-12-02 — v0.1.7 BlueZ and Victron identity review
- Official BlueZ Adapter1 documentation confirms each D-Bus client can request one discovery session per adapter; the discovery procedure is shared and each StopDiscovery releases one session. The two transports create separate MessageBus clients, so overlapping discovery sessions are supported by the documented model. Simultaneous connection/notification behavior with the two actual JK-BMS devices remains untested.
- Victron D-Bus documentation confirms product service names use a unique connection identifier as the service-name suffix and that `/DeviceInstance` must be unique per device class. The MAC-derived suffix is used only for service-name uniqueness; it is not treated as the DeviceInstance.
- Tightened new multi-device configuration: DeviceInstance must be explicitly supplied for every `devices[]` entry. Legacy single-device configuration retains its v0.1.6 default for compatibility. Values still require checking against every existing battery service on the target.
- Added the explicit-instance validation test and corrected the duplicate-MAC fixture by static inspection. Tests remain unexecuted.


## 2026-12-02 — v0.1.7 static review pass 2
- Re-read the current dual-device config loader, asyncio supervisor, D-Bus service, BlueZ transport, SetupHelper run script and configuration tests from GitHub main.
- Static review found no new cross-device data-routing or charge-control path in the reviewed implementation. Each configured device is passed to its own D-Bus service and transport worker; the worker retry loop is per-device.
- The SetupHelper run gate only detects a MAC-shaped string. Full JSON and device validation remains in Python, so malformed/incomplete configuration can pass the shell gate and then fail in the application process. This remains a configuration-error/restart behavior to verify.
- The connected GitHub tools expose workflow-run inspection but no workflow dispatch or remote test execution. The tests have not been run; no alternate/local execution environment was used.
- v0.1.7 is not yet cleared for installation. Tests, target DeviceInstance collision checks and simultaneous two-BMS runtime validation remain outstanding.


## 2026-12-02 — GitHub Actions configuration test workflow
- Added `.github/workflows/tests.yml` on `main`.
- On pushes and pull requests targeting `main`, GitHub Actions checks out the repository, sets up Python 3.12 and runs `python -m unittest discover -s tests -p "test_*.py" -v`. Manual dispatch is also enabled.
- Workflow permissions are limited to read-only repository contents. It does not install project dependencies or interact with Venus OS, Raspberry Pi devices, BLE, D-Bus or services.
- Workflow commit created; execution result still needs to be checked.
- v0.1.7 is not yet cleared for test-Pi installation; target DeviceInstance collision checks and simultaneous two-BMS runtime validation remain outstanding.


## 2026-12-02 — GitHub Actions decoder test precision correction
- First GitHub Actions execution ran 18 tests; 17 passed and `test_decodes_values` failed due to exact equality comparisons against floating-point cell-voltage results (for example 3.3000000000000003 versus 3.3).
- Kept decoder behavior unchanged and changed the decoder test to use approximate comparisons for cell voltages, minimum/maximum cell voltage and voltage delta.
- Test-only commit: `aa1637d7ba40d7c0ae62f4bad05c470dc4a06592`. Awaiting the automatic GitHub Actions run for this correction; no local tests or hardware/runtime operations were performed.


## 2026-12-02 — GitHub Actions unit-test suite passes
- Run #4 (`46918182700`) completed successfully on code commit `aa1637d7ba40d7c0ae62f4bad05c470dc4a06592`, using Python 3.12.16.
- All 18 unit tests passed: configuration (7), JK02_32S decoder (2), frame handling (7), and read requests (2).
- This is automated unit-test validation only; two-device BLE runtime behavior and Venus OS/D-Bus validation remain outstanding.

## 2026-12-02 — v0.1.7 first dual-BMS runtime failure and D-Bus connection correction
- User installed v0.1.7 on the clean test Pi, configured two JK-BMS MAC addresses and observed no BMS connection beeps.
- The service log showed a `KeyError` while constructing the second `VeDbusService`: dbus-python reported that an object-path handler for `/` was already registered. This occurred before BLE transport startup, so the lack of connection beeps was explained by a D-Bus initialization failure, not by the MAC addresses or BLE link.
- Inspected Victron's upstream `dbus-smappee` multi-service implementation. It explicitly creates a distinct `dbus.bus.BusConnection` for each service because the default SystemBus/SessionBus helpers share a connection in-process.
- Applied the same established pattern in `src/dbus_service.py`: each `VeDbusService` now receives a newly constructed system- or session-bus connection, while retaining deferred registration and all existing measurement paths.
- Fix committed on `main`: `b8bcad6b6f92dec81155464835a1a08632d927fb`. Commit metadata and the changed file were fetched again from GitHub and verified.
- Static source correction only. No tests, builds, installations, service starts or device operations were performed by the assistant. The correction still requires a package version increment and user-led installation/runtime verification on the clean test Pi.


## 2026-12-02 — v0.1.7 corrective SetupHelper package prepared
- Retain package version `v0.1.7`. The user confirms their SetupHelper workflow supports downloading/reinstalling the same version; no package or D-Bus ProcessVersion bump is needed solely for this correction.
- The independent D-Bus connection correction remains in the v0.1.7 source on `main`.
- Prepare branch `v0.1.7` from the reviewed `main` head so the existing `gitHubInfo` value `Alfa1750:v0.1.7` resolves to the corrective package.
- Package preparation only: no installation, service start, build or Pi operation performed by the assistant. The user will install on the clean test Pi.
- The D-Bus correction is not runtime-validated. Confirm configured DeviceInstance values do not collide with existing battery services on the test Pi before interpreting the dual-BMS test.

## 2026-12-02 — BLE connection lifecycle serialization on main
- Reconciled branch state: the adapter-lock correction previously existed on `v0.1.7` but was absent from `main`. Continued all active v0.1.7 development on `main`, as directed by the user.
- Added a per-adapter asyncio lock covering connection setup and cleanup.
- Moved the 60-second timeout inside the lock so time spent waiting for the other BMS worker does not count as a failed connection attempt.
- Failed setup cleanup and ordinary session cleanup now run while holding the same adapter lock.
- The lock is released after successful notification subscription, allowing both JK-BMS notification sessions to remain active concurrently.
- Commit `a14a409dbf12bd778461a7fd8068c4c6003b0c08` was verified and source reread. No tests/builds/Pi operations were performed; runtime verification remains pending.


## 2026-12-02 — Cancel pending BlueZ Connect during cleanup
- Official BlueZ Device1 documentation confirms `Disconnect()` can cancel a preceding `Connect()` call whose reply has not yet arrived.
- Added explicit Connect-attempt tracking before awaiting the D-Bus method. Cleanup now attempts `Disconnect()` after an interrupted/pending Connect as well as after an established connection, then resets the state.
- Commit `b8c053e21c9356e92617855f067225cba7bc4657` verified by fetching the commit and rereading `src/bluez_transport.py`. No tests, builds, installations or device operations were performed.

## 2026-12-02 — Prefer cached BlueZ Device1 objects before discovery
- User-provided test-Pi diagnostics showed both JK-BMS devices already present in BlueZ ObjectManager under the configured `hci0` adapter while `Discovering=False`.
- Changed `src/bluez_transport.py` to find and use an existing adapter-scoped Device1 object without starting discovery. The existing bounded StartDiscovery/StopDiscovery path remains as fallback only when the target device is absent.
- Added INFO logging for cache-hit and discovery-fallback paths. Existing per-adapter connection lock, pending-Connect cleanup, notification setup and read-only request allowlist were not changed.
- Commit `5eed372e626769bdb19967d63e037e424d49b74e`; source commit and readback verified.
- Documentation updated on `main`. No tests, builds, installations, service starts or Pi operations were performed. Runtime behavior remains unverified; this change reduces discovery use but does not establish the root cause of Connect failures or prove the raw-HCI conflict.

## 2026-12-02 — v0.1.7 BlueZ local LE abort lifecycle correction
- Static comparison with Bleak's BlueZ backend found that our previous transport immediately entered generic cleanup after `le-connection-abort-by-local`, potentially issuing `Device1.Disconnect()` before BlueZ's connection-state transition had settled.
- Added a Device1 `PropertiesChanged` watcher before Connect. The transport now checks the initial `Connected` property, waits for a transient connection/disconnection lifecycle on this specific BlueZ error, and retries up to three times without immediately disconnecting a possibly established link.
- The watcher is unsubscribed during cleanup. No changes were made to D-Bus battery services, decoder, GATT characteristic handling, read-request allowlist, adapter lock or worker isolation.
- Source commit: `5e4cb958d790e4380ad87e7a7480de143603c0f3`; commit and source readback verified on `main`.
- No tests, builds, installations, service starts or Pi/device operations were performed. Runtime validation remains for the user on the clean test Pi only.
- **Operational constraint:** never stop, disable, restart, reconfigure or otherwise interfere with Victron `dbus-ble-sensors`; the user's Mopeka and Ruuvi sensors depend on it. Do not disturb the camper Pi or ESP32 BLE connection.

- Follow-up static review latched the Connected state after a property-read recovery and successful Connect reply, so a later Connected=false signal is recognized even if the initial Connected=true signal was missed. Source-only correction; no tests or Pi operations.


## 2026-12-02 — Wait for BlueZ disconnect before retrying local LE abort
- User test logs showed `le-connection-abort-by-local` followed by a timeout. Static review found that a false `Connected` property after the five-second wait caused an immediate second `Device1.Connect` in the same session.
- Compared with Bleak's BlueZ backend: after this specific error it waits for the actual disconnect lifecycle before retrying.
- Changed the monitor to abandon the current session if BlueZ does not confirm Connected, or to wait for the observed Connected-to-disconnected transition before retrying. The transport now records confirmed connection state for safe cleanup and logs both property transitions.
- Commit `ce9f7dffb1f82adea992892efcbcf949a582bc78` verified by fetching the commit and rereading `src/bluez_transport.py` from GitHub.
- Static correction only; no tests, builds, installations, service starts or Pi/device operations were performed. Runtime validation is still required on the clean test Pi.


## 2026-12-02 — ESP32-S3 loskoppeling: onbevestigde BLE-waarneming
- Vastgelegd dat de gebruiker na het loskoppelen van de ESP32-S3 Waveshare-display (BLE-link met de Raspberry Pi) JK-BMS-piepjes hoorde; na langere tijd losgekoppeld kwamen de piepjes opnieuw.
- Geregistreerd als niet-gecontroleerde en niet-reproduceerbare waarneming. De betekenis van de piepjes en een eventueel causaal verband met ESP/BLE-controller zijn onbekend.
- Geen code, configuratie, service of hardware gewijzigd; geen test of experiment uitgevoerd.
- Details en interpretatiegrenzen: `BLE_DIAGNOSTIC_2026-12-02.md`.
