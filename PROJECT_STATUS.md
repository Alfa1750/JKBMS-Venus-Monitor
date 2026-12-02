# Project status

## BLE/HCI connection failure investigation — 2026-12-02

- Added [BLE_DIAGNOSTIC_2026-12-02.md](BLE_DIAGNOSTIC_2026-12-02.md) with the full user-provided test-Pi evidence, confirmed observations, unproven hypotheses, safety constraints and next investigation steps.
- Current test-Pi evidence: both JK-BMS devices are visible to BlueZ with expected advertising data but report `Connected: no`; v0.1.7 registers both Victron battery services but BlueZ reports `le-connection-abort-by-local`. The updated transport abandons the session when BlueZ does not confirm Connected.
- Kernel logs repeatedly show `hci0 link tx timeout`, unexpected HCI event `00000000`, frame reassembly errors `-84/-90`, invalid advertising data and an ACL packet for an unknown connection handle.
- Controller identified by `hciconfig` as Cypress Semiconductor Bluetooth 5.0 over UART (`hci0`); sysfs resolves through the `ttyS0` driver path. Exact HCI UART protocol driver/firmware path is not yet identified.
- Installed `dbus-ble-sensors` is version 0.35 and is running alongside BlueZ and the JK monitor. Its binary contains raw-HCI scan-control functions. `/data/conf/settings.xml` sets `ContinuousScan=0`; this does not establish that periodic scans are absent.
- **Unresolved hypothesis:** raw-HCI scanner activity may interact with BlueZ on the shared controller. This is not proven. Do not stop, disable, restart or reconfigure `dbus-ble-sensors`; Mopeka and Ruuvi depend on it.
- Next: inspect the exact v0.35 source to establish scan cadence and HCI socket lifecycle, and identify the exact controller UART protocol driver/firmware path. Continue read-only; no isolation experiment is authorized.
- No tests, builds, installations, service operations, adapter resets or device changes were performed by the assistant.
- This investigation does not change the v0.1.7 implementation or its package version.

## Current development state — 2026-12-02
- Protected recovery branch `recovery-v0.1.6` remains an exact copy of the confirmed v0.1.6 commit. All v0.1.7 dual-BMS development remains on `main`.
- The user installed v0.1.7 on the clean test Pi and configured two JK-BMS MAC addresses. The first runtime attempt failed during D-Bus service construction, before either BLE worker started.
- Runtime traceback identified a duplicate root object-path registration (`/`) because each `VeDbusService` used the process-shared default dbus-python system-bus connection.
- Corrected `src/dbus_service.py` on `main` in commit `b8bcad6b6f92dec81155464835a1a08632d927fb`: each battery service now receives its own dedicated `dbus.bus.BusConnection`, selecting the system or session bus according to the environment. This follows the multi-service connection pattern used by Victron's own dbus-smappee implementation.
- GitHub commit and updated source were verified by readback. This is a source-level correction only; it has not been installed or runtime-verified. No tests or builds were started by the assistant.
- The user confirms that SetupHelper can be used to download/reinstall the same package version. Keep package metadata and D-Bus ProcessVersion at v0.1.7; do not increment the version solely for this corrective re-download.
- New `devices` entries require explicit DeviceInstance values; target-wide uniqueness still needs confirmation. Runtime validation must remain on the clean test Pi.
- See `V0.1.7_MULTI_BMS_PLAN.md` for implementation details and remaining review items.


## BLE cached-device discovery correction — 2026-12-02
- User-provided read-only BlueZ diagnostics on the Venus OS 3.85 test Pi showed `hci0 Discovering=False` while both configured JK-BMS addresses already existed as `org.bluez.Device1` objects under `/org/bluez/hci0/`, both disconnected and advertising the JK service UUID.
- Static review confirmed `src/bluez_transport.py` previously called `Adapter1.StartDiscovery` unconditionally, even when the target Device1 object was already present.
- Updated `main` to use the matching adapter-scoped cached Device1 object directly. Bounded discovery is now a fallback only when the target is absent; the existing adapter lock, Connect tracking, cleanup and GATT setup remain unchanged. Added log messages to distinguish cache-hit and discovery-fallback paths.
- Commit `5eed372e626769bdb19967d63e037e424d49b74e` verified and `src/bluez_transport.py` reread from GitHub. No tests, builds, installations, service starts or Pi operations were performed. Runtime effect is unverified.
- This reduces unnecessary BlueZ discovery requests but does not prove or eliminate the suspected raw-HCI interaction with `dbus-ble-sensors`, nor does it establish that `Device1.Connect` will now succeed.

## Goal
Standalone Venus OS monitor for up to two JK-BMS devices (JK02_32S initially), each reading BLE and publishing monitoring data through its own Victron battery D-Bus service.

