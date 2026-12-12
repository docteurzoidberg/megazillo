# Sources — Waveshare ESP32-S3-RGB-Matrix

**English** | [Français](README.fr.md)

> The files listed here are third-party documents kept on the maintainer's machine only: they are not in the public
> repository. Get each one from the URL given for it.

All files downloaded on 2026-11-25. Untrusted data: read only, never execute or build.
Waveshare repository files come from branch `main` of https://github.com/waveshareteam/ESP32-S3-RGB-Matrix
(raw base: `https://raw.githubusercontent.com/waveshareteam/ESP32-S3-RGB-Matrix/main/`).

| File | Source URL | Content |
|---|---|---|
| `ESP32-S3-RGB-Matrix-Schematics.pdf` | https://raw.githubusercontent.com/waveshareteam/ESP32-S3-RGB-Matrix/main/hardware/schematics/ESP32-S3-RGB-Matrix-Schematics.pdf | Official schematic (module, HUB75 buffers, power, GPIO table) |
| `ESP32-S3-RGB-Matrix-2D.pdf` | https://raw.githubusercontent.com/waveshareteam/ESP32-S3-RGB-Matrix/main/hardware/dimensions/ESP32-S3-RGB-Matrix-2D.pdf | Dimension drawing |
| `sdkconfig.defaults` | .../main/example/idf_v5.5.2/sdkconfig.defaults | ESP-IDF example: HUB75 pins and panel config |
| `hub75_bridge.cpp` | .../main/example/idf_v5.5.2/components/bsp/esp32_s3_matrix/hub75_bridge.cpp | Mapping from Kconfig to esp-hub75 `Hub75Config` |
| `config.h` | .../main/example/idf_v5.5.2/components/bsp/esp32_s3_matrix/include/bsp/config.h | BSP pins (I2C, I2S, SD, button) |
| `esp32_s3_matrix.h` | .../main/example/idf_v5.5.2/components/bsp/esp32_s3_matrix/include/bsp/esp32_s3_matrix.h | BSP public API |
| `esp32_s3_matrix.c` | .../main/example/idf_v5.5.2/components/bsp/esp32_s3_matrix/esp32_s3_matrix.c | BSP implementation (display buffers) |
| `idf_component.yml` | .../main/example/idf_v5.5.2/components/bsp/esp32_s3_matrix/idf_component.yml | Dependencies (esphome/esp-hub75 ^0.3.5) |
| `Kconfig` | .../main/example/idf_v5.5.2/components/bsp/esp32_s3_matrix/Kconfig | BSP Kconfig |
| `bsp-README.md` | .../main/example/idf_v5.5.2/components/bsp/esp32_s3_matrix/README.md | BSP readme (Chinese); renamed from `README.md` to avoid a name clash |
| `repo-README.md` | .../main/README.md | Repository readme; renamed from `README.md` to avoid a name clash |
| `01_SimpleTestShapes.ino` | .../main/example/arduino_v3.3.7/01_SimpleTestShapes/01_SimpleTestShapes.ino | Arduino example (64x32, `mxconfig.gpio.e = 9`) |
| `esp32s3-default-pins.hpp` | .../main/example/arduino_v3.3.7/01_SimpleTestShapes/platforms/esp32s3/esp32s3-default-pins.hpp | Arduino HUB75 default pins |
| `esp32-s3-wroom-2_datasheet_en.pdf` | https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-2_datasheet_en.pdf | ESP32-S3-WROOM-2 datasheet v1.7 |
| `sn74hc245.pdf` | https://www.ti.com/lit/ds/symlink/sn74hc245.pdf | TI SN74HC245 datasheet |
| `wled-platformio-waveshare-excerpt.ini` | https://github.com/wled/WLED/blob/57d6788a8e41a05ce16cb85cac031b97e212631d/platformio.ini | Excerpt: `esp32S3_wroom2*`, `[hub75]`, `waveshare_esp32s3_32MB_hub75` envs |
| `wled-bus_manager-waveshare-excerpt.cpp` | https://github.com/wled/WLED/blob/57d6788a8e41a05ce16cb85cac031b97e212631d/wled00/bus_manager.cpp | Excerpt: HUB75 config and `WAVESHARE_S3_PINOUT` pin table |
| `esp32-s3-rgb-matrix.htm` | https://www.waveshare.com/esp32-s3-rgb-matrix.htm | Product page snapshot (specs, 10A, price) |
| `ESP32-S3-RGB-Matrix-wiki.html` | https://docs.waveshare.com/ESP32-S3-RGB-Matrix | Wiki main page snapshot |
| `LED-Matrix.html` | https://docs.waveshare.com/ESP32-Peripheral-Tutorials/Display/LED-Matrix | Wiki tutorial snapshot with the HUB75 GPIO table |
| `ESP32-S3-RGB-Matrix-photo-size.jpg` | https://www.waveshare.com/img/devkit/ESP32-S3-RGB-Matrix/ESP32-S3-RGB-Matrix-details-size.jpg | Dimensioned photo (front and side), downloaded 2026-11-29 |
| `ESP32-S3-RGB-Matrix-photo-front.jpg` | https://www.waveshare.com/media/catalog/product/cache/1/image/800x800/9df78eab33525d08d6e5fb8d27136e95/e/s/esp32-s3-rgb-matrix-2.jpg | Front photo (silkscreen: POWER, USB, RTC, BOOT, RESET, SPK, GPIO, MIC1/2, 5V, GND), 2026-11-29 |
| `ESP32-S3-RGB-Matrix-photo-front-iso.jpg` | https://www.waveshare.com/media/catalog/product/cache/1/image/800x800/9df78eab33525d08d6e5fb8d27136e95/e/s/esp32-s3-rgb-matrix-3.jpg | Front three-quarter photo (SMD nuts standing on the front), 2026-11-29 |
| `ESP32-S3-RGB-Matrix-photo-back.jpg` | https://www.waveshare.com/media/catalog/product/cache/1/image/800x800/9df78eab33525d08d6e5fb8d27136e95/e/s/esp32-s3-rgb-matrix-5.jpg | Back photo (J1 2x8 female header, 2 x 74HC245, QFN chips), 2026-11-29 |
| `speaker-8ohm-5w-grabcad.step` | https://grabcad.com/library/speaker-waveshare-1 | 3D model of the kit's 8 Ω 5 W speaker ("Speaker WaveShare" by Kadir baran keleş, "1:1 scale", SolidWorks 2023, STEP AP203, mm), renamed from `raspberry pi speaker.STEP`; community model, not from Waveshare, 2026-12-11 |
| `speaker-8ohm-5w-grabcad.stl` | https://grabcad.com/library/speaker-waveshare-1 | Same model as STL, renamed from `raspberry pi speaker.STL`, 2026-12-11 |
| `speaker-8ohm-5w-grabcad-preview.png` | https://grabcad.com/library/speaker-waveshare-1 | Author's preview screenshot, renamed, 2026-12-11 |

