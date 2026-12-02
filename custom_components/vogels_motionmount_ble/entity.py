from __future__ import annotations

from homeassistant.helpers.device_registry import CONNECTION_BLUETOOTH, DeviceInfo
from homeassistant.helpers.entity import Entity

from . import DOMAIN, MotionMount


class MotionMountEntity(Entity):
    _attr_has_entity_name = True
    _attr_assumed_state = True

    def __init__(self, mount: MotionMount, key: str) -> None:
        self.mount = mount
        self._attr_unique_id = f"{mount.address}_{key}"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, mount.address)},
                                            connections={(CONNECTION_BLUETOOTH, mount.address)},
                                            name=mount.name, manufacturer="Vogel's", model="MotionMount")

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(self.mount.add_listener(self.async_write_ha_state))