## Safety boundary
- Monitoring only; never publish CCL/DCL/CVL, DVCC or charge-control signals.
- Initial validation on the designated clean test Pi only; production camper Pi excluded without explicit approval.
- Never start builds, tests, installs, flashes, services or device operations without the user's explicit approval.
- Actual systemcalc/regulation behavior must be validated before claiming the monitor has no influence on charger regulation.

## Environment probe (user-provided)
Test Pi runs Venus OS 3.85, Python 3.12.15, BlueZ 5.72. dbus-python, GI, dbus_fast and asyncio available; Bleak absent. BlueZ adapter is powered/central and Victron velib_python exists. GATT, service behavior and systemcalc effects are not proven.

## Source and decoder
- BT InfoScreen config uses external syssi/esphome-jk-bms, JK02_32S. Decoder field-layout adaptation attributed under Apache-2.0 in LICENSES.
- `src/jk_frame.py`: 300-byte framing, preamble/checksum, split chunks and resynchronization.
- `src/jk02_32s.py`: read-only fields including voltage/current/SOC/capacity/temperature/cells and statistics.
- `src/jk_requests.py`: allowlist builder for only 0x96 and 0x97 read requests.
- Synthetic tests exist but are not run; no live fixture is validated.

## Current implementation scaffolds
- `src/bluez_transport.py`: direct BlueZ D-Bus discovery/connect/GATT/notification candidate with frame decoding and reconnect/session cleanup. Properties callback signature was corrected during static review. It remains unverified.
- `src/config.py`: basic JSON configuration.
- `src/dbus_service.py`: initial VeDbusService monitoring-only paths, excluding battery regulation/control paths.
- `src/main.py`: connects transport and D-Bus service with a BLE worker and GLib loop; transport disconnect status is wired into the service.
- No tests/build/runtime/install operation has been performed.

## Outstanding
1. Static-review and correct transport edge cases, callback registration, permissions, connection timeout and stale-data behavior.
2. Review D-Bus service API/path compatibility and ensure status/measurement values are safely handled.
3. Configuration validation and device identity/instance handling.
4. SetupHelper package, service lifecycle, install/uninstall and update compatibility.
5. Static release review, documentation and package completeness.
6. Only after explicit user approval: installation and validation on the clean test Pi, including systemcalc/regulation observation.

## Previous work inventory
See CHANGELOG.md for milestones. BLE_DECODER_DESIGN.md, DECODER_SCAFFOLD.md and VENUS_OS_385_PROBE.md retain protocol and environment research.


## Static review pass — 2026-11-30
- Corrected the PropertiesChanged callback to accept the signal's interface-name argument and filter to GattCharacteristic1 Value changes.
- Disconnect-session cleanup now notifies the D-Bus service; a telemetry freshness watchdog (20 seconds) triggers reconnect when valid telemetry stops, including the initial waiting period.
- Config validation now checks MAC syntax, adapter naming, non-negative integer instance and non-empty device name.
- These are code-only static changes; no tests, build, install or device activity was performed. API/runtime behavior is still unverified.


## D-Bus static review findings — 2026-11-30
- The D-Bus service scaffold currently uses a fixed service name and has no explicit identity/instance conflict guard; this needs correction before packaging.
- The service currently declares some measurement paths with initial None values; compatibility of these values and the path set with Venus OS needs validation.
- The decoded JKMeasurements structure includes fields not yet published (cell count/indexes, individual cells, temperature 1/2, balancing, SOH and cycles). Scope prioritization for release is still needed.
- SetupHelper packaging was re-reviewed against upstream PackageDevelopmentGuidelines v6+; package scripts need helper sourcing and explicit install/uninstall lifecycle handling. Do not copy/vend SetupHelper itself.
- No test/build/install/device operations were performed.


## D-Bus registration correction — 2026-11-30
- Static inspection of the official velib_python `VeDbusService` constructor showed it auto-registers when `register` is omitted/None. The scaffold's explicit later register() could therefore duplicate registration.
- Changed construction to `register=False`, followed by explicit registration after path creation.
- Verified against upstream velib_python source; this is a source-level correction, not runtime verification.


## Follow-up verification of D-Bus fix — 2026-11-30
- Verified the explicit register() call was restored as an executable line after a formatting error in the first correction commit; reread the updated file from GitHub.
- Current D-Bus registration uses register=False in constructor and explicit register() after all paths are added.
- Still strictly static; no tests or runtime operations.


## Adapter-scoped BLE discovery — 2026-11-30
- Static review found that peripheral matching used the configured MAC but did not constrain the object path to the configured adapter. This could select a device object belonging to another adapter.
- Discovery now filters the matching device path to the configured `/org/bluez/hciN/` subtree and refuses to start discovery when the selected adapter is not powered.
- GitHub change committed and file reread; no tests or runtime operations performed.