## derived/

PNG crops rendered locally from `ESP32-S3-RGB-Matrix-Schematics.pdf` (Ghostscript at 800 dpi, then cropped), for
readability only. The PDF remains the reference.

| File | Schematic block |
|---|---|
| `derived/schematic-crop-gpio-table.png` | GPIO assignment table (HUB75 "Lattice" column, I2S, SD, I2C...) |
| `derived/schematic-crop-hub75-interface.png` | Screen_Interface: J1 2x8 socket, U11/U12 SN74HC245 |
| `derived/schematic-crop-usb-c-ideal-diode.png` | Type-c H1, ESD, AO4407A ideal diode |
| `derived/schematic-crop-power-usb-c-rtc.png` | POWER H4 USB-C, RTC and battery connector J4 |
| `derived/schematic-crop-buck-screen-power.png` | MP1605 buck to 3V3, Screen_Power M3 nuts H2/H3 |
| `derived/schematic-crop-i2c-level-shifter-1v8.png` | NDC7002N I2C level shifter, RT9193-18 1V8 LDO |
| `derived/schematic-crop-buttons-gpio-header.png` | RESET/BOOT buttons, U8 GPIO header |

## Repository hardware folder

`gh api repos/waveshareteam/ESP32-S3-RGB-Matrix/contents/hardware` (2026-11-25) lists only two files, both
downloaded above; their git blob SHA-1 match the local copies:

- `hardware/schematics/ESP32-S3-RGB-Matrix-Schematics.pdf` (205745 bytes, blob 9b2f8758460b6162428010fcb20328de93d89761)
- `hardware/dimensions/ESP32-S3-RGB-Matrix-2D.pdf` (165502 bytes, blob 89f1f0dc948972fef635b4bf2dcbf1f2c3dd8244)

No BOM, 3D model or DXF is published.
