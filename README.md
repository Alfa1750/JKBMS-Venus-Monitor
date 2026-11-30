# JK-BMS Venus Monitor

A lightweight standalone Venus OS monitor reading JK-BMS over BLE and publishing monitoring data through Victron D-Bus.

## Scope
- One JK-BMS, initial protocol target JK02_32S.
- Read-only monitoring values.
- Minimal Python application and Victron D-Bus battery service.
- Test Pi only for initial validation.

## BLE reference
BT Info Screen uses the external `syssi/esphome-jk-bms` component, `jk_bms_ble`, protocol JK02_32S, throttled at 5s. The upstream component source and test frames are being used as protocol reference. Its Apache-2.0 license must be retained for derivative ported material. Its ESPHome C++ implementation is not directly usable on Venus OS; decoder adaptation and BLE transport work remain.

## Safety boundary
Monitoring only: no CCL/DCL, CVL, DVCC or other charge-control signals. Actual system behavior must be validated on the test Pi.

## Installer
SetupHelper-compatible installation/uninstall package is intended. SetupHelper itself will not be vendored.

See [PROJECT_STATUS.md](PROJECT_STATUS.md) and [AGENTS.md](AGENTS.md).
## Decoder and BLE design
See [BLE_DECODER_DESIGN.md](BLE_DECODER_DESIGN.md) for protocol frame handling, data scope, transport research and testing approach. The BLE runtime choice is not yet verified.

## Test target
A clean test Raspberry Pi running Venus OS 3.85 is available for compatibility checks. See [VENUS_OS_385_PROBE.md](VENUS_OS_385_PROBE.md) for a read-only environment probe; no installation or live BLE test is initiated automatically.

## Decoder scaffold
A first isolated frame-assembly and checksum-validation module is in `src/jk_frame.py`; synthetic tests are in `tests/`. It is not yet a full decoder or BLE application, and tests have not been run.

## JK02_32S decoder
The repository now includes a read-only JK02_32S field decoder in `src/jk02_32s.py`, plus synthetic tests. Field mapping is attributed in `LICENSES/NOTICE.md`. Neither decoder tests nor live frame validation have been performed.

## Venus OS 3.85 compatibility probe
The clean test target reports Python 3.12.15, dbus-python/GI/dbus-fast, BlueZ 5.72 and Victron velib_python available. Bleak is absent; the implementation will investigate direct BlueZ D-Bus transport. This is environment confirmation only, not a BLE connection or D-Bus behavior test.