## Decoder mapping cross-check — 2026-11-30
- Rechecked the JK02_32S decoder's offsets against the upstream syssi implementation, including the 32-cell slot count, enabled-cell bitmask at 54+16, and the doubled later-field offset (32 bytes).
- The current decoder's core offsets for the published voltage/current/capacity/temperature fields align with the inspected upstream mapping. This remains source comparison only; the synthetic tests and live data have not been executed.
- BLE transport remains the next static-review focus; package work is not yet release-ready.


## BLE signal subscription cleanup — 2026-11-30
- Static API research confirmed dbus-fast proxy interfaces support paired `on_properties_changed` and `off_properties_changed` callbacks.
- Transport session cleanup now explicitly unsubscribes its PropertiesChanged callback before notification/device/bus teardown, making cleanup intent explicit and repeatable.
- Commit verified by rereading src/bluez_transport.py. No tests or runtime operations performed.
- Further static review remains necessary; no package is release-ready.


## D-Bus initial-value safety review — 2026-11-30
- Replaced None initial values for exported numeric D-Bus measurement paths with numeric defaults; optional temperature and cell-statistics values now map to 0.0 when unavailable. `/TimeToGo` starts at -1 (unknown).
- This avoids relying on unsupported/uncertain D-Bus marshaling of Python None for numeric paths. Values are still marked not-connected until telemetry arrives.
- Static code review and GitHub readback only; no tests or runtime verification.


## D-Bus service metadata cleanup — 2026-11-30
- Removed unused imports and made the fixed service-name identity explicit as a class attribute.
- ProductId metadata set to a nonzero project-specific placeholder (still requires validation against Victron conventions on the test Pi before release).
- Static code review/readback only; no tests or runtime operations performed.


## BLE connection timeout safeguard — 2026-11-30
- Wrapped initial transport connection/discovery in a 60-second asyncio timeout so the reconnect loop is not held indefinitely by connection setup.
- Static code change and GitHub readback only; not executed.


## SetupHelper package skeleton — 2026-11-30
- Added package metadata (`version`, `gitHubInfo`), SetupHelper prompt script, service run/log scripts and a configuration example.
- Service startup creates a persistent `/data/etc/jk-bms-venus-monitor.json` template when absent and exits rather than attempting BLE with an empty MAC.
- Script executable modes set via Git tree commit; readback confirmed earlier. Runtime package path and service lifecycle remain unverified; this is not yet a release/installable package.


## SetupHelper service-install action correction — 2026-11-30
- Upstream SetupHelper v6+ ServiceResources/CommonResources were inspected directly. Confirmed the documented endScript action is `INSTALL_SERVICES` (plural), and install/uninstall is handled by helper service lifecycle functions.
- setup now sources IncludeHelpers and invokes `endScript INSTALL_SERVICES`; prior generic standardPromptAndActions usage was removed.
- Static repository change/readback only; actual helper execution and install/uninstall remain unverified and require user approval.


## Main-loop failure handling — 2026-11-30
- Static review found that an unexpected terminal exception from the BLE worker was logged but left the GLib main loop running indefinitely.
- `src/main.py` now requests GLib loop termination on terminal worker exception; disconnect state is still queued in the worker's finally block.
- No runtime verification.

## Remaining static-review risk
- D-Bus service instance collisions and stale-data display behavior outside BLE reconnect cycles remain unresolved.
- Service package location assumptions, config-preservation behavior on uninstall, and install package content placement remain unverified.


## D-Bus metadata review — 2026-11-30
- `/Mgmt/ProcessVersion` previously reported `development` despite package metadata; changed it to `0.1.0` for consistency.
- Static review notes: fixed bus name means a single instance of this service; `/DeviceInstance` remains operator-configurable and potential collisions with other battery services must be checked on target.
- `/TimeToGo` remains a placeholder (-1), and custom `/System` cell-statistics paths have not been verified against Venus GUI consumers.
- Disconnected state is flagged, but measurements retain last values. This is intentionally not treated as fresh data; UI interpretation remains target validation item.


## BLE write-mode compatibility review — 2026-11-30
- Static inspection found that the characteristic capability check accepted `write-without-response` alone, but requests were always sent using BlueZ's default write mode.
- Transport now selects BlueZ `type=command` when the characteristic lacks regular `write` but supports `write-without-response`; otherwise it retains the default request mode.
- Commit was reread. No runtime tests, BLE connection, build or device operation performed.


## BLE cleanup state review — 2026-11-30
- Added explicit session-connected tracking so cleanup only attempts Device1.Disconnect after a successful Connect call; state resets during cleanup.
- Commit reread from GitHub. No tests or runtime operations performed.


