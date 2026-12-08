# Guide

Back to the [README](../README.md).

Control the Bluetooth version of the Vogel's MotionMount motorised TV arm from Home Assistant. The official MotionMount integration only supports the Ethernet Pro model. This one talks to the Bluetooth model directly, through your Home Assistant Bluetooth adapter or an ESPHome Bluetooth proxy.

## What you get

- A button for each preset saved on the mount, plus Back to wall
- A Position select showing which preset the TV is at, with a `status` attribute: `moving`, `confirmed`, `mismatch` (it stopped short of the target) or `unconfirmed` (the mount could not be read)
- Extension (0 to 100 %) and Rotation (-100 to 100) sliders

After each move the integration keeps reading the position from the mount until the arm stops, then reports where the TV really ended up. It also checks every 10 minutes, so moves made with the Vogel's app or the remote show up too.

## Install notes

If you dismissed the discovery card, use **Add integration → Vogel's MotionMount (Bluetooth)** and pick it from the list.

Manual install: copy `custom_components/vogels_motionmount_ble` into your `config/custom_components` folder and restart.

## Presets

Presets are created in the Vogel's MotionMount app. The integration reads them when it starts, so reload it after you change them.

## Debug logs

Tested on one mount with Home Assistant 2026.12, through a Bluetooth proxy. Other firmware versions may behave differently. If something fails, open an [issue](https://github.com/JustAnotherPU/ha-vogels-motionmount-ble/issues) with debug logs:

```yaml
logger:
  logs:
    custom_components.vogels_motionmount_ble: debug
```
