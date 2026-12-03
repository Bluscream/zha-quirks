"""Device handler for the AwoX 99099 remote (EGLO Remote 2.0, "3 groups remote controller").

Buttons become device triggers. Checked against Zigbee2MQTT's `eglo.js` definition of the
99099 (zigbee-herdsman-converters 26.139.0):

- The remote follows most colour, colour temperature and refresh presses with a plain
  "on" command. Like Zigbee2MQTT, that "on" is dropped when it arrives within 500 ms,
  so the "turn on" trigger only fires for the on button itself.
- Zigbee2MQTT also reports which of the three groups the remote is switched to
  (`action_group`). ZHA events do not carry the destination group, so the quirk reads
  the group address of every press (0x800A/B/C = groups 1/2/3) and keeps it in a local
  "Active group" analog input, which ZHA shows as a sensor. It's updated before the
  press is processed, so an automation's condition on it sees the group of that press.

Kept as a v1 quirk on purpose: the model name "TLSR82xx" is shared by other AwoX/EGLO
devices (bulbs, the 99106 motion sensor), and only the v1 endpoint signature tells the
remote apart.
"""

import time

from zigpy.profiles import zha
import zigpy.types as t
from zigpy.zcl import foundation
from zigpy.zcl.clusters.general import (
    AnalogInput,
    Basic,
    Groups,
    Identify,
    LevelControl,
    OnOff,
    Scenes,
)
from zigpy.zcl.clusters.lighting import Color
from zigpy.zcl.clusters.lightlink import LightLink

from zhaquirks import LocalDataCluster
from zhaquirks.clusters import CustomCluster
from zhaquirks.const import (
    CLUSTER_ID,
    COMMAND,
    COMMAND_MOVE_TO_LEVEL_ON_OFF,
    COMMAND_OFF,
    COMMAND_ON,
    COMMAND_STEP_COLOR_TEMP,
    COMMAND_STEP_ON_OFF,
    DEVICE_TYPE,
    DIM_DOWN,
    DIM_UP,
    ENDPOINT_ID,
    ENDPOINTS,
    INPUT_CLUSTERS,
    LONG_PRESS,
    MODELS_INFO,
    OUTPUT_CLUSTERS,
    PARAMS,
    PROFILE_ID,
    SHORT_PRESS,
    TURN_OFF,
    TURN_ON,
)
from zhaquirks.legacy import CustomDevice

COMMAND_AWOX_COLOR = "awox_color"
COMMAND_AWOX_REFRESH = "awox_refresh"
COMMAND_ENHANCED_MOVE_HUE = "enhanced_move_hue"
COMMAND_MOVE_TO_COLOR_TEMP = "move_to_color_temp"
COMMAND_MOVE_TO_HUE_SATURATION = "move_to_hue_and_saturation"
COMMAND_RECALL = "recall"
COMMAND_STORE = "store"

# An "on" this soon (seconds) after a colour or refresh press is the remote's automatic
# follow-up, not the on button. Same window as Zigbee2MQTT's eglo99099_command_on.
FOLLOW_UP_ON_WINDOW = 0.5
AWOX_REFRESH_COMMAND_ID = 0x10
# the remote sends every press to one of these group addresses, one per group key
AWOX_GROUP_BASE = 0x8009  # group n is AWOX_GROUP_BASE + n


class AwoxActiveGroup(LocalDataCluster, AnalogInput):
    """Group (1-3) the last press was sent to, like Zigbee2MQTT's action_group."""

    _CONSTANT_ATTRIBUTES = {
        AnalogInput.AttributeDefs.description.id: "Active group",
        AnalogInput.AttributeDefs.min_present_value.id: 1,
        AnalogInput.AttributeDefs.max_present_value.id: 3,
        AnalogInput.AttributeDefs.resolution.id: 1,
        # ZHA only creates an analog input sensor that has a unit or an application type;
        # 95 is BACnet's "no units"
        AnalogInput.AttributeDefs.engineering_units.id: 95,
    }