## BLE periodic-write follow-up — 2026-11-30
- Found a follow-up omission during reread: initial requests used the negotiated write mode, but periodic polling still passed empty options.
- Periodic 0x96/0x97 writes now also use the negotiated options. Commit readback verified. No testing or device operation performed.


## Setup service configuration wait — 2026-11-30
- Service run script creates the configuration template if absent, then waits in 15-second intervals for a syntactically MAC-shaped address instead of exiting into a runit restart loop.
- Static readback verified. This is only a shell-level gate; full JSON validation still occurs in Python and remains untested.


## Canonical consumed-Ah path correction — 2026-11-30
- Victron battery-service reference documents `/ConsumedAmphours`; the scaffold previously used noncanonical `/ConsumedAh`.
- Corrected the published path and update mapping to `/ConsumedAmphours`. Static GitHub readback verified. Runtime consumer behavior remains untested.


## Further D-Bus review — 2026-11-30
- Standard battery monitor path `/ConsumedAmphours` was corrected earlier.
- `/DeviceInstance` remains configurable but currently defaults to 0; official D-Bus conventions make the instance a uniqueness identifier. Do not select or claim a conflict-free instance until the test target's services are inspected.
- `/TimeToGo` remains a sentinel (-1), and custom `/System/...` cell statistics are not confirmed as consumed by the GUI. These are explicitly deferred validation items.


## SetupHelper install-action correction — 2026-11-30
- Static review found that `setup` invoked `INSTALL_SERVICES` but omitted the `INSTALL_FILES` action. This could leave package files uninstalled by SetupHelper.
- Corrected the action list to `INSTALL_FILES INSTALL_SERVICES`; commit was verified and `setup` reread from GitHub.
- This is a source/documentation correction only. SetupHelper execution, package install/uninstall and service behavior remain untested and require explicit approval.


## SetupHelper prompt/lifecycle correction — 2026-11-30
- Upstream genericSetupScript was inspected. The package setup script must set `standardPromptAndActions='yes'` before sourcing IncludeHelpers for the standard install/uninstall prompt and automatic lifecycle.
- Replaced the previous direct endScript invocation with that documented standard flow. SetupHelper handles its standard install/uninstall actions; no custom prompt was added.
- Static GitHub correction/readback only; package execution remains untested.


## Static-review handoff — 2026-11-30
- The current static-review pass and SetupHelper skeleton are considered sufficient to begin the first controlled installation attempt on the designated clean Venus OS 3.85 test Pi.
- This is a test-install handoff, not a release claim. BLE connection, live decoding, D-Bus registration, systemcalc/regulation effects, service lifecycle and uninstall/config preservation are still unverified.
- Next validation sequence: install through SetupHelper; inspect package/service installation; configure the JK-BMS MAC; start/observe the service; confirm BLE telemetry; inspect D-Bus identity and values; observe systemcalc and charge-control behavior; then test stop/uninstall and config preservation.
- No test, installation, service start, build or device operation has been performed. The user must explicitly authorize the test Pi operation.


## Version baseline — 2026-11-30
- This repository starts its own version sequence at 0.1.0. Legacy development suffixes from earlier project contexts are not used.


## First test-Pi BLE startup finding — 2026-11-30
- User-installed v0.1.0 package registered `com.victronenergy.battery.jkbmsmon` and appeared in GUI v2, but displayed measurements remained zero.
- Test-Pi log reported `RuntimeWarning: coroutine ... property_getter was never awaited` from `src/bluez_transport.py` during BLE transport setup.
- Static code review identified `self.characteristic.get_flags()` as a property getter call without `await`; changed it to `await self.characteristic.get_flags()`.
- The service process was observed running (`python3 -m src.main`), supervised, with its log process. The MAC-address wait was passed; the config contained a valid address.
- Corrective GitHub commit is static code only. It has not yet been installed or runtime-verified on the test Pi.


## Patch release — 0.1.1 — 2026-11-30
- Bumped package and D-Bus ProcessVersion to 0.1.1 so SetupHelper can offer the corrective update.
- Includes the awaited BlueZ characteristic flags getter correction.
- Test-Pi update and live BLE telemetry remain pending.


## Test-Pi runtime diagnostic finding — 2026-11-30
- User installed 0.1.1 and confirmed the awaited characteristic flags getter is present on the Pi. After restarting the supervised process and rebooting the test Pi, repeated `dbus_fast` message-reader EOFError warnings appeared during reconnect attempts. The original transport exception is currently swallowed by the reconnect loop, so these EOF errors do not establish the root cause.
- Added explicit exception logging in the BLE reconnect loop as diagnostic patch 0.1.2. This is a GitHub code/documentation change only; no tests, build, install or device operation performed by the assistant.
- Next runtime diagnostic requires the user to install 0.1.2 on the designated test Pi and inspect fresh log entries; no camper production Pi operation.


