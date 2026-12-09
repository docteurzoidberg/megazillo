# Megazillo firmware

**English** | [Français](README.fr.md)

The firmware of Megazillo is **not in this repository**. It lives in the zilloscope core,
[**zilloscope-sdk**](https://github.com/docteurzoidberg/zilloscope-sdk), project [`projects/megazillo/`](https://github.com/docteurzoidberg/zilloscope-sdk/tree/main/projects/megazillo):
ESPHome device configuration, screens and effects, simulator, Home Assistant card and dashboard, "Zilloscope Cast"
add-on.

Documentation of the core: [**Zilloscope docs**](https://docteurzoidberg.github.io/zilloscope-docs/), in particular
[flashing the firmware](https://docteurzoidberg.github.io/zilloscope-docs/user/firmware/flash) and [Home Assistant](https://docteurzoidberg.github.io/zilloscope-docs/user/home-assistant/overview).

## In this folder

| File | Content |
|---|---|
| `devices/radar-test.yaml` | standalone test bench of the HLK-LD6004 presence radar on an ESP32-S3-DevKitC-1, not part of the display firmware; protocol in [`docs/presence-radar-test.md`](../docs/presence-radar-test.md) |
