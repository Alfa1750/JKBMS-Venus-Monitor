# Decoder scaffold

This module and its tests are a first transport-independent protocol utility. They only assemble and validate complete JK frames; field decoding and live BLE remain separate work.

- Frame length: 300 bytes.
- Preamble: 55 AA EB 90.
- Checksum: additive sum of the first 299 bytes, modulo 256.
- Resynchronization: tolerate noise and split notification delivery.

The synthetic test frames verify framing behavior only; they are not captured JK-BMS packets and do not validate field offsets or BLE operation.