## BLE write marshalling failure — 2026-11-30
- User-provided v0.1.2 test-Pi log pinpointed a `TypeError: can't concat list to bytearray` in dbus-fast marshalling when `call_write_value` received `list(build_read_request(...))`.
- The request builder already returns `bytes`; transport calls now pass those bytes directly for initial and periodic 0x96/0x97 writes, rather than converting them to a Python list.
- Corrective patch version 0.1.3 committed and readback verified. No tests, builds, installations, restarts or device operations performed by the assistant.


## Milestone — confirmed working fallback 0.1.3 (2026-11-30)
<badge>FUNCTIONAL BASELINE — FROZEN</badge>
- **User-confirmed live test:** version 0.1.3 successfully connects to the JK-BMS and receives real telemetry.
- It registers/presents as a battery in Venus OS and is visible as a battery on the Venus OS display. This is the key functional milestone.
- **Version 0.1.3 is frozen and must not be changed.** Preserve it as a dependable fallback. Do not edit, amend, replace, or rebuild its source/package under the 0.1.3 version label.
- All new development begins at **0.1.4**.
- Known limitation: BLE session is unstable and repeatedly disconnects/reconnects every few seconds, causing repeated audible JK-BMS connection beeps.
- Next technical focus: compare the BLE session/connection and request-handling approach with the user's BTInfoScreen implementation, which reportedly stays connected after startup. This is a research hypothesis, not a confirmed root cause.
- No new runtime tests, builds, installations, service actions or hardware operations were performed as part of documenting this milestone.


## BLE stability investigation — 2026-11-30 (research, no code changes)
- Compared current v0.1.3 transport polling behavior against the user's BTInfoScreen configuration and the upstream syssi ESPHome JK-BMS component.
- BTInfoScreen uses the upstream `jk_bms_ble` component with `auto_connect: false`, an explicitly initiated connection, and `throttle: 5s`. The upstream component requests device information on notification registration and requests cell/status data only until a valid status frame has arrived; its periodic update then does not repeatedly send 0x96/0x97 once the status stream is established.
- Current JKBMS-Venus-Monitor transport sends both 0x96 and 0x97 on initial connect and then repeats both requests every 5 seconds (0.25-second spacing) indefinitely while the session is healthy.
- Protocol documentation indicates the JK-BMS automatically streams cell/status frame 0x02 after the required initial requests are acknowledged. This makes recurring polling appear unnecessary once the stream is active.
- **Leading hypothesis:** the repeated 0x96/0x97 polling in our transport is a significant behavioral difference and a strong first candidate to remove in v0.1.4. It is not yet proven to cause the disconnects.
- Proposed bounded v0.1.4 experiment: preserve 0.1.3 completely; change only the polling behavior to send the initial read requests once (with safe acknowledgement/telemetry-start handling), then rely on notifications. Keep connection/session and watchdog behavior otherwise unchanged initially, so the test isolates this variable.
- Secondary research item: verify BlueZ GATT characteristic selection, since protocol documentation describes distinct command and notification handles despite shared UUID; inspect the actual BlueZ object mapping before making any change. This is not currently established as a defect.
- No code, tests, builds, installations, service actions or hardware operations were performed during this research.


## v0.1.4 — reduced BLE polling experiment (2026-11-30)
- Started development from the frozen v0.1.3 baseline on branch `v0.1.4`; v0.1.3 itself remains unchanged.
- The transport still sends the initial 0x96 and 0x97 read requests once after notifications are enabled.
- After that initial sequence, v0.1.4 no longer sends recurring 0x96/0x97 requests. It relies on the JK-BMS notification stream and retains the 20-second valid-frame watchdog and reconnect behavior.
- This isolates the recurring-polling variable as far as the transport loop allows; the underlying cause of v0.1.3 disconnects remains a hypothesis, not a confirmed diagnosis.
- No tests, builds, installations, service actions or hardware operations were performed. Runtime validation is for the user's designated clean test Pi and requires their action.


## v0.1.4 live test — first positive stability confirmation (2026-11-30)
- User reports that after installing/testing v0.1.4 the JK-BMS audible connection beeps have stopped.
- The monitor continues to receive changing telemetry values, including immediate visible changes when a charger is connected and small changes in charging current.
- User is confident the BLE connection remains continuously established during these observations; no reconnect behavior was noticed.
- This is strong positive live evidence for the v0.1.4 reduced-polling change. It is an initial observation, not yet a prolonged endurance test or quantified reconnect-free duration.
- The user-observed results support the hypothesis that stopping recurring 0x96/0x97 polling after initial requests improves session stability. Cause is still not proven conclusively.
- No additional test, installation, service operation or device action was performed by the assistant as part of documenting this report.



