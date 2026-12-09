# Sources — Hi-Link HLK-LD6004 (60 GHz presence radar) and test bench

**English** | [Français](README.fr.md)

> The files listed here are third-party documents kept on the maintainer's machine only: they are not in the public
> repository. Get each one from the URL given for it.

Files downloaded on 2026-11-25. Untrusted data: read only, never execute or build.

## HLK-LD6004 radar

| File | Original URL | Content |
|---|---|---|
| `HLK-LD6004-module-spec-V1.1-zh.pdf` | link “HLK-LD6004模组规格书V1.1.pdf” of the product page below (signed URL `https://nuget.hlktech.com:8443/api/v1/io/signed/17872?...`, expired on the evening of 2026-11-25: go through the product page again) | Official datasheet of the module, in Chinese, V1.1 of 2026-08-28 (“modification of the module dimensions”), 12 pages: characteristics, pinout, BOOT1/BOOT0, PC tool, side mounting, axes, range, power supply, radome |
| `HLK-LD6004.step` | link “HLK-LD6004.step” of the product page (signed URL `.../signed/25075?...`) | 3D model of the module (STEP AP214, product “PCB”, exported by Open CASCADE on 2026-05-20) |
| `hlktech-goods-347.html` | https://www.hlktech.cn/en/Goods-347.html | Hi-Link product page (snapshot): description, download links |
| `esphome-ld6004.mdx` | https://github.com/esphome/esphome.io/blob/current/src/content/docs/components/sensor/ld6004.mdx (published page: https://esphome.io/components/sensor/ld6004/) | ESPHome documentation of the `ld6004` component (Markdown source): pinout, power supply, entities, zones |
| `esphome-2026.11.1-ld6004/` | wheel `esphome-2026.11.1-py3-none-any.whl` (PyPI), folders `esphome/components/ld6004/` and `esphome/components/ld600x/` | Python schema of the component (authoritative configuration keys). The files of `ld600x/` are prefixed `ld600x-` |
| `swherdman-hlk-ld6004-pinout-setup.html` | https://swherdman-com.pages.dev/blog/HLK-LD6004-pinout-setup/ | Third-party post (S. Herdman, 2026-03-02): pinout, kit with cable and CH340 USB-serial adapter. Gives “25 x 31.5 mm” for the module, contradicting datasheet V1.1 (7 × 35 mm): probably an older version or the kit's board, not retained |

Not downloaded:

- “HLK-LD6004串口通讯协议.pdf” (serial protocol): the link of the product page
  (`https://www.hlktech.cn/download/HLK-LD6004/1/HLK-LD6004串口通讯协议.pdf`) returns 404 on 2026-11-25. The ESPHome
  component implements this protocol; the user manual V1.0 it cites (sections 5.2 and 6.1) was not found.
- “6004TOOL-Eng.zip” (Windows PC tool, link `.../signed/14842?...`) and the CH341 drivers: executables, useless
  for this bench (settings made from Home Assistant).

## ESP32 board and bench power supply

| File | Original URL | Content |
|---|---|---|
| `esp32-s3-devkitc-1-user-guide-v1.1.html` | https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html | Espressif guide of the ESP32-S3-DevKitC-1 v1.1: power supply, J1/J3 pinout, RGB LED |
| `SCH_ESP32-S3-DevKitC-1_V1.1_20221130.pdf` | https://dl.espressif.com/dl/schematics/SCH_ESP32-S3-DevKitC-1_V1.1_20221130.pdf | Board schematic: U2 regulator SGM2212-3.3, D1/D7 1N5819HW diodes between VBUS and VCC_5V |
| `SGM2212-datasheet.pdf` | https://www.endrich.com/Datenbl%C3%A4tter/Aktive%20Komponenten/1690103353.pdf | SG Micro SGM2212 datasheet (800 mA LDO of the board), Endrich distributor copy |
| `1N5819HW-datasheet.pdf` | https://www.diodes.com/assets/Datasheets/1N5819HW.pdf | Diodes Inc. 1N5819HW datasheet (1 A Schottky, VF 0.45 V at 1 A) |
| `MCP1826-MCP1826S-DS22057B.pdf` | https://ww1.microchip.com/downloads/en/DeviceDoc/22057B.pdf | Microchip MCP1826/MCP1826S datasheet (1 A LDO, dropout 250 mV typ. / 400 mV max. at 1 A), chosen regulator |
| `AMS1117-ds1117.pdf` | http://www.advanced-monolithic.com/pdf/ds1117.pdf | AMS1117 datasheet (1 A LDO, dropout 1.3 V max. at 0.8 A), rejected |

ESP32-S3 consumption (peaks of 355 mA when transmitting, supply ≥ 0.5 A): ESP32-S3-WROOM-2 v1.7 datasheet,
tables 6-2 and 6-4, already stored in `../../waveshare-esp32-s3-rgb-matrix/sources/esp32-s3-wroom-2_datasheet_en.pdf`
(same chip as the WROOM-1 module of the DevKitC-1).

## derived/

Local renderings of `HLK-LD6004-module-spec-V1.1-zh.pdf` (Ghostscript, 110 dpi) and extracted text, for reading
only. The PDF remains the reference.

| File | Content |
|---|---|
| `derived/spec-p5-dimensions-pinout.png` | Page 5: photos, dimensions 35 × 7 mm, 1.27 mm pitch, silkscreen of the two rows of 5 pins |
| `derived/spec-p6-pins-boot.png` | Page 6: pin table, reference schematic (5-pin connector), BOOT1/BOOT0 |
| `derived/spec-p10-side-mounting.png` | Page 10: PC tool, side mounting at 1.5–2 m high |
| `derived/spec-p11-axes-range.png` | Page 11: X/Y/Z axes on the module, range in wall mounting (moving / seated motionless), power supply |
| `derived/spec-text-zh.txt` | Raw text of the PDF (Ghostscript `txtwrite`) |
