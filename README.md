# zha-quirks

Custom [ZHA](https://www.home-assistant.io/integrations/zha/) quirks for Zigbee devices that
Home Assistant doesn't (fully) support out of the box.

| File | Device | What it adds | Origin |
| :--- | :--- | :--- | :--- |
| [`ts0601_siren_zg229z.py`](custom_zha_quirks/ts0601_siren_zg229z.py) | HOBEIAN **ZG-229Z** smart light & sound siren / doorbell | Alarm volume, doorbell volume, alarm duration (0–1800 s), stop alarm, doorbell, alarm mode, battery | Based on the quirk by btmi in [zha-device-handlers#5008](https://github.com/zigpy/zha-device-handlers/issues/5008); datapoints checked against [zigbee-herdsman-converters](https://github.com/Koenkk/zigbee-herdsman-converters/blob/master/src/devices/hobeian.ts) |
| [`tuya_ts004f_zg101zl.py`](custom_zha_quirks/tuya_ts004f_zg101zl.py) | HOBEIAN **ZG-101ZL** smart button (white-label Moes ERS-10TZBVB-AA) | Single / double / hold device triggers instead of a plain switch | Reuses upstream `TuyaSmartRemote004FSK_v2` (identical clusters) with the HOBEIAN identity added |
| [`tuya_ts004f_knob_402vrq2i.py`](custom_zha_quirks/tuya_ts004f_knob_402vrq2i.py) | HOBEIAN **ZG-101Z/D** smart knob (`_TZ3000_402vrq2i` / TS004F) | Rotate left/right (slow/fast), press, double press, hold triggers and battery, instead of the generic 4-button quirk | Reuses upstream `TuyaSmartRemote004FROK` (identical signature) with this manufacturer ID added |
| [`sonoff_s60zbtpf.py`](custom_zha_quirks/sonoff_s60zbtpf.py) | SONOFF **S60ZBTPF** / S60ZBTPG smart plug | Energy today, yesterday and this month (kWh); "Outlet overload protection" switch (disabled by default) | Built-in zha-quirks 2.4.1 quirk plus the eWeLink counters Zigbee2MQTT reads (0x7009/0x700B/0x700A); replaces the built-in quirk |
| [`tuya_zg305z.py`](custom_zha_quirks/tuya_zg305z.py) | HOBEIAN **ZG-305Z** 2 gang switch with USB | Child lock | Tuya On/Off attribute 0x8000, as in Zigbee2MQTT's `tuyaOnOff({childLock: true})` |
| [`awox_remote2.py`](custom_zha_quirks/awox_remote2.py) | AwoX 99099 / Eglo Remote 2.0 | Button events, incl. the heart buttons' long press; "Active group" sensor (1–3, like Zigbee2MQTT's action_group); the remote's automatic "on" after colour/refresh presses is dropped (as Zigbee2MQTT does) | Own quirk; newer than the version on the `patch-1` branch of [Bluscream/zha-device-handlers](https://github.com/Bluscream/zha-device-handlers/tree/patch-1) |

### Tuya TRVs and thermostats (from jacekk015/zha_quirks)

`trv_saswell.py`, `ts0601_thermostat_avatto.py`, `ts0601_thermostat_avatto2.py`,
`ts0601_thermostat_zwt198.py`, `ts0601_trv_beca.py`, `ts0601_trv_etop.py`,
`ts0601_trv_maxsmart.py`, `ts0601_trv_moes.py`, `ts0601_trv_rtitek.py`,
`ts0601_trv_siterwell.py` and `ts0601_trv_zonnsmart.py` are the latest versions from [jacekk015/zha_quirks](https://github.com/jacekk015/zha_quirks)
(MIT, see [`LICENSES/jacekk015-zha_quirks-MIT.txt`](LICENSES/jacekk015-zha_quirks-MIT.txt)),
with zigpy deprecations removed (`ZCLCommandDef` direction flag, `CustomCluster`/`CustomDevice`
imports) so they load warning-free on zha-quirks 2.4.1.

> [!NOTE]
> Custom quirks override ZHA's built-in ones. Built-in zha-quirks 2.4.1 covers most devices in
> `trv_saswell`, `ts0601_thermostat_avatto2`, `ts0601_thermostat_zwt198`, `ts0601_trv_beca`,
> `ts0601_trv_moes`, `ts0601_trv_siterwell` and `ts0601_trv_zonnsmart` too; for those, these
> files win while installed.

### Retired in favour of ZHA's built-in quirks

Removed because zha-quirks 2.4.1 covers the same devices at least as well:

- `ts0601_trv_me167.py` (Avatto ME167/ME168 and others): built-in `tuya/tuya_trv.py` adds frost
  protection, scale protection and an error/battery-low sensor.
- From `trv_saswell.py`, the `Saswell_Thermostat_TYST11` class and 11 `_TZE200_…` IDs of the
  other class: built-in `tuya/tuya_trv.py` adds valve position, window detection, frost/scale
  protection and calibration. The file now only covers what the built-in quirks don't.

Also retired (never part of this repo, it's unlicensed): `ts0601_temperature.py` from
[Marck/hass-zha-quirks](https://github.com/Marck/hass-zha-quirks). Built-in `tuya/tuya_sensor.py`
covers both of its IDs and decodes negative temperatures correctly, which that file does not.

> [!WARNING]
> **ZG-229Z:** the "Alarm" select sounds the siren for any value except `normal`, and the
> "Doorbell" switch rings it. Changing the volumes or the duration is silent. Keep those two
> entities out of automations you don't mean to trigger the siren.

## Install

1. In `configuration.yaml`:
   ```yaml
   zha:
     custom_quirks_path: /config/custom_zha_quirks/
   ```
2. Copy the `.py` files you need into `/config/custom_zha_quirks/`.
3. Restart Home Assistant. If a device was already paired, reload it (Device → ⋮ → Reconfigure,
   or remove and re-pair) so ZHA applies the quirk.

Tested with Home Assistant 2026.12 (zha-quirks 2.5.1, zigpy 2.5.2).

## License

Apache-2.0 for this repository's own quirks, like [zha-device-handlers](https://github.com/zigpy/zha-device-handlers), which these
quirks build on. The jacekk015 quirks stay under their MIT license.
