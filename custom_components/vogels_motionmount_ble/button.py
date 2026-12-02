from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.util import slugify

from .entity import MotionMountEntity


async def async_setup_entry(hass, entry, async_add_entities):
    mount = entry.runtime_data
    # one button per preset stored in the mount, so simple dashboards can call button.press
    async_add_entities(Preset(mount, name) for name in mount.presets)


class Preset(MotionMountEntity, ButtonEntity):
    _attr_icon = "mdi:television-guide"

    def __init__(self, mount, preset: str) -> None:
        wall = preset == mount.wall
        super().__init__(mount, "wall" if wall else f"preset_{slugify(preset)}")
        self.preset = preset
        if not wall:
            self._attr_name = preset  # preset names come from the mount
        else:
            self._attr_translation_key = "wall"
            self._attr_icon = "mdi:wall"

    async def async_press(self) -> None:
        await self.mount.move(*self.mount.presets[self.preset])
