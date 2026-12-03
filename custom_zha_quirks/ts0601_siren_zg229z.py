"""HOBEIAN ZG-229Z smart light & sound siren / doorbell (Tuya, cluster 0xEF00).

Based on the quirk posted by btmi in zigpy/zha-device-handlers#5008 (2026-10-19).
DP map checked against zigbee-herdsman-converters src/devices/hobeian.ts:
  1   alarm            enum  0=sound 1=light 2=sound+light 3=normal (off)
                             WARNING: any value except "normal" starts the alarm.
  5   alarm_volume     enum  0=low 1=middle 2=high 3=mute
  7   alarm_time       value 0..1800 s
  15  battery          value %
  16  muffling         bool  (stop alarm)
  101 doorbell_volume  enum  0=low 1=middle 2=high 3=mute
  102 doorbell         bool  (rings the doorbell)
"""

import zigpy.types as t

from zhaquirks.builder import UnitOfTime
from zhaquirks.tuya.builder import TuyaQuirkBuilder


class AlarmMode(t.enum8):
    """Alarm trigger mode (DP 1)."""

    Sound = 0x00
    Light = 0x01
    Sound_and_light = 0x02
    Normal = 0x03


class SirenVolume(t.enum8):
    """Volume levels (DP 5 and DP 101)."""

    Low = 0x00
    Middle = 0x01
    High = 0x02
    Mute = 0x03


(
    TuyaQuirkBuilder("HOBEIAN", "ZG-229Z")
    .tuya_enum(
        dp_id=1,
        attribute_name="alarm_mode",
        enum_class=AlarmMode,
        translation_key="alarm_mode",
        fallback_name="Alarm",
    )
    .tuya_switch(
        dp_id=102,
        attribute_name="doorbell",
        translation_key="doorbell",
        fallback_name="Doorbell",
    )
    .tuya_switch(
        dp_id=16,
        attribute_name="muffling",
        translation_key="muffling",
        fallback_name="Stop alarm",
    )
    .tuya_number(
        dp_id=7,
        type=t.uint16_t,
        attribute_name="alarm_time",
        min_value=0,
        max_value=1800,
        step=1,
        unit=UnitOfTime.SECONDS,
        translation_key="alarm_time",
        fallback_name="Alarm duration",
    )
    .tuya_enum(
        dp_id=5,
        attribute_name="alarm_volume",
        enum_class=SirenVolume,
        translation_key="alarm_volume",
        fallback_name="Alarm volume",
    )
    .tuya_enum(
        dp_id=101,
        attribute_name="doorbell_volume",
        enum_class=SirenVolume,
        translation_key="doorbell_volume",
        fallback_name="Doorbell volume",
    )
    .tuya_battery(dp_id=15)
    .add_to_registry()
)
