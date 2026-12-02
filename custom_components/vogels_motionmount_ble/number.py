from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.const import PERCENTAGE

from .entity import MotionMountEntity


async def async_setup_entry(hass, entry, async_add_entities):
    mount = entry.runtime_data
    async_add_entities([Extension(mount, "extension"), Rotation(mount, "rotation")])


class Extension(MotionMountEntity, NumberEntity):
    _attr_translation_key = "extension"
    _attr_icon = "mdi:arrow-expand-horizontal"
    _attr_native_min_value, _attr_native_max_value, _attr_native_step = 0, 100, 1
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_mode = NumberMode.SLIDER

    @property
    def native_value(self):
        return self.mount.extension

    async def async_set_native_value(self, value: float) -> None:
        await self.mount.move(value, self.mount.rotation)


class Rotation(MotionMountEntity, NumberEntity):
    _attr_translation_key = "rotation"
    _attr_icon = "mdi:rotate-3d-variant"
    _attr_native_min_value, _attr_native_max_value, _attr_native_step = -100, 100, 1
    _attr_mode = NumberMode.SLIDER

    @property
    def native_value(self):
        return self.mount.rotation

    async def async_set_native_value(self, value: float) -> None:
        await self.mount.move(self.mount.extension, value)
