"""Direct BlueZ D-Bus GATT transport candidate for JK02_32S.

This module is intentionally isolated and has not been runtime-tested on Venus OS.
Only allowlisted JK read requests are written to the GATT characteristic.
"""
from __future__ import annotations

import asyncio
import logging
from typing import Callable

from dbus_fast import BusType
from dbus_fast.aio import MessageBus
from dbus_fast import Variant

from .jk_frame import FrameAssembler
from .jk02_32s import decode_jk02_32s, decode_device_name
from .jk_requests import build_read_request

BLUEZ = "org.bluez"
OM = "org.freedesktop.DBus.ObjectManager"
PROPERTIES = "org.freedesktop.DBus.Properties"
ADAPTER = "org.bluez.Adapter1"
DEVICE = "org.bluez.Device1"
SERVICE = "org.bluez.GattService1"
CHAR = "org.bluez.GattCharacteristic1"
JK_SERVICE = "0000ffe0-0000-1000-8000-00805f9b34fb"
JK_CHAR = "0000ffe1-0000-1000-8000-00805f9b34fb"
log = logging.getLogger(__name__)

# The two device workers share one asyncio event loop. BlueZ operations that
# establish a connection are serialized per physical adapter. The lock is
# held through failed-session cleanup, but not during healthy notifications.
_ADAPTER_CONNECTION_LOCKS = {}


def _adapter_connection_lock(adapter):
    lock = _ADAPTER_CONNECTION_LOCKS.get(adapter)
    if lock is None:
        lock = asyncio.Lock()
        _ADAPTER_CONNECTION_LOCKS[adapter] = lock
    return lock


