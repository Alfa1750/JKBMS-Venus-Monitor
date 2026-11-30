# Changelog

## 2026-11-30 — Project foundation and technical research
- Established scope: standalone JK-BMS BLE battery monitor for Venus OS.
- Agreed to begin testing only on the designated test Raspberry Pi.
- Selected Victron velib_python / VeDbusService and the Victron dummybattery example as D-Bus references.
- dbus-serialbattery is reference-only, not a dependency or project base.
- Explicitly excluded charger-control signals and DVCC-related control functionality from the initial scope.
- Reviewed SetupHelper package conventions and the project's prior v9.7 installer reference.
- Reviewed schweizp/jkbms_ble as a candidate source: GPL-3.0 and tightly coupled to bluepy/MQTT in its current implementation; not adopted.
- Unresolved: BTInfoScreen source is not in the currently accessible GitHub repositories; BLE library/dependency compatibility with Venus OS remains unverified.
- No application implementation or device installation performed.
