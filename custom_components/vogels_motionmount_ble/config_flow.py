from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.components.bluetooth import BluetoothServiceInfoBleak, async_discovered_service_info
from homeassistant.config_entries import ConfigFlow
from homeassistant.const import CONF_ADDRESS

from . import DOMAIN
from .protocol import SERVICE

TITLE = "Vogel's MotionMount"


class MotionMountConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_bluetooth(self, discovery_info: BluetoothServiceInfoBleak):
        await self.async_set_unique_id(discovery_info.address)
        self._abort_if_unique_id_configured()
        self._address = discovery_info.address
        self.context["title_placeholders"] = {"name": discovery_info.name}
        return await self.async_step_confirm()

    async def async_step_confirm(self, user_input: dict[str, Any] | None = None):
        if user_input is not None:
            return self.async_create_entry(title=TITLE, data={CONF_ADDRESS: self._address})
        self._set_confirm_only()
        return self.async_show_form(step_id="confirm")

    async def async_step_user(self, user_input: dict[str, Any] | None = None):
        """Manual add: pick from mounts Bluetooth has seen (for a dismissed or missed discovery card)."""
        if user_input is not None:
            await self.async_set_unique_id(user_input[CONF_ADDRESS], raise_on_progress=False)
            self._abort_if_unique_id_configured()
            return self.async_create_entry(title=TITLE, data={CONF_ADDRESS: user_input[CONF_ADDRESS]})
        configured = self._async_current_ids(include_ignore=False)
        found = {i.address: f"{i.name} ({i.address})" for i in async_discovered_service_info(self.hass, connectable=True)
                 if SERVICE in i.service_uuids and i.address not in configured}
        if not found:
            return self.async_abort(reason="no_devices_found")
        return self.async_show_form(step_id="user", data_schema=vol.Schema({vol.Required(CONF_ADDRESS): vol.In(found)}))
