"""Run with: python -m pytest tests (no Home Assistant needed)."""
import importlib.util
import pathlib

_p = pathlib.Path(__file__).parents[1] / "custom_components/vogels_motionmount_ble/protocol.py"
_spec = importlib.util.spec_from_file_location("protocol", _p)
protocol = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(protocol)


def test_encode_clamps_and_packs_big_endian():
    assert protocol.encode_position(100, -64) == bytes.fromhex("0064ffc0")
    assert protocol.encode_position(150, 300) == bytes.fromhex("00640064")
    assert protocol.encode_position(-5, -300) == bytes.fromhex("0000ff9c")


def test_parse_presets_joins_name_halves_and_skips_inactive():
    values = {
        10: bytes.fromhex("01" "0064" "0063") + b"Dining Ro",  # name continues in slot 23
        23: b"om\x00\x00",
        11: bytes.fromhex("01" "0048" "ffc0") + b"Sofa",
        12: bytes.fromhex("00" "0010" "0000") + b"Unused",  # inactive slot
        13: bytes.fromhex("01" "0039" "0000"),  # active, no name
    }
    assert protocol.parse_presets(values) == {
        "Dining Room": (100, 99),
        "Sofa": (72, -64),
        "Preset 4": (57, 0),
    }


def test_parse_presets_ignores_short_slots():
    assert protocol.parse_presets({10: b"\x01\x00"}) == {}
