"""HOBEIAN ZG-101ZL smart button (a white-label Moes ERS-10TZBVB-AA / Tuya TS004F).

The button reports manufacturer "HOBEIAN" and model "ZG-101ZL" instead of the
"_TZ3000_…"/"TS004F" pair, so ZHA's upstream quirk for the identical Moes button
(TuyaSmartRemote004FSK_v2: same endpoint, device type and clusters) never applies and
the button shows up as a switch. This quirk reuses that upstream quirk unchanged and
only adds this identity, which gives single/double/hold device triggers and the
command/event operation mode, like Zigbee2MQTT's ERS-10TZBVB-AA definition.
"""

from zhaquirks.const import MODELS_INFO
from zhaquirks.tuya.ts004f import TuyaSmartRemote004FSK_v2


class HobeianZG101ZL(TuyaSmartRemote004FSK_v2):
    """HOBEIAN ZG-101ZL smart button."""

    signature = {
        **TuyaSmartRemote004FSK_v2.signature,
        MODELS_INFO: [("HOBEIAN", "ZG-101ZL")],
    }
