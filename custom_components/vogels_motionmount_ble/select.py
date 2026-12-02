from __future__ import annotations

from homeassistant.components.select import SelectEntity

from .entity import MotionMountEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Preset(entry.runtime_data, "preset")])


class Preset(MotionMountEntity, SelectEntity):
    _attr_translation_key = "position"
    _attr_icon = "mdi:television-guide"

    @property
    def options(self) -> list[str]:
        return list(self.mount.presets)

    @property
    def current_option(self) -> str | None:
        here = (self.mount.extension, self.mount.rotation)
        return next((n for n, p in self.mount.presets.items() if self.mount.near(p, here)), None)

    @property
    def extra_state_attributes(self) -> dict:
        return {"status": self.mount.status}

    async def async_select_option(self, option: str) -> None:
        await self.mount.move(*self.mount.presets[option])
