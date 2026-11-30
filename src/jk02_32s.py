"""Read-only JK02_32S cell-info frame decoder.

Field mapping adapted from protocol observations and the upstream
syssi/esphome-jk-bms component (Apache-2.0); see LICENSES/NOTICE.
No register/configuration-write logic is included.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .jk_frame import validate_frame


@dataclass(frozen=True)
class JKMeasurements:
    voltage: float
    current: float
    power: float
    soc: int
    remaining_capacity_ah: float
    full_capacity_ah: float
    mos_temperature_c: Optional[float]
    temperature_1_c: Optional[float]
    temperature_2_c: Optional[float]
    cell_voltages: tuple[float, ...]
    min_cell_voltage: Optional[float]
    max_cell_voltage: Optional[float]
    delta_cell_voltage: Optional[float]
    min_cell_index: Optional[int]
    max_cell_index: Optional[int]
    balancing_current_a: float
    balancing_status: int
    cycle_count: int
    soh: int


def _u16(data: bytes, pos: int) -> int:
    return data[pos] | (data[pos + 1] << 8)


def _s16(data: bytes, pos: int) -> int:
    raw = _u16(data, pos)
    return raw - 65536 if raw >= 32768 else raw


def _u32(data: bytes, pos: int) -> int:
    return _u16(data, pos) | (_u16(data, pos + 2) << 16)


def _s32(data: bytes, pos: int) -> int:
    raw = _u32(data, pos)
    return raw - 4294967296 if raw >= 2147483648 else raw


def _temperature(raw: int) -> Optional[float]:
    # Upstream marks an absent temperature input with the sentinel -2000.
    if raw == -2000:
        return None
    return raw * 0.1


def decode_jk02_32s(frame: bytes) -> JKMeasurements:
    """Decode validated JK02_32S cell-info frame (type 0x02)."""
    validate_frame(frame)
    if frame[4] != 0x02:
        raise ValueError(f"unsupported frame type: 0x{frame[4]:02x}")

    offset = 16
    cells_region_offset = 6
    # JK02_32S adds 16 bytes to the first field region; later fields use 32.
    cell_count_limit = 32
    cell_voltages = []
    for i in range(cell_count_limit):
        raw = _u16(frame, cells_region_offset + i * 2)
        v = raw * 0.001
        if v > 0:
            cell_voltages.append(v)
        else:
            # A zero indicates an unused slot; JK cells are contiguous.
            break

    # Later fields in JK02_32S are offset by 32 bytes.
    later = offset * 2
    voltage = _u32(frame, 118 + later) * 0.001
    current = _s32(frame, 126 + later) * 0.001
    power = voltage * current

    # Enabled cell bitmask determines count (4-byte, little-endian bit mask).
    mask = int.from_bytes(frame[54 + offset:58 + offset], "little")
    enabled_count = mask.bit_count()
    if enabled_count and len(cell_voltages) > enabled_count:
        cell_voltages = cell_voltages[:enabled_count]

    min_cell = min(cell_voltages) if cell_voltages else None
    max_cell = max(cell_voltages) if cell_voltages else None
    min_index = cell_voltages.index(min_cell) + 1 if min_cell is not None else None
    max_index = cell_voltages.index(max_cell) + 1 if max_cell is not None else None

    return JKMeasurements(
        voltage=voltage,
        current=current,
        power=power,
        soc=frame[141 + later],
        remaining_capacity_ah=_u32(frame, 142 + later) * 0.001,
        full_capacity_ah=_u32(frame, 146 + later) * 0.001,
        mos_temperature_c=_temperature(_s16(frame, 112 + later)),
        temperature_1_c=_temperature(_s16(frame, 130 + later)),
        temperature_2_c=_temperature(_s16(frame, 132 + later)),
        cell_voltages=tuple(cell_voltages),
        min_cell_voltage=min_cell,
        max_cell_voltage=max_cell,
        delta_cell_voltage=(max_cell - min_cell) if min_cell is not None else None,
        min_cell_index=min_index,
        max_cell_index=max_index,
        balancing_current_a=_s16(frame, 138 + later) * 0.001,
        balancing_status=frame[140 + later],
        cycle_count=_u32(frame, 150 + later),
        soh=frame[158 + later],
    )
