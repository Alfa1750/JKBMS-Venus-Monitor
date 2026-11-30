"""Read-only JK BLE frame validation and notification assembly.

Protocol decoder work is kept independent from BLE transport and Venus D-Bus.
"""
from __future__ import annotations

PREAMBLE = bytes((0x55, 0xAA, 0xEB, 0x90))
FRAME_LENGTH = 300


class FrameError(ValueError):
    """Raised when a candidate JK response fails validation."""


def validate_frame(frame: bytes) -> bytes:
    """Validate one assembled 300-byte JK frame and return it unchanged."""
    if len(frame) != FRAME_LENGTH:
        raise FrameError(f"wrong frame length: {len(frame)}")
    if frame[:4] != PREAMBLE:
        raise FrameError("invalid preamble")
    if sum(frame[: FRAME_LENGTH - 1]) & 0xFF != frame[-1]:
        raise FrameError("checksum mismatch")
    return frame


class FrameAssembler:
    """Assemble complete frames from arbitrary BLE notification chunks."""

    def __init__(self, frame_length: int = FRAME_LENGTH):
        self.frame_length = frame_length
        self._buffer = bytearray()

    def reset(self) -> None:
        self._buffer.clear()

    def feed(self, chunk: bytes) -> list[bytes]:
        if not chunk:
            return []
        self._buffer.extend(chunk)
        frames: list[bytes] = []
        while True:
            start = self._buffer.find(PREAMBLE)
            if start < 0:
                # Preserve a possible partial preamble at the buffer tail.
                keep = 0
                for n in range(1, min(len(PREAMBLE), len(self._buffer)) + 1):
                    if self._buffer[-n:] == PREAMBLE[:n]:
                        keep = n
                if keep:
                    del self._buffer[:-keep]
                else:
                    self._buffer.clear()
                break
            if start:
                del self._buffer[:start]
            if len(self._buffer) < self.frame_length:
                break
            candidate = bytes(self._buffer[:self.frame_length])
            del self._buffer[:self.frame_length]
            try:
                validate_frame(candidate)
            except FrameError:
                # Drop one byte and resynchronize rather than losing subsequent data.
                del self._buffer[:1]
                continue
            frames.append(candidate)
        return frames
