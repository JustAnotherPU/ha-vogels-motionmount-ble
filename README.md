<div align="center">

<img src="docs/media/motionmount-voice-panel.gif" alt="Asking the wall panel to move the TV to the dining table: Home Assistant moves the Vogel's MotionMount; the room on the left is a 3D model" width="720">

# Vogel's MotionMount (Bluetooth)

**Control the Bluetooth MotionMount TV arm from Home Assistant.**<br>Through your Bluetooth adapter or an ESPHome Bluetooth proxy.

[![Latest release](https://img.shields.io/github/v/release/JustAnotherPU/ha-vogels-motionmount-ble?label=release)](https://github.com/JustAnotherPU/ha-vogels-motionmount-ble/releases/latest) [![Home Assistant 2024.8+](https://img.shields.io/badge/Home%20Assistant-2024.8%2B-41BDF5)](#requirements) [![HACS custom](https://img.shields.io/badge/HACS-custom-41BDF5)](#install) [![MIT licence](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

[Install](#install) · [Configuration](#configuration) · [Known limits](#known-limits) · [Guide](docs/GUIDE.md) · [Demo](https://www.reddit.com/r/VogelsOfficial/comments/1yb9g9b/)

</div>

> [!IMPORTANT]
> Vogel's MotionMount (Bluetooth) is free and not for commercial use. Please don't sell it, charge for installing it, or bundle it in a paid product.

The official MotionMount integration only supports the Ethernet Pro model. This one talks to the Bluetooth model directly.

## Features

| Entity | What it does |
| --- | --- |
| Preset buttons | One per preset saved on the mount, plus Back to wall |
| Position | Which preset the TV is at, with a `status` attribute |
| Extension, Rotation | Sliders |

[Entity details](docs/GUIDE.md#what-you-get).

## Requirements

- Home Assistant 2024.8 or later
- A connectable Bluetooth adapter, or an ESPHome Bluetooth proxy with active connections enabled, within range of the mount

## Install

1. HACS → three-dot menu → **Custom repositories**
2. Add `https://github.com/JustAnotherPU/ha-vogels-motionmount-ble`, category **Integration**
3. Install **Vogel's MotionMount (Bluetooth)** and restart Home Assistant
4. The mount is discovered over Bluetooth. Confirm it in **Settings → Devices & services**.

[Install notes](docs/GUIDE.md#install-notes).

## Configuration

| Item | Where |
| --- | --- |
| Presets | Made in the Vogel's MotionMount app; reload after changes ([details](docs/GUIDE.md#presets)) |
| Debug logs | [docs/GUIDE.md](docs/GUIDE.md#debug-logs) |

## Tested on

One mount, Home Assistant 2026.12, through a Bluetooth proxy.

## Known limits

- Other firmware versions may behave differently.

## Credits

The write command and preset layout come from [howm/homebridge-vogels-motionmount](https://github.com/howm/homebridge-vogels-motionmount) (MIT). The position read-back was found by polling the mount's characteristics during a move.

Not affiliated with or endorsed by Vogel's.

## License

MIT ([LICENSE](LICENSE)). The code stays under MIT; keeping it free and non-commercial is the author's wish, separate from the licence.
