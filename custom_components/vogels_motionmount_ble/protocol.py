"""MotionMount (Bluetooth) GATT protocol. No Home Assistant imports, so it can be tested on its own.

Write side taken from howm/homebridge-vogels-motionmount (MIT). Position read-back
(c005fa00 / c005fa01) found by polling every c005fa* characteristic during a filmed move.
"""
from __future__ import annotations

SERVICE = "3e6fe65d-ed78-11e4-895e-00026fd5c52c"
SET_POSITION = "c005fa21-0651-4800-b000-000000000000"  # write 4 bytes: int16 BE extension, int16 BE rotation
POS_EXT = "c005fa00-0651-4800-b000-000000000000"  # read int16 BE, 0..100
POS_ROT = "c005fa01-0651-4800-b000-000000000000"  # read int16 BE, -100..100
PRESET_SLOTS = range(10, 20)  # index in the handle-sorted c005fa* list; slot i + 13 holds the rest of the name
PRESET_TAIL = 13


def clamp(extension: float, rotation: float) -> tuple[int, int]:
    return max(0, min(100, int(extension))), max(-100, min(100, int(rotation)))


def encode_position(extension: float, rotation: float) -> bytes:
    ext, rot = clamp(extension, rotation)
    return ext.to_bytes(2, "big", signed=True) + rot.to_bytes(2, "big", signed=True)


def decode_int16(raw: bytes) -> int:
    return int.from_bytes(bytes(raw)[:2], "big", signed=True)


def parse_presets(values: dict[int, bytes]) -> dict[str, tuple[int, int]]:
    """values: raw bytes per index of the handle-sorted c005fa* characteristics.

    A preset slot is: 0x01 (active), int16 BE extension, int16 BE rotation, then a UTF-8 name
    that continues in slot index + 13.
    """
    presets: dict[str, tuple[int, int]] = {}
    for i in PRESET_SLOTS:
        raw = values.get(i, b"") + values.get(i + PRESET_TAIL, b"")
        if len(raw) < 5 or raw[0] != 0x01:
            continue
        name = raw[5:].decode("utf-8", "ignore").strip("\x00 ") or f"Preset {i - PRESET_SLOTS.start + 1}"
        presets[name] = (decode_int16(raw[1:3]), decode_int16(raw[3:5]))
    return presets
