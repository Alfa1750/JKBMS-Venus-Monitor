# BLE and decoder implementation research

## Target
Initial target protocol is JK02_32S, based on the verified BT Info Screen configuration and upstream syssi ESPHome decoder. Scope is read-only measurements.

## Frame handling observed in upstream source
- Frame preamble: `55 AA EB 90`.
- Message type is byte index 4 in the assembled frame.
- Upstream currently treats responses as 300-byte frames, minimum response size 300.
- Checksum is additive byte sum of bytes 0 through 298, compared with byte 299.
- BLE notifications may split frames; upstream has a frame-buffer/assembly stage, detects the preamble and handles accumulated notifications.
- For JK02_32S, the decoder applies a cell-data offset of 16 bytes (and later doubles this offset for subsequent fields, yielding the 32-byte adjustment for fields beyond the initial region). This distinction must be ported carefully and verified against test frames.

## JK02_32S read-only fields identified
From upstream `decode_jk02_cell_info_`:
- Cell voltages and resistances arrays; for initial scope prioritize cell voltage values and omit resistance unless specifically needed.
- Min/max/average cell voltage, min/max cell index and delta.
- Total voltage, signed current, derived power.
- MOS temperature and temperature sensors 1/2.
- Balancing current/status, SOC, remaining and nominal capacity, cycle count, cycle capacity, SOH, total runtime.
- Charging/discharging state bits and other status bits. Only include fields useful for a monitor; do not include control/configuration data or write operations.

## Suggested first monitor data set
1. Battery voltage, current, power, SOC.
2. Remaining capacity and nominal/full capacity (only after validating semantics).
3. MOS temperature and temperature sensors.
4. Cell count, cell voltages, min/max/delta (optional for initial D-Bus service; decoder can retain them).
5. Connection state and last-valid-frame timestamp.

## BLE transport investigation
- Existing reference `dbus-serialbattery` JK BLE code uses Bleak (asyncio) for connect, notifications and GATT writes. The prior Venus OS install experience with Python dependency/native builds means Bleak cannot be assumed to be available or uncomplicated.
- Avoid restarting Bluetooth daemon, rfkill manipulation or any Bluetooth-stack reset behavior from that reference driver.
- Candidate transport paths to research: existing BlueZ D-Bus API via system Python/D-Bus integration, versus a narrowly scoped Bleak dependency if Venus OS package compatibility can be verified without installing anything. No choice is made yet.
- Venus OS's installed Python/BlueZ environment and permissions have not been verified from a target device; do not claim a transport is confirmed.

## Read-only protocol adaptation boundary
- No command queue, configuration writes, time-setting, register writes, protection settings, charge/discharge controls or SOC reset logic.
- Requests to obtain measurement frames must be isolated and reviewed as protocol read requests only; no write/configuration commands.
- Retain upstream Apache-2.0 license/notice and modification attribution if code is derived.

## Test strategy before device tests
- Unit tests for frame preamble/resynchronization, split notification assembly, invalid checksum, wrong length and frame type.
- Adapt upstream captured/faker frame fixture(s) with attribution and verify expected values against upstream test assertions.
- Unit tests for 32S offset and cell count.
- Test BLE transport separately from decoder using recorded frames.
- Live BLE test on the designated test Pi only, after explicit user approval.

## Current conclusion
Decoder adaptation is technically well-scoped. The main unresolved decision is BLE transport/runtime compatibility on Venus OS, not the JK protocol itself. Do not start installation or live device testing without explicit authorization.

## Request frame structure review
- Reviewed the upstream command-frame structure: 20 bytes, preamble, register/address at byte 4, length at byte 5, payload bytes 6–18, checksum at byte 19.
- Corrected the local read-request builder to emit zero-length, zero-payload read requests for the allowlisted 0x96/0x97 registers. Synthetic tests updated; not executed.
- The ACK timing, BLE connection flow and request acceptance remain unverified on hardware.


## Venus OS transport architecture — implementation constraints
- Environment probe supports Python `dbus_fast` and BlueZ 5.72, with no Bleak dependency. Direct BlueZ D-Bus is the preferred implementation candidate.
- Transport should use BlueZ `org.bluez` ObjectManager and Adapter1 discovery, Device1 connection, GattService1/GattCharacteristic1 enumeration, and notifications/write operations. This is a design choice, not a confirmed live compatibility result.
- Identify the JK peripheral by configurable MAC address rather than broad name-only selection; connection and service discovery must be bounded and retryable.
- Locate service UUID `FFE0` and characteristic UUID `FFE1`; verify notification and write capability flags before use. UUID alone is not proof of correct device or operation.
- Notifications must feed the existing frame assembler. Separate 20-byte ACKs and non-telemetry bytes from 300-byte telemetry frames; only valid telemetry frames may refresh the data freshness timer.
- Send only the isolated read requests `0x96` and `0x97`, with a conservative interval and no concurrent writes. No configuration or protection-setting frames are permitted.
- Transport lifecycle must cleanly stop notifications and disconnect on shutdown; reconnect attempts must not restart or reset BlueZ/rfkill/system services.
- Transport and decoder code remain untested. No runtime, GATT or Pi test has been performed.
