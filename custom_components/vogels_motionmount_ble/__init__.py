"""Vogel's MotionMount, Bluetooth LE model (the official integration only covers the Ethernet Pro)."""
from __future__ import annotations

import asyncio
import logging
import time
from collections.abc import Callable
from datetime import datetime, timedelta

from bleak_retry_connector import BleakClientWithServiceCache, establish_connection

from homeassistant.components import bluetooth
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_ADDRESS, Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryNotReady, HomeAssistantError
from homeassistant.helpers.event import async_track_time_interval

from .protocol import POS_EXT, POS_ROT, SET_POSITION, clamp, decode_int16, encode_position, parse_presets

_LOGGER = logging.getLogger(__name__)
DOMAIN = "vogels_motionmount_ble"
TOL_EXT = 3  # read-back vs preset: a preset stored at (100, 99) settles at (100, 98)
TOL_ROT = 8  # the swivel stops up to 6 short: preset (72, -64) settled at -61 (20/11) and -58 (02/12)
REFRESH = timedelta(minutes=10)  # catches moves made outside HA (Vogel's app, remote)
PLATFORMS = [Platform.BUTTON, Platform.NUMBER, Platform.SELECT]


class MotionMount:
    def __init__(self, hass: HomeAssistant, address: str, name: str) -> None:
        self.hass, self.address, self.name = hass, address, name
        self.extension = 0  # last position read from the mount (or commanded, while moving / unconfirmed)
        self.rotation = 0
        self.status = "unconfirmed"  # moving | confirmed | mismatch (target not reached) | unconfirmed (no read-back)
        self._poll: asyncio.Task | None = None
        self.wall = "Wall"  # built-in preset (0, 0): the mount does not store it
        self.presets: dict[str, tuple[int, int]] = {self.wall: (0, 0)}
        self._lock = asyncio.Lock()
        self._listeners: list[Callable[[], None]] = []

    def add_listener(self, cb: Callable[[], None]) -> Callable[[], None]:
        self._listeners.append(cb)
        return lambda: self._listeners.remove(cb)

    async def _connect(self):
        device = bluetooth.async_ble_device_from_address(self.hass, self.address, connectable=True)
        if device is None:
            raise HomeAssistantError(f"{self.name} is not in range of a connectable Bluetooth adapter or proxy")
        return await establish_connection(BleakClientWithServiceCache, device, self.name)

    def _notify(self) -> None:
        for cb in self._listeners:
            cb()

    @staticmethod
    async def _read_pos(client) -> tuple[int, int]:
        return (decode_int16(await client.read_gatt_char(POS_EXT)),
                decode_int16(await client.read_gatt_char(POS_ROT)))

    async def _read_pos_retry(self, client):
        """Read the position. A proxy sometimes serves an incomplete service list right after connecting
        ("characteristic not found"): clear the cache and reconnect, up to 3 times. Returns (pos, client)."""
        for attempt in range(4):
            try:
                return await self._read_pos(client), client
            except Exception as err:  # noqa: BLE001
                if attempt == 3:
                    await client.disconnect()  # the caller only holds the first client
                    raise
                _LOGGER.debug("%s: read failed (%s), reconnecting", self.name, err)
                try:
                    await client.clear_cache()
                except Exception:  # noqa: BLE001
                    pass
                await client.disconnect()
                await asyncio.sleep(1)
                client = await self._connect()

    @staticmethod
    def near(a: tuple[int, int], b: tuple[int, int]) -> bool:
        return abs(a[0] - b[0]) <= TOL_EXT and abs(a[1] - b[1]) <= TOL_ROT

    async def move(self, extension: float, rotation: float) -> None:
        extension, rotation = clamp(extension, rotation)
        if self._poll and not self._poll.done():
            self._poll.cancel()  # a new order replaces the confirmation of the previous one
        async with self._lock:
            client = await self._connect()
            try:
                await client.write_gatt_char(SET_POSITION, encode_position(extension, rotation), response=True)
            finally:
                await client.disconnect()
        # order acknowledged: publish the target at once (dashboards can start animating), then confirm from the mount
        self.extension, self.rotation, self.status = extension, rotation, "moving"
        self._notify()
        self._poll = self.hass.async_create_background_task(self._confirm((extension, rotation)), f"{self.name} confirm")

    async def _confirm(self, target: tuple[int, int]) -> None:
        """Poll the live position until it stops changing, then publish where the mount really is."""
        try:
            async with asyncio.timeout(150), self._lock:
                client = await self._connect()
                try:
                    t0, first, last, same, moved = time.monotonic(), None, None, 0, False
                    while time.monotonic() - t0 < 120:
                        pos, client = await self._read_pos_retry(client)
                        first = first or pos
                        moved = moved or pos != first
                        same = same + 1 if pos == last else 0
                        last = pos
                        # settled: steady for ~3 s after moving or once at target; never started: 12 s without change
                        if same >= 3 and (moved or self.near(pos, target)) or (not moved and time.monotonic() - t0 > 12):
                            break
                        await asyncio.sleep(1)
                finally:
                    await client.disconnect()
            self.extension, self.rotation = last
            self.status = "confirmed" if self.near(last, target) else "mismatch"
            if self.status == "mismatch":
                _LOGGER.warning("%s: asked %s, mount is at %s", self.name, target, last)
        except asyncio.CancelledError:
            raise
        except Exception as err:  # noqa: BLE001 - out of range / timeout: keep the target, say it is not confirmed
            _LOGGER.warning("%s: position read-back failed: %s", self.name, err)
            self.status = "unconfirmed"
        self._notify()

    async def refresh(self) -> None:
        """Read where the mount is (start-up and every REFRESH), unless a move is being confirmed."""
        if self._poll and not self._poll.done():
            return
        try:
            async with asyncio.timeout(60), self._lock:
                client = await self._connect()
                try:
                    (self.extension, self.rotation), client = await self._read_pos_retry(client)
                finally:
                    await client.disconnect()
            self.status = "confirmed"
        except Exception as err:  # noqa: BLE001
            _LOGGER.debug("%s: refresh failed: %s", self.name, err)
            if self.status == "confirmed":
                self.status = "unconfirmed"
        self._notify()

    async def load_presets(self) -> None:
        async with self._lock:
            client = await self._connect()
            try:
                chars = sorted((c for s in client.services for c in s.characteristics if c.uuid.startswith("c005fa")),
                               key=lambda c: c.handle)
                values = {}
                for i, c in enumerate(chars):
                    if "read" in c.properties:
                        try:
                            values[i] = bytes(await client.read_gatt_char(c))
                        except Exception as err:  # noqa: BLE001 - one unreadable char must not block the others
                            _LOGGER.debug("char #%d %s unreadable: %s", i, c.uuid, err)
                    _LOGGER.debug("char #%d %s %s = %s", i, c.uuid, c.properties, values.get(i, b"").hex())
            finally:
                await client.disconnect()
        self.presets.update(parse_presets(values))
        _LOGGER.info("%s: presets %s", self.name, self.presets)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    mount = MotionMount(hass, entry.data[CONF_ADDRESS], entry.title)
    try:
        await mount.load_presets()
    except Exception as err:
        raise ConfigEntryNotReady(f"{entry.title}: {err}") from err
    entry.runtime_data = mount
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    @callback  # without it HA runs the job in a worker thread and the refresh coroutine is never awaited
    def _refresh(_now: datetime | None = None) -> None:
        entry.async_create_background_task(hass, mount.refresh(), f"{entry.title} refresh")

    _refresh()
    entry.async_on_unload(async_track_time_interval(hass, _refresh, REFRESH))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    mount = entry.runtime_data
    if mount._poll and not mount._poll.done():
        mount._poll.cancel()
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
