# Feasibility study: 6-panel HUB75 display under ESPHome

**English** | [Français](fr/feasibility-study.md)

Study carried out on 2026-11-25, on paper: no hardware bought, no firmware compiled for a device.
The figures come from the driver code read at the source, from the manufacturers' datasheets and schematics (folders
`docs/hardware/*/sources/`) and from calculations. Estimates are flagged as such.

## 1. Target

| | |
|---|---|
| Panels | 6 × HUB75 64×32 at 2.5 mm pitch (P2.5), 1/16 scan |
| Resolution | 192 × 64 pixels (horizontal strip), i.e. 12,288 pixels |
| Lit area | 480 × 160 mm (3 columns × 2 rows of 160 × 80 mm panels) |
| Firmware | ESPHome, native `hub75` component (`esp-hub75` driver) |
| Content | generated on the ESP32 (text, clock, graphics), 30 fps or more targeted |
| Power | 5 V taken from a free Molex plug of the PC's modular power supply |

## 2. Controller

The `esp-hub75` driver stores the image as **bit planes**: the memory is
**pixels × colour depth (bits) × 1 byte**, plus a few KB of DMA descriptors. For 12,288 pixels:

| Depth | Single buffer | Double buffer |
|---|---|---|
| 6 bits | 72 KB | 144 KB |
| 8 bits | 96 KB | 192 KB |
| 10 bits | 120 KB | 240 KB |

- **Up to version 0.3.5** (the one in ESPHome 2026.10 and 2026.11.1), on ESP32-S3, these buffers go **only in internal
  SRAM**, in a single block. With WiFi and the API, about 190 to 220 KB remain (estimate): the 8-bit double buffer
  does not fit, the 6-bit one barely fits.
- **Version 0.4.0** (released on 2026-11-23) puts the buffers in **octal PSRAM** (`HUB75_EXTERNAL_FRAMEBUFFERS`,
  octal PSRAM at 80 MHz recommended). Quad PSRAM is too slow: at 20 MHz, the HUB75 stream reads 40 MB/s.
- **Chosen: ESP32-S3 with octal PSRAM, driver ≥ 0.4.0, 8 bits double-buffered** (2 × 96 KB in PSRAM).
- ESPHome 2026.11.1 still ships 0.3.5. `projects/megazillo/esphome/devices/megazillo-waveshare.yaml` (core `zilloscope-sdk`) forces 0.4.0 through
  `esp32: framework: components:` (ESPHome accepts it, with a "version conflict" warning) and enables
  `CONFIG_HUB75_EXTERNAL_FRAMEBUFFERS` (Kconfig option of 0.4.0, S3 and P4, requires `CONFIG_SPIRAM`). Between 0.3.5 and
  0.4.0, the public headers only add fields and rename scan types while keeping the
  old names: ESPHome's `hub75` component compiles as is (checked at the 2026-11-26 compile; operation
  in PSRAM is still to be checked on the board). Sources: 0.3.5 and 0.4.0 archives from the Espressif registry (`esphome/esp-hub75`),
  https://github.com/esphome-libs/esp-hub75/blob/v0.4.0/docs/MENUCONFIG.md (octal PSRAM at 80 MHz recommended on S3,
  fallback: lower the HUB75 clock, then go back to internal buffers).

Boards studied (sheets in `docs/hardware/`):

| Board | Module | Verdict |
|---|---|---|
| **Waveshare ESP32-S3-RGB-Matrix** | WROOM-2 N32R16V (octal flash and PSRAM 16 MB) | **recommended**: designed for 6 panels, manufacturer examples on `esp-hub75`, $24.99. Known HUB75 pinout, no ESPHome preset, only 2 free GPIOs |
| Adafruit MatrixPortal S3 | quad PSRAM 2 MB | rejected |
| Huidu HD-WF2 | no PSRAM | rejected |
| Home-made board (N16R8) | — | unnecessary, off-the-shelf is enough |

Level shifting: the Waveshare has 74**HC**245s powered at 5 V. A 3.3 V "1" is out of specification
for an HC input at 5 V: it almost always works, to be tested.

## 3. Refresh rate and frames per second

- **Panel scan** (DMA, without the processor): 95 to 171 Hz at 8 bits at 20 MHz, about 114 Hz if the PSRAM
  imposes 13 MHz. The driver reduces the precision of dark shades to hold the requested rate.
- **Content frames per second**: drawing the 12,288 pixels takes about 6 to 9 ms in SRAM, 10 to 20 ms in
  PSRAM (estimates, no published measurement). The ESPHome loop runs every 16 ms: **30 to 50 fps** targeted.
- **Dedicated task** (external component): steady pace and up to about 60 fps in PSRAM. `flip_buffer()` only
  swaps at the end of a scan and does not wait: at most one frame every 2 scans, and never two swaps
  in the same scan. Optional.

## 4. Panels

- **Compatible**: 1/16 scan (`STANDARD_TWO_SCAN`) or 1/8 (`SCAN_1_8_32PX_*`); GENERIC, FM6126A,
  ICN2038S, FM6124, MBI5124, DP3246 chips.
- **Incompatible**: 64×32 with 1/4 scan; PWM chips with memory (ICN2153, MBI5153, DP5125…).
- Declare `e_pin` even at 1/16 (the driver holds it low; on the Waveshare, otherwise the input floats).
- Design panel: **Adafruit 5036** (3D model available, 160 × 80 × 17.5 mm, 6 M3 inserts). The panel
  ordered is not chosen; see `docs/hardware/panel-p2.5-64x32/specs.md`.

## 5. Power

- P2.5 64×32 panel (Waveshare): 12 W maximum, i.e. 2.5 A in full white at full brightness.
- With the 21 % transmission smoked acrylic (PLEXIGLAS GS Grey 7C83), the brightness has to go up:

| Content | Estimated power (6 panels) |
|---|---|
| Text on black background | ~10 to 12 W |
| Colourful graphics | ~17 to 27 W |
| Very bright image, full brightness | **~40 W (8 A)** |
| Full white, full brightness (to be forbidden by the firmware) | 72 W (15 A) |

- **PC power supply Molex**: about 8 to 10 A per cable; SATA excluded (~4.5 A). Two cables recommended,
  of the **same brand** as the power supply. The display only turns on with the PC.
- **4-pole LP-16** at the input: two +5 V / GND pairs, i.e. 4 A per pin in the realistic worst case.
- **Brightness cap in the firmware**, not just a default value. Brightness set from
  Home Assistant according to the time of day or the ambient light.

## 6. Enclosure

Style **D** chosen (retro / military, rounded khaki frame), studied in the Blender mockup (`design/blender/`).
The enclosure was then designed in Fusion on the received panels; its technical description is in
`docs/enclosure.md`. In short (2026-12-09):

- front: 3 mm smoked acrylic, 21 % transmission (PLEXIGLAS GS Grey 7C83), in a single piece, directly against the LEDs, without an egg-crate grid;
- frame 502 × 182 × 48 in 4 parts (cuts at ±80, all ≤ 250 × 250 mm for the U1), invisible joints:
  moulded tabs, dovetail keys slid in from the back, V-groove on the front;
- panels screwed to the back by their 4 corner inserts (M3×12 socket head screws in wells), linked to each other by
  bars pressed into their empty bosses;
- back in 3 parts, fixed by M3×12 countersunk screws on inserts, 2 keyholes for wall hanging;
- LP-16 on a bossed plate on the right side, connector facing down.
