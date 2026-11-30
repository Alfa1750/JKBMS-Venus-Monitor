"""Read-only JK BLE request-frame builder.

The 20-byte structure follows the upstream JK command-frame format:
register byte, length byte, 13-byte payload, checksum. Only 0x96 and 0x97
requests with zero length/payload are exposed.
"""
COMMAND_PREAMBLE = bytes((0xAA, 0x55, 0x90, 0xEB))
REQUESTS = frozenset((0x96, 0x97))


def build_read_request(command: int) -> bytes:
    if command not in REQUESTS:
        raise ValueError("only read requests 0x96 and 0x97 are permitted")
    frame = bytearray(20)
    frame[:4] = COMMAND_PREAMBLE
    frame[4] = command
    frame[5] = 0  # request carries no value
    # bytes 6..18 remain zero; no write payload.
    frame[19] = sum(frame[:19]) & 0xFF
    return bytes(frame)
