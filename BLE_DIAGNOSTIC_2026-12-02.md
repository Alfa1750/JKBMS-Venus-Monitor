# BLE connection failure diagnostics — 2026-12-02

## Scope and status

This document records user-provided, read-only diagnostics from the designated Venus OS 3.85 test Raspberry Pi while running JK-BMS Venus Monitor v0.1.7 with two JK-BMS devices.

**Status: unresolved.** Neither JK-BMS currently reaches a connected BLE state through the monitor. The available evidence points to HCI/controller-transport instability as a significant area to investigate. It does not yet prove a root cause.

All commands in this investigation were read-only. No Bluetooth service, adapter, scanner, configuration, or device was stopped, restarted, reset, or reconfigured by the assistant. No build, test, installation, or runtime operation was initiated by the assistant.

## Configured JK-BMS devices

- Boot 1 100Ah — `C8:47:80:1C:24:DB`
- Boot 2 100Ah — `C8:47:80:23:27:B3`
- Adapter — `hci0`

The user-provided `bluetoothctl info` output showed for both devices:

- BlueZ knows the device and reports the expected name/alias.
- `Connected: no`, `Paired: no`, `Bonded: no`.
- Advertised UUID `0000ffe0-0000-1000-8000-00805f9b34fb` (JK service).
- Advertised UUID `0000fee7-0000-1000-8000-00805f9b34fb`.
- ManufacturerData key `0x0b65` and a value containing the corresponding device MAC.
- AdvertisingFlags `06`.

This establishes that both devices are visible to BlueZ and their advertisements are represented in its device information. It does **not** establish that a GATT connection can be created.

## JK monitor v0.1.7 runtime observations

After the latest v0.1.7 package installation, the user supplied the following log evidence:

- The transport finds each peripheral already present in the BlueZ ObjectManager cache and logs `already known to BlueZ ...; skipping discovery`.
- BlueZ reports `le-connection-abort-by-local` for both devices.
- The monitor's updated abort handling is present on the test Pi. The user read back `src/bluez_transport.py` and confirmed the code waits up to five seconds for a Connected transition, then reads the BlueZ `Connected` property.
- For Boot 2, the log explicitly reports: `BlueZ did not confirm a connection ... after le-connection-abort-by-local; abandoning this session before retry`.
- A subsequent log excerpt shows both Victron battery D-Bus services registering:
  - `com.victronenergy.battery.jkbmsmon_c847802327b3`
  - `com.victronenergy.battery.jkbmsmon_c847801c24db`
- The log also contains a general 60-second `asyncio.wait_for` timeout during a Connect attempt. The excerpts do not provide a complete, uninterrupted timeline for every attempt.

Interpretation: cache-first device selection and D-Bus service registration are working in the observed run. BlueZ is not confirming `Connected=True` after the local abort for at least the shown Boot 2 attempt. The current evidence does not implicate the JK frame decoder or GATT notification processing, because the failure occurs before an established connection is demonstrated.

## Bluetooth controller and kernel observations

User-provided `hciconfig -a` output:

- `hci0` type `Primary`, bus `UART`, status `UP RUNNING`.
- HCI version 5.0, LMP version 5.0.
- Manufacturer: Cypress Semiconductor (305).
- HCI revision `0x156`, LMP subversion `0x6119`.
- Reported RX/TX error counters: 0 at the time of this command.

User-provided `lsusb` output did not list a separate USB Bluetooth adapter. This is consistent with the UART-connected controller shown by `hciconfig`, but is not by itself a complete hardware inventory.

The sysfs driver symlink resolved to:

`/sys/devices/platform/soc/3f215040.serial/tty/ttyS0/driver`

This identifies the UART/ttyS0 driver path. It does not, by itself, identify the exact Bluetooth HCI protocol driver module.

Repeated kernel messages were observed in user-provided `dmesg` output, including:

- `Bluetooth: hci0: link tx timeout`
- `Bluetooth: hci0: Received unexpected HCI Event 00000000`
- `Bluetooth: hci0: Frame reassembly failed (-84)`
- `Bluetooth: hci0: Frame reassembly failed (-90)`
- `Bluetooth: hci0: Dropping invalid advertising data`
- `Bluetooth: hci0: ACL packet for unknown connection handle 1537`

The `link tx timeout` messages occurred repeatedly in clusters. These messages demonstrate HCI-level/controller-transport errors being reported by the kernel. They make the controller/UART/driver/firmware path an important investigation target. They do not independently identify which component is faulty.

## dbus-ble-sensors interaction: evidence and limits

The user-provided process listing showed all of the following running simultaneously:

- `/usr/libexec/bluetooth/bluetoothd -E -f /etc/bluetoothd...`
- `supervise dbus-ble-sensors`
- `/opt/victronenergy/dbus-ble-sensors/dbus-ble-sensors`
- `supervise jk-bms-venus-monitor`

The installed sensor binary reports version **0.35** when invoked with `--version` or `-V`.

Read-only inspection of the installed binary found references/symbols for:

- `hci_open_dev`
- `hci_le_set_scan_parameters`
- `hci_le_set_scan_enable`
- `hci_close_dev`
- `hci control socket`
- `ContinuousScan`

This supports that the binary contains code capable of opening an HCI device and issuing raw HCI scan-control operations. A strings/symbol inspection of a compiled binary does **not** establish when those functions are called, the current scan cadence, or whether the scanner caused the observed HCI errors.

The user read `/data/conf/settings.xml`; the setting is:

```xml
<ContinuousScan type="i" min="0" max="1" default="0" silent="False">0</ContinuousScan>
```

