# Changelog

## 2026-11-30 — BT Info Screen and upstream JK decoder inspection
- Inspected saved BT Info Screen configuration and migration-plan files.
- Confirmed BT Info Screen uses syssi/esphome-jk-bms, component jk_bms_ble, protocol JK02_32S, throttle 5s; its decoder is external rather than already migrated into the project's own component ZIP.
- Inspected upstream jk_bms_ble C++ source/header, protocol constants, JK02_32S captured frame/test and LICENSE.
- Upstream license identified as Apache-2.0. A derivative port must retain required license/notice and modification markings.
- Decoder implementation is C++ and ESPHome-specific; port/adaptation and BLE transport remain separate technical tasks.
- Scope remains read-only monitoring; exclude protocol write/command functionality.
- No implementation, installation or hardware test performed.