## v0.1.5 user live observations and v0.1.6 plan (2026-12-01)
- User reports that the displayed battery voltage/current rounding appears correct in Venus OS (example shown: 13.41 V and 9.88 A).
- Individual cell voltages remain not visible in the Venus OS detail view during the user's test, despite the v0.1.5 paths being added; GUI consumption remains unresolved.
- Consumed Ah display is sometimes shown with excessive decimal places. Planned correction: display formatting to 2 decimals only.
- TimeToGo showed a malformed/odd display (e.g. 23h and a negative minute value). Static source inspection confirmed v0.1.5 initializes TimeToGo to -1 and never updates it. v0.1.6 now computes seconds to empty while discharging (JK current negative, threshold 0.1 A) from remaining Ah/current, bounded to 0..864000 seconds; while charging, near zero current, unavailable capacity, or disconnected, it publishes Victron's 864000-second maximum instead of an invalid sentinel. This is a simple estimate to zero capacity, not a configurable discharge-floor prediction.
- User requests the JK-BMS transmitted device name rather than generic "JK-BMS Monitor" to distinguish units. v0.1.6 decodes name from type-0x03 device-info frame bytes 46..61 (null-terminated) and applies it to D-Bus /CustomName; fallback remains configured name if no valid name frame is received.
- v0.1.6 static implementation prepared; no tests/build/install/service/device operation performed. v0.1.4 remains unchanged; v0.1.3 remains frozen.


## v0.1.6 — confirmed live test (2026-12-01)
- The user confirmed the installation/update was initially not properly accepted; the Pi had continued running v0.1.5. After correctly confirming the installation, the live D-Bus service and Venus OS GUI now reflect v0.1.6.
- Screenshots confirm the battery custom name is displayed as **Boot 1 100Ah** (JK-BMS discovery name), replacing generic JK-BMS Monitor.
- Consumed Ah is now displayed cleanly with two decimal places (example screenshot: 42.08 Ah).
- TimeToGo now displays **10d 0h** rather than the previous malformed 23h/-1381m output. This is the maximum/unknown-time presentation when not in a meaningful discharge-time condition, as expected from the implementation.
- A dedicated **Cell Voltages** entry is now visible in Venus OS. Earlier v0.1.5 testing had not shown individual cell details in the UI; the v0.1.6 installation and GUI now show the separate cell-voltage page entry.
- User reports that all v0.1.6 changes are working and expresses strong satisfaction with the result. This is positive live validation on the user's Venus OS system.
- No additional actions were performed by the assistant on the Pi; validation was based on user screenshots and reported installation confirmation.


## 2026-12-02 — Development baseline for v0.1.7
- Protected recovery branch: `recovery-v0.1.6`, created from the confirmed v0.1.6 main commit `091d281641cb0a94cee7116a7b3b2effd846e19b`.
- Development branch: `main`, starting from the same v0.1.6 baseline. Package and SetupHelper metadata now identify the development version as v0.1.7.
- The first dual-device implementation pass is recorded above and in `CHANGELOG.md`; it is static-code work and has not been runtime-validated.
- A failure or reconnect of one device must not interrupt or cross-contaminate the other device.
- Detailed scope, implementation progress and remaining review items: `V0.1.7_MULTI_BMS_PLAN.md`.


## v0.1.7 static review pass 2 — 2026-12-02
- Re-read the current multi-device configuration, main supervisor, D-Bus service, BlueZ transport, SetupHelper run gate and configuration tests on `main`.
- Static review found the two worker paths retain separate configuration, transport, D-Bus service and callbacks; the supervisor's per-device retry loop does not intentionally terminate the other worker. No new cross-device data-routing or control-path issue was identified in the reviewed files.
- The SetupHelper shell gate is deliberately only a MAC-shape check; full JSON/device validation remains in Python. A malformed or incomplete config can therefore reach Python, fail validation and be restarted by the service supervisor. This is a configuration-error/logging concern, not proof of valid configuration.
- No GitHub Actions workflow-dispatch or remote test-execution action is available through the connected GitHub tools. The unittest suite has therefore not been executed; no local/alternate execution environment was used.
- Remaining before installation: execute the tests in an authorized environment, check DeviceInstance values against all battery services on the test Pi, then perform the user-led dual-BMS runtime validation. Do not install v0.1.7 yet.