class Awox99099Remote(CustomDevice):
    """Custom device representing AwoX 99099 remote (EGLO Remote 2.0)"""

    def __init__(self, *args, **kwargs):
        """Init device."""
        # time.monotonic() of the last press that the remote follows with an "on"
        self.follow_up_on_expected_since = float("-inf")
        super().__init__(*args, **kwargs)

    def packet_received(self, packet):
        """Record the group a press was sent to before the press is handled."""
        dst = packet.dst
        if (
            dst is not None
            and dst.addr_mode == t.AddrMode.Group
            and 1 <= dst.address - AWOX_GROUP_BASE <= 3
        ):
            self.endpoints[1].in_clusters[AnalogInput.cluster_id].update_attribute(
                AnalogInput.AttributeDefs.present_value.id,
                dst.address - AWOX_GROUP_BASE,
            )
        super().packet_received(packet)

    class AwoxOnOffCluster(CustomCluster, OnOff):
        """On/Off cluster that ignores the "on" the remote sends after other presses."""

        def handle_message(self, hdr, args, *extra, **kwargs):
            """Drop the automatic follow-up "on", pass everything else on."""
            since = self.endpoint.device.follow_up_on_expected_since
            if (
                hdr.frame_control.is_cluster
                and hdr.command_id == OnOff.ServerCommandDefs.on.id
                and time.monotonic() - since < FOLLOW_UP_ON_WINDOW
            ):
                # still answer the remote, but raise no event
                self.handle_cluster_request(hdr, args)
                return
            super().handle_message(hdr, args, *extra, **kwargs)

    class AwoxColorCluster(CustomCluster, Color):
        """Awox Remote Custom Color Cluster"""

        # the remote sends these without a manufacturer code (frame control 0x11)
        server_commands = Color.server_commands.copy()
        server_commands[0x30] = foundation.ZCLCommandDef(
            COMMAND_AWOX_COLOR,
            {"param1": t.uint8_t, "color": t.uint8_t},
            is_manufacturer_specific=False,
        )

        def handle_message(self, hdr, args, *extra, **kwargs):
            """Every colour and colour temperature press is followed by an "on"."""
            if hdr.frame_control.is_cluster:
                self.endpoint.device.follow_up_on_expected_since = time.monotonic()
            super().handle_message(hdr, args, *extra, **kwargs)

    class AwoxLevelControlCluster(CustomCluster, LevelControl):
        """Awox Remote Custom LevelControl Cluster"""

        server_commands = LevelControl.server_commands.copy()
        server_commands[AWOX_REFRESH_COMMAND_ID] = foundation.ZCLCommandDef(
            COMMAND_AWOX_REFRESH,
            {"param1": t.uint8_t, "press": t.uint8_t},
            is_manufacturer_specific=False,
        )

        def handle_message(self, hdr, args, *extra, **kwargs):
            """The refresh button is followed by an "on", the brightness buttons are not."""
            if hdr.frame_control.is_cluster and hdr.command_id == AWOX_REFRESH_COMMAND_ID:
                self.endpoint.device.follow_up_on_expected_since = time.monotonic()
            super().handle_message(hdr, args, *extra, **kwargs)

    signature = {
        # <SimpleDescriptor endpoint=1 profile=260 device_type=2048
        # device_version=1
        # input_clusters=[0, 3, 4, 4096]
        # output_clusters=[0, 3, 4, 5, 6, 8, 768, 4096]>
        # <SimpleDescriptor endpoint=3 profile=4751 device_type=2048
        # device_version=1
        # input_clusters=[65360, 65361]
        # output_clusters=[65360, 65361]>
        # NodeDescriptor(logical_type=<LogicalType.EndDevice: 2>, complex_descriptor_available=0, user_descriptor_available=0, reserved=0, aps_flags=0, frequency_band=<FrequencyBand.Freq2400MHz: 8>, mac_capability_flags=<MACCapabilityFlags.AllocateAddress: 128>, manufacturer_code=4417, maximum_buffer_size=66, maximum_incoming_transfer_size=66, server_mask=10752, maximum_outgoing_transfer_size=66, descriptor_capability_field=<DescriptorCapability.NONE: 0>, *allocate_address=True, *is_alternate_pan_coordinator=False, *is_coordinator=False, *is_end_device=True, *is_full_function_device=False, *is_mains_powered=False, *is_receiver_on_when_idle=False, *is_router=False, *is_security_capable=False)
        MODELS_INFO: [
            ("AwoX", "TLSR82xx"),
            ("AwoX", "ERCU_3groups_Zm"),
        ],
        ENDPOINTS: {
            1: {
                PROFILE_ID: zha.PROFILE_ID,
                DEVICE_TYPE: zha.DeviceType.COLOR_CONTROLLER,
                INPUT_CLUSTERS: [
                    Basic.cluster_id,
                    Identify.cluster_id,
                    Groups.cluster_id,
                    LightLink.cluster_id,
                ],
                OUTPUT_CLUSTERS: [
                    Basic.cluster_id,
                    Identify.cluster_id,
                    Groups.cluster_id,
                    Scenes.cluster_id,
                    OnOff.cluster_id,
                    LevelControl.cluster_id,
                    Color.cluster_id,
                    LightLink.cluster_id,
                ],
            },
            3: {
                PROFILE_ID: 0x128F,
                DEVICE_TYPE: zha.DeviceType.COLOR_CONTROLLER,
                INPUT_CLUSTERS: [
                    0xFF50,
                    0xFF51,
                ],
                OUTPUT_CLUSTERS: [
                    0xFF50,
                    0xFF51,
                ],
            },
        },
    }

    replacement = {
        ENDPOINTS: {
            1: {
                PROFILE_ID: zha.PROFILE_ID,
                DEVICE_TYPE: zha.DeviceType.COLOR_CONTROLLER,
                INPUT_CLUSTERS: [
                    Basic.cluster_id,
                    Identify.cluster_id,
                    Groups.cluster_id,
                    LightLink.cluster_id,
                    AwoxActiveGroup,
                ],
                OUTPUT_CLUSTERS: [
                    Basic.cluster_id,
                    Identify.cluster_id,
                    Groups.cluster_id,
                    Scenes.cluster_id,
                    AwoxOnOffCluster,
                    AwoxLevelControlCluster,
                    AwoxColorCluster,
                    LightLink.cluster_id,
                ],
            },
            3: {
                PROFILE_ID: 0x128F,
                DEVICE_TYPE: zha.DeviceType.COLOR_CONTROLLER,
                INPUT_CLUSTERS: [
                    0xFF50,
                    0xFF51,
                ],
                OUTPUT_CLUSTERS: [
                    0xFF50,
                    0xFF51,
                ],
            },
        }
    }

    device_automation_triggers = {
        (SHORT_PRESS, TURN_ON): {COMMAND: COMMAND_ON, CLUSTER_ID: 6, ENDPOINT_ID: 1},
        (SHORT_PRESS, TURN_OFF): {COMMAND: COMMAND_OFF, CLUSTER_ID: 6, ENDPOINT_ID: 1},
        (SHORT_PRESS, "green"): {
            COMMAND: COMMAND_AWOX_COLOR,
            CLUSTER_ID: 768,
            ENDPOINT_ID: 1,
            PARAMS: {"color": 85},
        },
        (LONG_PRESS, "green"): {
            COMMAND: COMMAND_MOVE_TO_HUE_SATURATION,
            CLUSTER_ID: 768,
            ENDPOINT_ID: 1,
            PARAMS: {"hue": 85},
        },
        (SHORT_PRESS, "red"): {
            COMMAND: COMMAND_AWOX_COLOR,
            CLUSTER_ID: 768,
            ENDPOINT_ID: 1,
            PARAMS: {"color": 255},
        },
        (LONG_PRESS, "red"): {
            COMMAND: COMMAND_MOVE_TO_HUE_SATURATION,
            CLUSTER_ID: 768,
            ENDPOINT_ID: 1,
            PARAMS: {"hue": 255},
        },
        (SHORT_PRESS, "color_refresh"): {
            COMMAND: COMMAND_ENHANCED_MOVE_HUE,
            CLUSTER_ID: 768,
            ENDPOINT_ID: 1,
            PARAMS: {"move_mode": 1},
        },
        (LONG_PRESS, "color_refresh"): {
            COMMAND: COMMAND_ENHANCED_MOVE_HUE,
            CLUSTER_ID: 768,
            ENDPOINT_ID: 1,
            PARAMS: {"move_mode": 3},
        },
        (SHORT_PRESS, "blue"): {
            COMMAND: COMMAND_AWOX_COLOR,
            CLUSTER_ID: 768,
            ENDPOINT_ID: 1,
            PARAMS: {"color": 170},
        },
        (LONG_PRESS, "blue"): {
            COMMAND: COMMAND_MOVE_TO_HUE_SATURATION,
            CLUSTER_ID: 768,
            ENDPOINT_ID: 1,
            PARAMS: {"hue": 170},
        },
        (SHORT_PRESS, "refresh"): {
            COMMAND: COMMAND_AWOX_REFRESH,
            CLUSTER_ID: 8,
            ENDPOINT_ID: 1,
            PARAMS: {"press": 1},
        },
        (LONG_PRESS, "refresh"): {
            COMMAND: COMMAND_AWOX_REFRESH,
            CLUSTER_ID: 8,
            ENDPOINT_ID: 1,
            PARAMS: {"press": 2},
        },
        (SHORT_PRESS, DIM_UP): {
            COMMAND: COMMAND_STEP_ON_OFF,
            CLUSTER_ID: 8,
            ENDPOINT_ID: 1,
            PARAMS: {"step_mode": 0},
        },
        (LONG_PRESS, DIM_UP): {
            COMMAND: COMMAND_MOVE_TO_LEVEL_ON_OFF,
            CLUSTER_ID: 8,
            ENDPOINT_ID: 1,
            PARAMS: {"level": 254},
        },
        (SHORT_PRESS, DIM_DOWN): {
            COMMAND: COMMAND_STEP_ON_OFF,
            CLUSTER_ID: 8,
            ENDPOINT_ID: 1,
            PARAMS: {"step_mode": 1},
        },
        (LONG_PRESS, DIM_DOWN): {
            COMMAND: COMMAND_MOVE_TO_LEVEL_ON_OFF,
            CLUSTER_ID: 8,
            ENDPOINT_ID: 1,
            PARAMS: {"level": 1},
        },
        (SHORT_PRESS, "heart_1"): {
            COMMAND: COMMAND_RECALL,
            CLUSTER_ID: 5,
            ENDPOINT_ID: 1,
            PARAMS: {"scene_id": 1},
        },
        (SHORT_PRESS, "heart_2"): {
            COMMAND: COMMAND_RECALL,
            CLUSTER_ID: 5,
            ENDPOINT_ID: 1,
            PARAMS: {"scene_id": 2},
        },
        # Long press on a heart button sends Scenes "store" (as Zigbee2MQTT's eglo99099_recall_long_press)
        (LONG_PRESS, "heart_1"): {
            COMMAND: COMMAND_STORE,
            CLUSTER_ID: 5,
            ENDPOINT_ID: 1,
            PARAMS: {"scene_id": 1},
        },
        (LONG_PRESS, "heart_2"): {
            COMMAND: COMMAND_STORE,
            CLUSTER_ID: 5,
            ENDPOINT_ID: 1,
            PARAMS: {"scene_id": 2},
        },
        (SHORT_PRESS, "warm"): {
            COMMAND: COMMAND_STEP_COLOR_TEMP,
            CLUSTER_ID: 768,
            ENDPOINT_ID: 1,
            PARAMS: {"step_mode": 1},
        },
        (LONG_PRESS, "warm"): {
            COMMAND: COMMAND_MOVE_TO_COLOR_TEMP,
            CLUSTER_ID: 768,
            ENDPOINT_ID: 1,
            PARAMS: {"color_temp_mireds": 454},
        },
        (SHORT_PRESS, "cold"): {
            COMMAND: COMMAND_STEP_COLOR_TEMP,
            CLUSTER_ID: 768,
            ENDPOINT_ID: 1,
            PARAMS: {"step_mode": 3},
        },
        (LONG_PRESS, "cold"): {
            COMMAND: COMMAND_MOVE_TO_COLOR_TEMP,
            CLUSTER_ID: 768,
            ENDPOINT_ID: 1,
            PARAMS: {"color_temp_mireds": 153},
        },
    }