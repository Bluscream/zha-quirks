"""HOBEIAN ZG-101Z/D smart knob, Tuya `_TZ3000_402vrq2i` / `TS004F`.

The knob's interviewed signature (endpoint 1, dimmer switch, in: Basic, PowerConfiguration,
Identify, Groups, OnOff, LightLink; out: OTA, Time, Identify, Groups, Scenes, OnOff,
LevelControl, LightLink) is exactly the one of upstream's rotary knob quirk
TuyaSmartRemote004FROK. That quirk doesn't list this manufacturer ID, so ZHA picked the
generic 4-button TuyaSmartRemote004F instead (no rotation, no battery entity). This reuses
the knob quirk unchanged and adds the ID, which gives rotate left/right (slow/fast),
press, double press and hold triggers, like Zigbee2MQTT's ZG-101Z/D definition.
"""

from zhaquirks.const import MODELS_INFO
from zhaquirks.tuya.ts004f import TuyaSmartRemote004FROK


class HobeianKnob402vrq2i(TuyaSmartRemote004FROK):
    """HOBEIAN ZG-101Z/D smart knob (_TZ3000_402vrq2i)."""

    signature = {
        **TuyaSmartRemote004FROK.signature,
        MODELS_INFO: [("_TZ3000_402vrq2i", "TS004F")],
    }