## v0.1.7 GitHub Actions test workflow — 2026-12-02
- Added `.github/workflows/tests.yml` on `main`.
- The workflow runs the repository's Python unittest discovery for `tests/test_*.py` on pushes and pull requests targeting `main`, and supports manual dispatch.
- Uses GitHub-hosted Ubuntu with Python 3.12 and read-only repository contents permission. It does not install project/runtime dependencies, access a Raspberry Pi, start services, or perform hardware operations.
- Workflow file committed; execution result is pending GitHub Actions.
- Do not install v0.1.7 until the workflow result is green and the target DeviceInstance values are checked on the clean test Pi. Simultaneous BLE/runtime validation remains a separate user-led step.


## 2026-12-02 — GitHub Actions first test result and float assertion correction
- The first complete GitHub Actions run executed 18 unit tests: all seven configuration tests and the frame/request tests passed; one decoder test failed because it compared decimal floating-point cell voltages and derived min/max/delta values with exact equality.
- The decoder's calculations were left unchanged. Updated only `tests/test_jk02_32s.py` to use `assertAlmostEqual` for the decimal cell-voltage values and their derived min/max/delta values, matching normal binary floating-point representation.
- Commit: `aa1637d7ba40d7c0ae62f4bad05c470dc4a06592`. Commit metadata and updated test file were verified by rereading GitHub.
- GitHub Actions will run again automatically on this push. The corrected suite has not yet been confirmed green. No local test command, build, install, service or device operation was run.
- v0.1.7 remains uncleared for test-Pi installation pending a successful full test run, DeviceInstance collision checks on the target, and two-device runtime validation.


## 2026-12-02 — GitHub Actions unit tests passing
- GitHub Actions run #4 (`46918182700`), on code commit `aa1637d7ba40d7c0ae62f4bad05c470dc4a06592`, completed successfully on Ubuntu with Python 3.12.16.
- All 18 discovered unit tests passed, including the seven dual-device/legacy configuration tests, JK02_32S decoder tests, frame tests and read-request tests.
- The only code change after the initial failing run was the test-only floating-point comparison correction; decoder implementation was not changed.
- This confirms the current unit-test suite on GitHub Actions only. It does not validate BLE concurrency, D-Bus service registration, DeviceInstance uniqueness on the target, Venus OS systemcalc/regulation behavior or package lifecycle.
- No test Pi, camper Pi, installation, service, build or hardware operation was performed.


## 2026-12-02 — v0.1.7 corrective package prepared for SetupHelper
- User confirmed the practical SetupHelper workflow supports downloading/reinstalling the same package version. The corrective package therefore remains v0.1.7; package metadata, `gitHubInfo` and D-Bus `/Mgmt/ProcessVersion` are not incremented.
- The corrected source on `main` includes the independent D-Bus connection fix from `b8bcad6b6f92dec81155464835a1a08632d927fb`. GitHub Actions previously passed all 18 unit tests on the code before this D-Bus correction; that run does not validate the correction.
- Prepare the SetupHelper branch `v0.1.7` from the reviewed `main` head. The existing `gitHubInfo` value already points to `Alfa1750:v0.1.7`.
- This is package preparation only. No installation or service operation is performed by the assistant. The user will perform the next installation on the designated clean test Pi.
- Before interpreting dual-BMS results, confirm both configured `DeviceInstance` values are free among existing battery services on that test Pi. Camper production Pi remains excluded.

## BLE connection lifecycle correction — 2026-12-02
- Reconciled the active development branch: the earlier adapter-lock implementation existed on branch `v0.1.7`, but was absent from `main`. Per the user's workflow decision, `main` is the sole active development branch for version 0.1.7; the protected `recovery-v0.1.6` remains untouched.
- On `main`, commit `a14a409dbf12bd778461a7fd8068c4c6003b0c08` adds a per-adapter asyncio lock around connection setup and session cleanup.
- The 60-second timeout now applies to connection setup only after the worker acquires the adapter lock. Waiting for the other BMS worker's turn no longer consumes that connection timeout.
- Failed setup cleanup is performed before releasing the lock. Normal session cleanup also acquires the same lock, preventing StopNotify/Disconnect from overlapping another worker's Connect/discovery setup.
- The lock is released after notification subscription succeeds; healthy notification sessions for both BMS devices can remain active concurrently.
- GitHub commit was confirmed and `src/bluez_transport.py` reread. No tests, builds, installations, service operations or Pi actions were performed. Runtime behavior remains unverified on the test Pi.


