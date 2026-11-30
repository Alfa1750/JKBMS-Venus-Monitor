# Changelog

## 2026-11-30 — BT Info Screen source examination
- Inspected saved BT Info Screen configuration.yaml and migration-plan document from the user's Library.
- Verified configuration uses syssi/esphome-jk-bms external component jk_bms_ble with protocol JK02_32S and throttle 5s.
- Verified configured monitoring fields include voltage, current, power, SOC, cell-voltage statistics, four cell voltage fields, MOSFET temperature and temperature sensor 1.
- Migration-plan confirms the decoder is external to BT Info Screen's own component ZIP and must be inspected/ported separately; do not assume a native decoder has already been migrated.
- Next: inspect upstream decoder, protocol/frame code, tests and license before choosing a port strategy.
- No code port, install, or hardware test performed.
