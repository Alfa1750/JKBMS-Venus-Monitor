# JK-BMS Venus Monitor

A standalone Venus OS monitor for up to two JK-BMS devices over Bluetooth LE. Each configured BMS is exposed as its own read-only Victron battery D-Bus service.

## v0.1.7 scope

- Support one or two JK-BMS devices (JK02_32S protocol).
- One independent BLE transport/session and reconnect lifecycle per BMS.
- One unique D-Bus battery service per BMS, with a unique DeviceInstance.
- Independent device name, telemetry, cell voltages, consumed Ah and TimeToGo.
- Existing v0.1.6 single-device configuration remains supported.
- Read-only monitoring only: no CCL/DCL/CVL, DVCC or other charge-control paths.
- No MQTT, Node-RED, dbus-serialbattery or Bleak dependency.

## Configuration

New multi-device configuration uses a `devices` array. See [config.example.json](config.example.json). Each entry has its own Bluetooth `address`, `adapter`, `instance` and optional `device_name`.

The previous v0.1.6 top-level single-device format (`address`, `adapter`, `instance`, `device_name`) remains accepted for upgrade compatibility. Do not mix the legacy fields with the new `devices` array.

Bluetooth MAC addresses and DeviceInstance values must be unique within the configuration. In the new `devices` format, each `instance` must be supplied explicitly; the legacy v0.1.6 format retains its previous default. DeviceInstance values must also be unique across all battery services on the target Venus OS device, so check the existing services before choosing them. The example values are placeholders, not a claim that 0 and 1 are free on your system.

## Architecture

- Frame assembler and checksum validation: `src/jk_frame.py`.
- JK02_32S decoder: `src/jk02_32s.py`.
- Restricted read-request builder: `src/jk_requests.py` (0x96 and 0x97 only).
- Independent direct BlueZ D-Bus transports: `src/bluez_transport.py`.
- Multi-device configuration validation and legacy migration: `src/config.py`.
- Per-device measurement-only D-Bus service: `src/dbus_service.py`.
- Independent BLE worker supervision: `src/main.py`.

Each service has a stable MAC-derived D-Bus service name. The legacy single-device configuration retains the original service name. BLE workers share an asyncio supervisor but own separate transport objects, BlueZ D-Bus connections, sessions and callbacks.

## Branches and recovery

- `recovery-v0.1.6`: protected copy of the user-confirmed working v0.1.6 baseline. Do not modify.
- `main`: v0.1.7 dual-BMS development branch.

See [V0.1.7_MULTI_BMS_PLAN.md](V0.1.7_MULTI_BMS_PLAN.md), [BLE_DIAGNOSTIC_2026-12-02.md](BLE_DIAGNOSTIC_2026-12-02.md) for the current unresolved BLE/HCI investigation, [AGENTS.md](AGENTS.md), [PROJECT_STATUS.md](PROJECT_STATUS.md) and [CHANGELOG.md](CHANGELOG.md).

## Validation and safety

The v0.1.7 implementation is currently static-code work only and is **not yet runtime-validated**. No tests, builds, installations, service starts or device operations have been performed for this implementation.

- First runtime validation must take place on the designated clean test Raspberry Pi.
- Never operate on the camper production Pi without explicit user approval.
- Builds, tests, installation, service starts and device operations require explicit user approval.
- Do not claim that absence of control paths guarantees no influence on systemcalc or charger regulation until validated on the test Pi.
