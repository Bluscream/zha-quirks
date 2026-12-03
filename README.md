# zha-quirks

Custom [ZHA](https://www.home-assistant.io/integrations/zha/) quirks for Zigbee devices that
Home Assistant doesn't (fully) support out of the box.

| File | Device | What it adds | Origin |
| :--- | :--- | :--- | :--- |
| [`ts0601_siren_zg229z.py`](custom_zha_quirks/ts0601_siren_zg229z.py) | HOBEIAN **ZG-229Z** smart light & sound siren / doorbell | Alarm volume, doorbell volume, alarm duration (0–1800 s), stop alarm, doorbell, alarm mode, battery | Based on the quirk by btmi in [zha-device-handlers#5008](https://github.com/zigpy/zha-device-handlers/issues/5008); datapoints checked against [zigbee-herdsman-converters](https://github.com/Koenkk/zigbee-herdsman-converters/blob/master/src/devices/hobeian.ts) |
| [`ts0601_trv_me167.py`](custom_zha_quirks/ts0601_trv_me167.py) | Tuya ME167 radiator thermostat (`_TZE200_bvu2wnxz` TS0601) | Thermostat support | Latest [jacekk015/zha_quirks](https://github.com/jacekk015/zha_quirks) version (MIT), deprecations removed; in use on my setup |
| [`tuya_ts004f_zg101zl.py`](custom_zha_quirks/tuya_ts004f_zg101zl.py) | HOBEIAN **ZG-101ZL** smart button (white-label Moes ERS-10TZBVB-AA) | Single / double / hold device triggers instead of a plain switch | Reuses upstream `TuyaSmartRemote004FSK_v2` (identical clusters) with the HOBEIAN identity added |
| [`sonoff_s60zbtpf.py`](custom_zha_quirks/sonoff_s60zbtpf.py) | SONOFF **S60ZBTPF** / S60ZBTPG smart plug | Energy today, yesterday and this month (kWh) | Built-in zha-quirks 2.4.1 quirk plus the eWeLink counters Zigbee2MQTT reads (0x7009/0x700B/0x700A); replaces the built-in quirk |
| [`tuya_zg305z.py`](custom_zha_quirks/tuya_zg305z.py) | HOBEIAN **ZG-305Z** 2 gang switch with USB | Child lock | Tuya On/Off attribute 0x8000, as in Zigbee2MQTT's `tuyaOnOff({childLock: true})` |
| [`awox_remote2.py`](custom_zha_quirks/awox_remote2.py) | AwoX 99099 / Eglo Remote 2.0 | Button events, incl. the heart buttons' long press | Own quirk; newer than the version on the `patch-1` branch of [Bluscream/zha-device-handlers](https://github.com/Bluscream/zha-device-handlers/tree/patch-1) |

### Tuya TRVs and thermostats (from jacekk015/zha_quirks)

`trv_saswell.py`, `ts0601_thermostat_avatto.py`, `ts0601_thermostat_avatto2.py`,
`ts0601_thermostat_zwt198.py`, `ts0601_trv_beca.py`, `ts0601_trv_etop.py`,
`ts0601_trv_maxsmart.py`, `ts0601_trv_moes.py`, `ts0601_trv_rtitek.py`,
`ts0601_trv_siterwell.py`, `ts0601_trv_zonnsmart.py` and the base of `ts0601_trv_me167.py`
are the latest versions from [jacekk015/zha_quirks](https://github.com/jacekk015/zha_quirks)
(MIT, see [`LICENSES/jacekk015-zha_quirks-MIT.txt`](LICENSES/jacekk015-zha_quirks-MIT.txt)),
with zigpy deprecations removed (`ZCLCommandDef` direction flag, `CustomCluster`/`CustomDevice`
imports) so they load warning-free on zha-quirks 2.4.1.

> [!NOTE]
> Custom quirks override ZHA's built-in ones. Built-in zha-quirks 2.4.1 covers most devices in
> `trv_saswell`, `ts0601_thermostat_avatto2`, `ts0601_thermostat_zwt198`, `ts0601_trv_beca`,
> `ts0601_trv_moes`, `ts0601_trv_siterwell` and `ts0601_trv_zonnsmart` too; for those, these
> files win while installed.

Not included: `ts0601_temperature.py` (Tuya temperature/humidity sensor) comes from
[Marck/hass-zha-quirks](https://github.com/Marck/hass-zha-quirks), which has no license; get it there.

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

Tested with Home Assistant 2026.11 (zha-quirks 2.4.1).

## License

Apache-2.0 for this repository's own quirks, like [zha-device-handlers](https://github.com/zigpy/zha-device-handlers), which these
quirks build on. The jacekk015 quirks stay under their MIT license.