class BluezJKTransport:
    def __init__(self, address: str, on_measurements: Callable, adapter: str = "hci0", on_disconnect: Callable | None = None, on_device_name: Callable | None = None):
        self.address = address.upper()
        self.adapter = adapter
        self.on_measurements = on_measurements
        self.on_disconnect = on_disconnect
        self.on_device_name = on_device_name
        self.bus = None
        self.device_path = None
        self.characteristic = None
        self.assembler = FrameAssembler()
        self._closed = False
        self._notify_handler = None
        self._properties_proxy = None
        self.last_valid_frame = None
        self.write_options = {}
        self._session_connected = False
        self._connect_attempted = False
        self._device_properties_proxy = None
        self._device_connected = False
        self._device_connected_seen = False
        self._device_connected_event = asyncio.Event()
        self._device_disconnected_event = asyncio.Event()

    async def _proxy(self, path, interface):
        introspection = await self.bus.introspect(BLUEZ, path)
        obj = self.bus.get_proxy_object(BLUEZ, path, introspection)
        return obj.get_interface(interface)

    async def _managed_objects(self):
        root = await self._proxy("/", OM)
        return await root.call_get_managed_objects()

    async def _find_device(self, objects):
        for path, interfaces in objects.items():
            props = interfaces.get(DEVICE)
            if props:
                address = props.get("Address")
                address = address.value if isinstance(address, Variant) else address
                expected_adapter_path = f"/org/bluez/{self.adapter}/"
                if str(address or "").upper() == self.address and path.startswith(expected_adapter_path):
                    return path
        return None

    @staticmethod
    def _unwrap(value):
        return value.value if isinstance(value, Variant) else value

    async def _property(self, path, interface, name):
        props = await self._proxy(path, PROPERTIES)
        return await props.call_get(interface, name)

    async def connect(self):
        # Serialize the complete setup/cleanup transaction per adapter. The
        # lock wait itself is intentionally not covered by the connection
        # timeout: a second BMS must wait its turn, not fail while queued.
        async with _adapter_connection_lock(self.adapter):
            try:
                await asyncio.wait_for(self._connect_locked(), timeout=60)
            except asyncio.CancelledError:
                await self._disconnect_session_locked()
                raise
            except Exception:
                await self._disconnect_session_locked()
                raise

    async def _connect_locked(self):
        self.bus = await MessageBus(bus_type=BusType.SYSTEM).connect()
        objects = await self._managed_objects()
        adapter_path = f"/org/bluez/{self.adapter}"
        adapter = await self._proxy(adapter_path, ADAPTER)
        powered = await adapter.get_powered()
        if not powered:
            raise RuntimeError(f"Bluetooth adapter {self.adapter} is not powered")
        # Prefer an existing BlueZ Device1 object. Starting discovery for a
        # device already present in ObjectManager is unnecessary and can
        # interfere with other BLE users of the shared adapter.
        self.device_path = await self._find_device(objects)
        if self.device_path:
            log.info(
                "JK peripheral %s already known to BlueZ as %s; skipping discovery",
                self.address,
                self.device_path,
            )
        else:
            log.info(
                "JK peripheral %s is not in the BlueZ cache; starting bounded discovery",
                self.address,
            )
            await adapter.call_start_discovery()
            try:
                # Discovery is bounded; polling only ObjectManager state.
                for _ in range(30):
                    objects = await self._managed_objects()
                    self.device_path = await self._find_device(objects)
                    if self.device_path:
                        break
                    await asyncio.sleep(1)
            finally:
                try:
                    await adapter.call_stop_discovery()
                except Exception:
                    pass

        if not self.device_path:
            raise TimeoutError("JK peripheral not found during discovery")

        device = await self._proxy(self.device_path, DEVICE)
        await self._connect_device(device)
        for _ in range(30):
            objects = await self._managed_objects()
            service_paths = [p for p, i in objects.items() if SERVICE in i and
                             p.startswith(self.device_path + "/") and
                             str(self._unwrap(i[SERVICE].get("UUID", ""))).lower() == JK_SERVICE]
            char_paths = [p for p, i in objects.items() if CHAR in i and
                          any(p.startswith(service_path + "/") for service_path in service_paths) and
                          str(self._unwrap(i[CHAR].get("UUID", ""))).lower() == JK_CHAR]
            if service_paths and char_paths:
                self.characteristic_path = char_paths[0]
                self.characteristic = await self._proxy(char_paths[0], CHAR)
                flags = await self.characteristic.get_flags()
                if "notify" not in flags or not any(f in flags for f in ("write", "write-without-response")):
                    raise RuntimeError("JK characteristic lacks expected notify/write capabilities")
                # BlueZ WriteValue requires command mode when only no-response writes are supported.
                self.write_options = {"type": "command"} if "write" not in flags else {}
                break
            await asyncio.sleep(1)
        else:
            raise TimeoutError("JK GATT service/characteristic discovery timed out")

        char_obj = self.bus.get_proxy_object(BLUEZ, self.characteristic_path, await self.bus.introspect(BLUEZ, self.characteristic_path))
        properties = char_obj.get_interface(PROPERTIES)
        self._properties_proxy = properties
        properties.on_properties_changed(self._properties_changed)
        await self.characteristic.call_start_notify()
        self.last_valid_frame = asyncio.get_running_loop().time()
        # Requests are restricted by the builder; avoid overlapping writes.
        await self.characteristic.call_write_value(build_read_request(0x96), self.write_options)
        await asyncio.sleep(0.25)
        await self.characteristic.call_write_value(build_read_request(0x97), self.write_options)

    def _device_properties_changed(self, interface_name, changed, invalidated):
        if interface_name != DEVICE or "Connected" not in changed:
            return
        connected = bool(self._unwrap(changed["Connected"]))
        self._device_connected = connected
        if connected:
            self._device_connected_seen = True
            self._session_connected = True
            self._device_connected_event.set()
            log.info("JK peripheral %s reported Connected=True by BlueZ", self.address)
        elif self._device_connected_seen:
            self._session_connected = False
            self._device_disconnected_event.set()
            log.info("JK peripheral %s reported Connected=False by BlueZ", self.address)

    async def _wait_for_connect_abort_resolution(self):
        # BlueZ may report le-connection-abort-by-local even though it briefly
        # established the link. Match Bleak's lifecycle handling: wait for the
        # Connected transition and, if observed, its subsequent disconnect.
        if self._device_disconnected_event.is_set():
            return

        if not self._device_connected:
            try:
                await asyncio.wait_for(self._device_connected_event.wait(), timeout=5)
            except asyncio.TimeoutError:
                connected = await self._device_properties_proxy.call_get(DEVICE, "Connected")
                self._device_connected = bool(self._unwrap(connected))
                self._device_connected_seen = self._device_connected
                if not self._device_connected:
                    raise TimeoutError(
                        f"BlueZ did not confirm a connection for {self.address} after "
                        "le-connection-abort-by-local; abandoning this session before retry"
                    )

        if self._device_connected:
            self._session_connected = True
            log.info(
                "JK peripheral %s reached Connected=True after local abort; waiting for BlueZ disconnect",
                self.address,
            )
            await asyncio.wait_for(self._device_disconnected_event.wait(), timeout=25)

    async def _connect_device(self, device):
        self._device_properties_proxy = await self._proxy(self.device_path, PROPERTIES)
        self._device_properties_proxy.on_properties_changed(self._device_properties_changed)
        connected = await self._device_properties_proxy.call_get(DEVICE, "Connected")
        self._device_connected = bool(self._unwrap(connected))
        self._device_connected_seen = self._device_connected

        if self._device_connected:
            log.info("JK peripheral %s is already connected in BlueZ; reusing the connection", self.address)
            self._session_connected = True
            return

        for attempt in range(1, 4):
            self._device_connected_event.clear()
            self._device_disconnected_event.clear()
            self._device_connected_seen = False
            self._connect_attempted = True
            try:
                await device.call_connect()
            except Exception as exc:
                error_type = getattr(exc, "type", None)
                error_text = getattr(exc, "text", str(exc))
                if error_type != "org.bluez.Error.Failed" or error_text != "le-connection-abort-by-local":
                    raise

                # Do not let generic cleanup immediately Disconnect here:
                # BlueZ may have connected and be about to emit Connected=true.
                self._connect_attempted = False
                log.warning(
                    "BlueZ reported le-connection-abort-by-local for JK peripheral %s; "
                    "checking Connected lifecycle before retry %d/3",
                    self.address,
                    attempt,
                )
                await self._wait_for_connect_abort_resolution()
                self._device_connected = False
                if attempt < 3:
                    log.info(
                        "JK peripheral %s completed the Connected/disconnected lifecycle; "
                        "retrying Connect (%d/3)",
                        self.address,
                        attempt + 1,
                    )
                    continue
                raise TimeoutError(
                    f"BlueZ repeatedly aborted the local LE connection for {self.address}"
                ) from exc
            else:
                self._connect_attempted = False
                self._session_connected = True
                self._device_connected = True
                self._device_connected_seen = True
                return

    def _properties_changed(self, interface_name, changed, invalidated):
        # PropertiesChanged signal includes the target interface name.
        if interface_name != CHAR or "Value" not in changed:
            return
        raw_value = changed["Value"]
        value = bytes(raw_value.value if isinstance(raw_value, Variant) else raw_value)
        for frame in self.assembler.feed(value):
            frame_type = frame[4]
            if frame_type == 0x03:
                try:
                    device_name = decode_device_name(frame)
                except ValueError:
                    continue
                if device_name and self.on_device_name:
                    self.on_device_name(device_name)
                continue
            if frame_type != 0x02:
                continue
            try:
                measurement = decode_jk02_32s(frame)
            except ValueError:
                continue
            self.last_valid_frame = asyncio.get_running_loop().time()
            self.on_measurements(measurement)

    async def _disconnect_session(self):
        # Cleanup uses the same adapter lock as connection setup. This prevents
        # StopNotify/Disconnect from overlapping another worker's Connect.
        async with _adapter_connection_lock(self.adapter):
            await self._disconnect_session_locked()

    async def _disconnect_session_locked(self):
        # Unsubscribe from Device1 lifecycle signals before disconnecting.
        if self._device_properties_proxy is not None:
            try:
                self._device_properties_proxy.off_properties_changed(self._device_properties_changed)
            except Exception:
                pass
            self._device_properties_proxy = None
        # Unsubscribe before disconnecting so session cleanup is explicit and repeatable.
        if self._properties_proxy is not None:
            try:
                self._properties_proxy.off_properties_changed(self._properties_changed)
            except Exception:
                pass
            self._properties_proxy = None
        if self.characteristic is not None:
            try:
                await self.characteristic.call_stop_notify()
            except Exception:
                pass
        if self.device_path and self.bus and (self._session_connected or self._connect_attempted):
            try:
                device = await self._proxy(self.device_path, DEVICE)
                await device.call_disconnect()
            except Exception:
                pass
        if self.bus:
            self.bus.disconnect()
            self.bus = None
        self.characteristic = None
        self.device_path = None
        self._session_connected = False
        self._connect_attempted = False
        self._device_connected = False
        self._device_connected_seen = False
        self._device_connected_event.clear()
        self._device_disconnected_event.clear()
        self.assembler.reset()
        if self.on_disconnect:
            self.on_disconnect()

    async def close(self):
        self._closed = True
        await self._disconnect_session()

    async def run(self):
        while not self._closed:
            try:
                await self.connect()
                while not self._closed:
                    await asyncio.sleep(5)
                    if self.last_valid_frame is not None and asyncio.get_running_loop().time() - self.last_valid_frame > 20:
                        raise TimeoutError("No valid JK telemetry frame received for 20 seconds")
                    # JK-BMS streams status notifications after the initial read sequence.
                    # Do not keep polling while the notification stream is healthy.
            except asyncio.CancelledError:
                raise
            except Exception:
                log.exception("BLE transport attempt failed for JK-BMS %s on %s; cleaning up and retrying", self.address, self.adapter)
                await self._disconnect_session()
                if not self._closed:
                    await asyncio.sleep(5)
        await self._disconnect_session()
