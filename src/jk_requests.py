"""Read-only JK BLE request-frame builder.

Only requests 0x96 (cell data/settings stream initiation) and 0x97 (device info)
are supported. No write/configuration command builder is exposed.
"""
COMMAND_PREAMBLE = bytes((0xAA, 0x55, 0x90, 0xEB))
REQUESTS = frozenset((0x96, 0x97))


def build_read_request(command: int, counter: int = 0) -> bytes:
    if command not in REQUESTS:
        raise ValueError("only read requests 0x96 and 0x97 are permitted")
    if not 0 <= counter <= 255:
        raise ValueError("counter must be 0..255")
    frame = bytearray(20)
    frame[:4] = COMMAND_PREAMBLE
    frame[4] = command
    frame[5] = 0
    frame[16] = counter
    frame[17:19] = b"\\x00\\x00"
    frame[19] = sum(frame[:19]) & 0xFF
    return bytes(frame)
