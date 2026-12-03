# zha-quirks

Custom [ZHA](https://www.home-assistant.io/integrations/zha/) quirks for Zigbee devices that
Home Assistant doesn't (fully) support out of the box.

| File | Device | What it adds | Origin |
| :--- | :--- | :--- | :--- |
| [`ts0601_siren_zg229z.py`](custom_zha_quirks/ts0601_siren_zg229z.py) | HOBEIAN **ZG-229Z** smart light & sound siren / doorbell | Alarm volume, doorbell volume, alarm duration (0–1800 s), stop alarm, doorbell, alarm mode, battery | Based on the quirk by btmi in [zha-device-handlers#5008](https://github.com/zigpy/zha-device-handlers/issues/5008); datapoints checked against [zigbee-herdsman-converters](https://github.com/Koenkk/zigbee-herdsman-converters/blob/master/src/devices/hobeian.ts) |
| [`ts0601_trv_me167.py`](custom_zha_quirks/ts0601_trv_me167.py) | Tuya ME167 radiator thermostat (`_TZE200_bvu2wnxz` TS0601) | Thermostat, valve, child lock, window detection | Older zha-device-handlers ME167 quirk, kept because upstream's current one behaves differently on this device |
| [`awox_remote2.py`](custom_zha_quirks/awox_remote2.py) | AwoX 99099 / Eglo Remote 2.0 | Button events | Own quirk (see the `patch-1` branch of [Bluscream/zha-device-handlers](https://github.com/Bluscream/zha-device-handlers/tree/patch-1)) |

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

Apache-2.0, like [zha-device-handlers](https://github.com/zigpy/zha-device-handlers), which these
quirks build on.