## BlueZ pending Connect cancellation — 2026-12-02
- Follow-up static review of the remaining `Operation already in progress` symptom checked the official BlueZ `org.bluez.Device1` API. It explicitly documents that `Disconnect()` can cancel a preceding `Connect()` call before its reply has arrived.
- The transport previously set its connected flag only after `call_connect()` returned. A timeout/cancellation during that await could therefore leave a BlueZ connection attempt pending while cleanup skipped `Disconnect()`.
- Added `_connect_attempted`, set immediately before awaiting `Device1.Connect`. Cleanup now calls `Device1.Disconnect` when either a connection succeeded or a Connect attempt had begun, then resets both flags.
- Implemented on `main` in commit `b8c053e21c9356e92617855f067225cba7bc4657`; commit and source readback verified. This is a source-level correction, not runtime proof. No tests, builds, installations, service operations or Pi actions were performed.

## 2026-12-02 — BlueZ local LE connection-abort lifecycle handling
- Static comparison with Bleak's BlueZ backend identified an important lifecycle difference: Bleak subscribes to Device1 connection-state changes before Connect and, for `le-connection-abort-by-local`, waits for the connection/disconnection lifecycle before retrying instead of immediately issuing Disconnect.
- Updated `src/bluez_transport.py` on `main` to subscribe to Device1 PropertiesChanged before connecting, inspect the initial Connected state, and recognize the exact BlueZ error name/text using dbus-fast's documented DBusError `type` and `text` attributes.
- For this specific error, the transport no longer marks the pending attempt for generic Disconnect cleanup. It waits up to 5 seconds for a Connected transition, checks the current property if no transition arrives, and if a connection was observed waits up to 25 seconds for its disconnect before retrying. The bounded inner retry count is three; the existing outer reconnect loop remains.
- Device1 signal subscription is removed during session cleanup. Existing per-adapter serialization, cached-device preference, GATT notification flow, JK read-request allowlist, and independent device workers remain unchanged.
- Commit `5e4cb958d790e4380ad87e7a7480de143603c0f3` created on `main`; source file was fetched again and the new watcher/error handling was verified by readback.
- Static change only. No tests, builds, installations, service starts or Pi/device operations were performed. The runtime effect on Venus OS 3.85 / BlueZ 5.72 remains unverified.
- `dbus-ble-sensors` is a protected runtime dependency for the user's Mopeka and Ruuvi sensors and must not be stopped, disabled, restarted, reconfigured or otherwise altered. The camper Pi and ESP32 BLE connection remain out of scope.

- Follow-up static review: latched the observed Connected state when it is recovered by a property read (not only by signal) and after a successful Connect reply, ensuring a subsequent Connected=false signal can complete the abort lifecycle wait. This is included in the follow-up source commit; no runtime operations were performed.


## 2026-12-02 — Do not retry Connect before BlueZ confirms disconnect
- User-provided v0.1.7 test-Pi logs showed repeated `le-connection-abort-by-local` followed by a connection timeout. Static review of the previous retry path found that when no `Connected=True` signal arrived within five seconds and a property read still returned false, the code immediately issued another `Device1.Connect` on the same D-Bus session.
- Compared this behavior with Bleak's BlueZ backend, which waits for the BlueZ disconnect lifecycle event before retrying after this specific error.
- Updated `src/bluez_transport.py`: a false Connected property after the initial wait now abandons the current session instead of issuing another Connect; when Connected is observed, the transport records the active session and waits for the matching disconnect before retrying. Added explicit Connected=True/False and retry lifecycle logs. The existing bounded 25-second disconnect wait and 60-second overall connection timeout remain in place.
- Source commit `ce9f7dffb1f82adea992892efcbcf949a582bc78` was verified and reread from GitHub. This is a static correction based on log evidence and upstream comparison; runtime behavior remains unverified.
- No tests, builds, installations, service starts or Pi/device operations were performed. The user must install/retest on the clean test Pi. No Bluetooth services or other BLE users were disturbed.


## Aanvullende BLE-waarneming: ESP32-S3 losgekoppeld — 2026-12-02
- De gebruiker bevestigt dat de eerder genoemde ESP de ESP32-S3 Waveshare-display is die via BLE met de Raspberry Pi communiceert.
- Na het loskoppelen van deze ESP begonnen de JK-BMS’en hoorbaar te piepen; nadat de ESP enige tijd losgekoppeld bleef, kwamen de piepjes opnieuw.
- Dit is een niet-gecontroleerde, niet-reproduceerbare temporele aanwijzing voor mogelijke interactie tussen de ESP32-S3 BLE-link en JK-BMS BLE-activiteit op de gedeelde controller.
- De betekenis van de piepjes is niet vastgesteld. Er zijn geen gelijktijdige BlueZ/HCI-logs; de waarneming bewijst geen succesvolle verbinding en geen causaliteit.
- Geen isolatie-experiment of wijziging aan BLE-services, adapter of apparaten uitgevoerd of geautoriseerd. Zie `BLE_DIAGNOSTIC_2026-12-02.md` voor de volledige kwalificatie en beperkingen.
