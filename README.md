# Vogel's MotionMount (Bluetooth) for Home Assistant

Control the Bluetooth version of the Vogel's MotionMount motorised TV arm from Home Assistant. The official MotionMount integration only supports the Ethernet Pro model. This one talks to the Bluetooth model directly, through your Home Assistant Bluetooth adapter or an ESPHome Bluetooth proxy.

## What you get

- A button for each preset saved on the mount, plus Back to wall
- A Position select showing which preset the TV is at, with a `status` attribute: `moving`, `confirmed`, `mismatch` (it stopped short of the target) or `unconfirmed` (the mount could not be read)
- Extension (0 to 100 %) and Rotation (-100 to 100) sliders

After each move the integration keeps reading the position from the mount until the arm stops, then reports where the TV really ended up. It also checks every 10 minutes, so moves made with the Vogel's app or the remote show up too.

## Install

With HACS:

1. HACS → three-dot menu → **Custom repositories**
2. Add `https://github.com/JustAnotherPU/ha-vogels-motionmount-ble`, category **Integration**
3. Install **Vogel's MotionMount (Bluetooth)** and restart Home Assistant
4. The mount is discovered over Bluetooth. Confirm it in **Settings → Devices & services**. If you dismissed that card, use **Add integration → Vogel's MotionMount (Bluetooth)** and pick it from the list.

Manual install: copy `custom_components/vogels_motionmount_ble` into your `config/custom_components` folder and restart.

## Requirements

- Home Assistant 2024.8 or later (only tested on 2026.12)
- A connectable Bluetooth adapter, or an ESPHome Bluetooth proxy with active connections enabled, within range of the mount
- Presets are created in the Vogel's MotionMount app. The integration reads them when it starts, so reload it after you change them.

## Limitations

Tested on one mount with Home Assistant 2026.12, through a Bluetooth proxy. Other firmware versions may behave differently. If something fails, open an issue with debug logs:

```yaml
logger:
  logs:
    custom_components.vogels_motionmount_ble: debug
```

## Credits

The write command and preset layout come from [howm/homebridge-vogels-motionmount](https://github.com/howm/homebridge-vogels-motionmount) (MIT). The position read-back was found by polling the mount's characteristics during a move.

Not affiliated with or endorsed by Vogel's.

## License

MIT