Therefore `ContinuousScan=0` is configured. This does not prove that all scanning is disabled; periodic/non-continuous scanning may still occur. The exact v0.35 scan scheduling and HCI open/close lifecycle have not yet been established from source code.

**Hypothesis only:** raw-HCI activity in dbus-ble-sensors may interact with BlueZ operations on the same controller. This is plausible enough to investigate because the sensor service and JK monitor share `hci0`, and the kernel reports HCI framing/time-out errors. It is not proven to be the root cause. The evidence so far does not justify disabling or changing dbus-ble-sensors.

## Protected operational constraints

- Do not stop, disable, restart, reconfigure, or otherwise interfere with `dbus-ble-sensors`; the user's Mopeka and Ruuvi sensors depend on it.
- Do not restart `bluetoothd`, power-cycle/reset `hci0`, use rfkill, or alter adapter state without explicit user approval.
- Do not disturb the camper production Pi or the ESP32 BLE connection.
- All further target diagnostics remain on the designated clean test Pi and read-only unless the user explicitly authorizes a specific change.
- The user controls all installations, tests, builds, service operations, and hardware/runtime experiments.

## Current conclusions

### Confirmed

1. Both JK-BMS devices are known to BlueZ and their advertising information is visible.
2. Both report `Connected: no` in the supplied BlueZ information.
3. The v0.1.7 monitor registers both Victron battery D-Bus services in the observed run.
4. The monitor encounters `le-connection-abort-by-local`; the updated code correctly abandons a session when BlueZ does not confirm Connected.
5. The kernel reports repeated HCI transport/framing errors on `hci0`.
6. The controller is a Cypress Bluetooth 5.0 device connected over UART.
7. dbus-ble-sensors 0.35 is running and its binary contains raw-HCI scan-control functions.
8. `ContinuousScan` is configured to `0`.

### Not established

- Whether dbus-ble-sensors is the cause of the HCI errors or JK connection failures.
- Whether periodic scans continue while `ContinuousScan=0`, and their timing/duration.
- Whether the root cause is in the Cypress controller, UART transport, kernel HCI driver, firmware, BlueZ, concurrent HCI use, or a combination.
- Whether a separate hardware/firmware fault exists.
- Whether either JK-BMS can connect successfully when the controller is otherwise idle. No isolation experiment has been authorized or performed.

## Next investigation steps

1. Obtain and inspect the exact upstream/source version corresponding to dbus-ble-sensors 0.35; determine the scan scheduling when `ContinuousScan=0`, raw-HCI socket lifecycle, scan interval/window, and whether scans overlap or contend with BlueZ central connections.
2. Identify the exact HCI UART protocol driver and firmware initialization path used by the target kernel/controller. The current sysfs symlink alone is insufficient.
3. Continue with read-only evidence collection first. Do not propose stopping or changing dbus-ble-sensors as a diagnostic shortcut.
4. Only after source review, present a narrowly scoped, low-risk diagnostic option for the user's approval. Preserve Mopeka/Ruuvi operation and the production camper system.

## Related implementation history

- v0.1.7 cached-BlueZ-device preference was committed on main as `5eed372e626769bdb19967d63e037e424d49b74e`.
- BlueZ local-abort lifecycle handling was committed on main as `5e4cb958d790e4380ad87e7a7480de143603c0f3`.
- The follow-up change to abandon a session when BlueZ does not confirm Connected, rather than immediately retrying Connect in the same session, was committed on main as `ce9f7dffb1f82adea992892efcbcf949a582bc78`.
- These are source-level corrections. The current test-Pi logs show the local abort still occurs; no successful BLE connection has yet been demonstrated.


## Aanvullende gebruikerswaarneming — ESP32-S3 BLE-link (2026-12-02)

De gebruiker verduidelijkt dat met “ESP” de **ESP32-S3 Waveshare-display** wordt bedoeld, die via BLE met de Raspberry Pi communiceert.

De gebruiker meldt twee opeenvolgende, maar niet gecontroleerd gereproduceerde waarnemingen:

1. Nadat de ESP32-S3 BLE-link werd losgekoppeld, begonnen de JK-BMS’en hoorbare piepjes te geven.
2. Nadat de ESP enige tijd losgekoppeld bleef, kwamen de piepjes opnieuw.

Dit is een relevante temporele aanwijzing dat de aanwezigheid of BLE-activiteit van de ESP32-S3 mogelijk samenhangt met het BLE-gedrag van de JK-BMS’en of de gedeelde `hci0`-controller. De waarneming is echter niet reproduceerbaar en er zijn geen gelijktijdige BlueZ-, HCI- of monitorlogs die aantonen wat er op dat moment gebeurde.

**Interpretatiegrenzen:** de piepjes zijn niet geïdentificeerd als een specifieke JK-BMS BLE-statusmelding. We weten niet of ze wijzen op een nieuwe verbinding, een verbroken verbinding of een reconnect-poging. De waarneming bewijst niet dat de ESP de oorzaak is, noch dat de JK-BMS-monitor op dat moment een verbinding tot stand bracht. Mogelijke verklaringen blijven onder meer veranderde controllerbelasting/timing, beëindiging van andere BLE-activiteit of een toevallige BMS-gebeurtenis.

**Vervolg:** behandel dit als een onbevestigde aanwijzing voor mogelijke interactie tussen de ESP32-S3 BLE-link en de JK-BMS BLE-verbindingen op de gedeelde Raspberry Pi-controller. Geen apparaten, services of Bluetooth-instellingen wijzigen om dit te reproduceren zonder voorafgaande expliciete toestemming. De bestaande veiligheidsgrenzen rond `dbus-ble-sensors`, `bluetoothd`, `hci0` en de camperinstallatie blijven ongewijzigd.
