"""HOBEIAN ZG-305Z 2 gang switch with USB: child lock.

The plug keeps Tuya's child lock in the On/Off cluster of endpoint 1 (attribute 0x8000,
the same as Zigbee2MQTT's `tuyaOnOff({childLock: true})`). ZHA only sees the standard
On/Off cluster, so the lock had no entity. This swaps in zha-quirks' Tuya On/Off cluster,
which defines the attribute, and adds a switch for it.
"""

from zhaquirks.builder import QuirkBuilder
from zhaquirks.tuya import TuyaZBOnOffAttributeCluster

(
    QuirkBuilder("HOBEIAN", "ZG-305Z")
    .replaces(TuyaZBOnOffAttributeCluster, endpoint_id=1)
    .switch(
        attribute_name=TuyaZBOnOffAttributeCluster.AttributeDefs.child_lock.name,
        cluster_id=TuyaZBOnOffAttributeCluster.cluster_id,
        endpoint_id=1,
        translation_key="child_lock",
        fallback_name="Child lock",
    )
    .add_to_registry()
)
