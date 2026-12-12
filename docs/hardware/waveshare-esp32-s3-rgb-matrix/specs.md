# Waveshare ESP32-S3-RGB-Matrix (SKU 34422) — datasheet

**English** | [Français](../../fr/hardware/waveshare-esp32-s3-rgb-matrix/specs.md)

Research of 2026-11-25, paper feasibility study: 6 HUB75 64x32 P2.5 panels (1/16 scan) chained as
64x192, ESPHome `hub75` platform (esp-hub75), panels powered separately by the 5 V Molex rail of a PC power supply.

Confidence legend:
- **[official]**: Waveshare document (schematic, GitHub repository, product page, wiki) or datasheet from the component's manufacturer.
- **[third party]**: third-party source (WLED, ESPHome, reseller).
- **[deduction]**: deduced by me from one or more sources, not written as such in those sources.

The files cited are in `sources/` (see `sources/README.md`). The enlarged schematic excerpts are in
`sources/derived/`.

## Summary table

| Item | Value | Confidence / source |
|---|---|---|
| Module | **ESP32-S3-WROOM-2-N32R16V** (U1) | [official] schematic |
| Flash | 32 MB **octal** (OPI), 1.8 V | [official] schematic + WROOM-2 datasheet v1.7 |
| PSRAM | 16 MB **octal** (OPI), in the chip's package, 1.8 V | [official] WROOM-2 datasheet, table 1-1 |
| VDD_SPI | **1.8 V** (set by eFuse on "V" chips) → GPIO47/48 at 1.8 V | [official] WROOM-2 datasheet, note 2 of table 3-1 |
| GPIO reserved by flash/PSRAM | GPIO26–32 (internal SPI bus) and GPIO33–37 (octal): not broken out (module pins 28–30 = NC) | [official] WROOM-2 datasheet, table 3-1 |
| HUB75 pinout | R1=4, G1=5, B1=6, R2=7, G2=15, B2=16, A=18, B=8, C=3, D=42, E=9, LAT=40, OE=2, CLK=41 | [official] 5 matching sources (details below) |
| HUB75 buffers | 2 × **SN74HC245DBR** (U11, U12), **Vcc = USB_5V**, DIR=GND, OE=GND | [official] schematic |
| HUB75 output level | 5 V CMOS (HC output at 5 V) | [deduction] from the schematic |
| 3.3 V input → HC245 at 5 V | **Outside the datasheet guarantee** (VIH min 3.15 V at Vcc 4.5 V; ≈3.5 V at 5 V); works in practice most of the time | [deduction] TI SN74HC245 and WROOM-2 datasheets |
| HUB75 connector | **Only 1**, J1: 2×8 female header at 2.54 mm pitch (keyed), on the back of the board (the board plugs onto the panel's input) | [official] schematic + 2D drawing |
| Power | 2 × USB-C: H1 (data + power, via AO4407A ideal diode) and H4 ("POWER", power only); both on the `USB_5V` net | [official] schematic |
| 5 V output to panels | 2 SMD nuts (H2 = USB_5V, H3 = GND), "5V power output for LED matrix panels"; very probably the 2 bottom mounting holes | [official] schematic + product page; holes [deduction] |
| "10A" | "Maximum Current Rating 10A" (product page); what it covers is not stated | [official] product page; interpretation [deduction] |
| Fuse / protection | No fuse in the schematic; TVS LTVS16H5.0ET5G on each VBUS; ESD LESD8LH5.0CT5G on D+/D− | [official] schematic |
| 3.3 V regulator | **MP1605GTF-Z** buck (U4) from USB_5V, 1 µH 3.5 A inductor | [official] schematic |
| USB | ESP32-S3 native USB (GPIO19/20), **no USB-UART bridge** | [official] schematic |
| Free GPIO | 4-pin U8 connector (SH1.0 according to the supplied cable): 1=IO45, 2=IO46, 3=3V3, 4=GND; + IO0 (BOOT button) | [official] schematic + product page |
| Buttons | Key1 = RESET (EN), Key2 = BOOT (GPIO0) | [official] schematic |
| Speaker (kit) | **8 Ω 5 W**, one supplied, on the **SPK** connector (2-pin PH2.0); no model or dimensions published; received part about **100 × 45 × 21 mm** with **4 mounting holes**, same body as the Waveshare "8Ω 5W Speaker" sold for its HDMI screens (99 × 44.5 × 21 mm, 4 × Ø 6.5 mm holes, [Tinytronics](https://www.tinytronics.nl/en/audio/speakers/speakers/waveshare-speaker-set-8%CF%89-5w)); 3D model: GrabCAD community model `sources/speaker-8ohm-5w-grabcad.step` (45 × 100 × 21 mm), in Fusion as `megazillo/models/speaker_waveshare_8ohm_5W`; its round features at the corners (Ø 5 and Ø 6 mm, centres 38 × 93 mm) are to be checked against the part. Measured with a ruler on the received part (2026-12-11, approximate): ear holes Ø ≈ 6.5, centres ≈ 36–38 × 92–93, ears ≈ 9.5 below the membrane face | [official] product page (package content); measured by the maintainer 2026-12-11; [third party] |
| Dimensions | 50.01 × 42 mm, 2 M2.5 holes at 42.54 mm spacing (one of them probably at +5 V), 1.6 mm PCB, front side 5.6 mm, back side 8.5 mm (J1 header) | [official] 2D drawing; +5 V [deduction] |
| Price | 24.99 USD (Waveshare, volume prices ≈ 24.39 / 24.09 / 23.97 USD); Electrokit (SE) 399 SEK incl. VAT, out of stock | [official] / [third party] |

## 1. Module, PSRAM, flash, VDD_SPI, reserved GPIO

**Verified:**
- The schematic ("ESP32_S3" block) gives **U1 = ESP32-S3-WROOM-2-N32R16V**. The product page and the wiki only write
  "ESP32-S3-N32R16". [official] `sources/ESP32-S3-RGB-Matrix-Schematics.pdf`
- ESP32-S3-WROOM-2 datasheet v1.7, table 1-1: `ESP32-S3-WROOM-2-N32R16V` = 32 MB flash (Octal SPI), 16 MB PSRAM
  (Octal SPI), "This module uses PSRAM integrated in the chip's package". Ambient temperature stated for the
  series −40 to 65 °C (the product page says −40 to +85 °C, which does not match the module). [official]
  `sources/esp32-s3-wroom-2_datasheet_en.pdf`
- Same datasheet, note 2 of table 3-1: "As the VDD_SPI voltage of the ESP32-S3R8V and ESP32-S3R16V chips has been set
  to 1.8 V, the working voltage for GPIO47 and GPIO48 would also be 1.8 V". Chapter 8: VDD_SPI set to 1.8 V by the
  VDD_SPI_TIEH and VDD_SPI_FORCE eFuses (so the GPIO45 level at boot does not matter for VDD_SPI). [official]
- **Consequence visible in the schematic**: I2C on IO47 (SDA) / IO48 (SCL) in the 1.8 V domain, with an **RT9193-18GB** LDO
  (U3, 3V3 → 1V8) and an **NDC7002N** dual MOSFET (M2) as a 1.8 V ↔ 3.3 V level shifter
  (4.7 kΩ pull-ups on both sides). The sensors (QMI8658, SHTC3, PCF85063, ES8311, ES7210) are on the
  `I2C_SDA/I2C_SCL` bus on the 3.3 V side. [official] `sources/derived/schematic-crop-i2c-level-shifter-1v8.png`
- Module pinout (table 3-1): pins 28, 29, 30 = **NC** (GPIO35/36/37 taken by the octal flash/PSRAM);
  GPIO26–32 are not broken out either. [official]

**Deduction:** GPIO47/48 can only be used at 1.8 V, and here they are already taken by I2C. No HUB75 signal
uses GPIO35–37 or GPIO47/48.

## 2. HUB75 pinout (priority)

| HUB75 signal | GPIO | J1 pin (schematic numbering) | Standard HUB75 pin |
|---|---|---|---|
| R1 | 4 | 15 | 1 |
| G1 | 5 | 16 | 2 |
| B1 | 6 | 13 | 3 |
| GND | — | 14 | 4 |
| R2 | 7 | 11 | 5 |
| G2 | 15 | 12 | 6 |
| B2 | 16 | 9 | 7 |
| E | 9 | 10 | 8 |
| A | 18 | 7 | 9 |
| B | 8 | 8 | 10 |
| C | 3 | 5 | 11 |
| D | 42 | 6 | 12 |
| CLK | 41 | 3 | 13 |
| LAT / STB | 40 | 4 | 14 |
| OE | 2 | 1 | 15 |
| GND | — | 2 | 16 |

Matching sources (5):
1. **Official schematic**, assignment table ("Lattice" column): IO2=OE, IO3=C, IO4=R1, IO5=G1, IO6=B1, IO7=R2,
   IO8=B, IO9=E, IO15=G2, IO16=B2, IO18=A, IO40=LAT, IO41=CLK, IO42=D. [official]
   `sources/derived/schematic-crop-gpio-table.png`
2. **Waveshare ESP-IDF example**, `sdkconfig.defaults`: `CONFIG_HUB75_PIN_R1=4` … `CONFIG_HUB75_PIN_CLK=41`, identical
   values. [official] `sources/sdkconfig.defaults`
3. **Waveshare Arduino example**: `platforms/esp32s3/esp32s3-default-pins.hpp` (identical to the default S3 pinout
   of the ESP32-HUB75-MatrixPanel-DMA library) + `mxconfig.gpio.e = 9;` in the sketch (E defaults to −1
   in the library). [official] `sources/esp32s3-default-pins.hpp`, `sources/01_SimpleTestShapes.ino`
4. **WLED** (`wled00/bus_manager.cpp`, `WAVESHARE_S3_PINOUT` block):
   `mxconfig.gpio = {4, 5, 6, 7, 15, 16, 18, 8, 3, 42, 9, 40, 2, 41};` in the order R1 G1 B1 R2 G2 B2 A B C D E LAT
   OE CLK. Build `ESP32-S3_Waveshare_HUB75` (env `waveshare_esp32s3_32MB_hub75`). [third party]
   `sources/wled-bus_manager-waveshare-excerpt.cpp`, `sources/wled-platformio-waveshare-excerpt.ini`
5. **Waveshare wiki**, "LED Matrix" tutorial: same table (R1 4, R2 7, G1 5, G2 15, B1 6, B2 16, A 18, B 8, C 3,
   D 42, E 9, CLK 41, LAT 40, OE 2). [official] `sources/LED-Matrix.html`

J1 wiring (schematic, "Screen_Interface" block): the pin pairs of J1 are numbered in the reverse order
of standard HUB75 (J1 1/2 = standard 15/16, J1 3/4 = 13/14, …, J1 15/16 = standard 1/2), but the signal
assignment is that of **standard HUB75** (including E on pin 8). [deduction]
`sources/derived/schematic-crop-hub75-interface.png`

Notes for a 64x32 1/16 panel:
- Pin 8 (E) is **tied to GND** on some 1/16 panels, on others it is not connected. Here E is
  an active 5 V output of the 74HC245 (U11, B6 → A6 `E_ROW`). If the panel ties pin 8 to GND, E must never
  go high. [deduction]
- ESPHome: `e_pin` is optional ("omit for 1/16 scan panels"). Without `e_pin`, GPIO9 is not driven and
  **the 74HC245 input stays floating** (no pull resistor on this signal in the schematic) → the E output is
  undefined. To do: either declare `e_pin: 9` if the driver holds it at 0 in 1/16 (to check in esp-hub75),
  or force GPIO9 to 0 (GPIO output). [deduction]
- GPIO3 (C) is a boot configuration pin (JTAG source selection), with no effect as long as the
  STRAP_JTAG_SEL eFuse is not programmed. GPIO39–42 are the JTAG pins (MTCK/MTDO/MTDI/MTMS): D, LAT, CLK
  use them, so JTAG goes through USB. [official] WROOM-2 datasheet + [deduction]

## 3. HUB75 output buffers and logic level

**Verified (schematic, "Screen_Interface" block):**
- 2 × **SN74HC245DBR** (HC family, not HCT). U11: R1 G1 B1 R2 G2 B2 E B; U12: A D C LAT CLK OE (A7/A8 not
  used).
- **Vcc (pin 20) = `USB_5V`** on both, 100 nF decoupling (C95, C96). DIR (pin 1) = GND → direction B → A
  (ESP side = B, panel side = A). OE (pin 19) = GND → always enabled. No series resistor or ESD protection
  visible on the HUB75 lines.
- The outputs to the panel are therefore at **5 V**. [official] + [deduction]

**Input compatibility (deduction from the datasheets):**
- SN74HC245 (TI): VIH min = 3.15 V at Vcc = 4.5 V and 4.2 V at 6 V (≈ 3.5 V by interpolation at 5.0 V).
  `sources/sn74hc245.pdf`
- ESP32-S3: VOH min = 0.8 × VDD = 2.64 V (high-impedance load, VDD = 3.3 V). Typical VOH ≈ 3.3 V into a CMOS
  input. `sources/esp32-s3-wroom-2_datasheet_en.pdf`, table 6-3
- A 3.3 V signal driving an HC245 powered at 5 V is therefore **outside the guarantee**: the margin is negative in the worst case, and
  it shrinks further if `USB_5V` rises (a PC supply at 5.2 V raises the threshold). In practice HC parts switch
  around 2.5–2.7 V at 5 V and the solution is very widespread, but a 74HCT245 would have been the right choice. To test at the
  target clock frequency (20 MHz by default). [deduction]
- Number of HUB75 connectors: **1** (J1). Chaining goes from panel to panel with 16-pin ribbon cables. [official]

## 4. Power

**Verified (schematic):**
- **H1 "Type-c"** (USB-C 16P, data + power): CC1/CC2 with 5.1 kΩ to GND (5 V sink), TVS1 LTVS16H5.0ET5G on
  VBUS. VBUS goes through an **ideal diode** = P-MOSFET **AO4407A** (M1) driven by 2 × MMBT3906 (Q1/Q2, R5 100 kΩ,
  R6 470 kΩ) to `USB_5V`. A 5 V present on `USB_5V` therefore does not flow back to the PC. [official] + interpretation of the
  circuit [deduction] `sources/derived/schematic-crop-usb-c-ideal-diode.png`
- **H4 "POWER"** (USB-C 16P, power only, D+/D− not wired): CC with 5.1 kΩ, TVS2, **VBUS tied directly to
  `USB_5V`** (no diode). [official] `sources/derived/schematic-crop-power-usb-c-rtc.png`
- **"Screen_Power"**: H2 = M3 SMD nut tied to `USB_5V`, H3 = M3 SMD nut tied to GND; this is the "5V power output
  for LED matrix panels" of the product page (bag of screws supplied). The user guide's kit lists a
  "VH4 2PIN wire" (≈ 500 mm), probably from these terminals to the panel's VH4 connector. [official] These
  nuts are very probably the two bottom mounting holes (see "Dimensions and mounting"). [deduction]
  `sources/derived/schematic-crop-buck-screen-power.png`
- **3.3 V**: **MP1605GTF-Z** buck (U4) from `USB_5V`, L1 = 1 µH 3.5 A, R16 200 kΩ / R17 44.2 kΩ. TVS
  protection UDD32C03L01 (D6) on the 3V3. [official]
- **1.8 V**: LDO RT9193-18GB (U3), only for the 1.8 V side of the I2C level shifter. [official]
- **No fuse or polyfuse** in the schematic. [official]
- No screw, XH or VH connector on the board: the only power inputs are the two USB-C (and the
  M3 nuts if 5 V is injected there, which Waveshare does not document). [official] + [deduction]
- Product page: "Power Voltage 5V", "Maximum Current Rating 10A", "Dual power supply ports design, supporting
  stable operation of up to six 64 × 64 RGB Matrix panels". User guide: 27 W USB-C charger supplied in the
  kit, and "If the power supply is insufficient, you can use a dual-port USB Type-C charger". [official]

**What "10A" means: not stated.** Interpretation [deduction]: maximum current on the `USB_5V` path →
M3 nuts → panels when both USB-C ports supply power in parallel. A USB-C port at 5 V delivers at most 3 A in practice,
i.e. about 6 A for both ports; the "10A" rather corresponds to the current rating of the traces and terminals
than to what the ports can deliver.

**For the project (deduction):** 6 64x32 P2.5 panels can draw well over 10 A at full white (≈ 2 to 4 A
per panel depending on the model): **do not route the panels' current through the board**. Power the panels
directly from the 5 V Molex rail, power the board through USB-C H1, and tie the grounds together (GND terminal H3 or GND of
the ribbon cable). If the board is to be powered from the PC supply's rail, the only input without a diode is `USB_5V` (nut H2
or USB-C H4): in that case plug nothing into H4, otherwise the PC rail would push current back into the charger; H1 stays
protected by the ideal diode.

## 5. Free GPIO, buttons, USB

- **U8 expansion connector** (4 pins): 1 = IO45, 2 = IO46, 3 = 3V3, 4 = GND. Type not marked in the schematic; the product
  page ships an "SH1.0 4pin cable". [official]
  `sources/derived/schematic-crop-buttons-gpio-header.png`
- IO45 and IO46 are boot configuration pins, with a weak internal pull-down (default value
  0). IO45 has no effect here (VDD_SPI set by eFuse). IO46 together with GPIO0 selects the boot mode:
  GPIO0 = 1 → normal boot from flash, **whatever IO46 is**; GPIO0 = 0 and IO46 = 0 → download
  mode. Table 4-3 of the WROOM-2 datasheet: the combination GPIO0 = 0, IO46 = 1 is not listed. IO46 also controls
  the printing of ROM messages. Consequence: a pull-up on IO46 (I2C pull-up resistor,
  idle TX line of a UART module) leaves normal boot and OTA intact, but prevents entering download
  mode with the BOOT button. [official] `sources/esp32-s3-wroom-2_datasheet_en.pdf` §4.1 + [deduction]
- The ESP32-S3 routes its peripherals (I2C, UART…) to any pin through its GPIO matrix: U8 can carry
  an I2C bus or a UART of its own. Pin order is the reverse of Qwiic / STEMMA QT (1 = GND, 2 = 3V3, 3 = SDA, 4 = SCL):
  a Qwiic cable plugged in as is would put ground on IO45. [deduction] U8 only supplies 3.3 V.
- **Buttons**: Key1 = RESET (EN, 10 kΩ + 1 µF), Key2 = BOOT (GPIO0, 10 kΩ pull-up). BOOT can be used as a
  button ("BOOT supports custom functions"; `BSP_BUTTON_MAIN_IO = GPIO_NUM_0` in `config.h`). [official]
- **USB**: native USB (GPIO19 = D−, GPIO20 = D+) on H1 through 0 Ω resistors; no USB-UART converter.
  [official]
- **UART0 not available**: GPIO43 (TXD0) = I2S_SCLK and GPIO44 (RXD0) = SD_MOSI/CMD. Logs therefore go through
  USB-Serial-JTAG (ESPHome: `logger: hardware_uart: USB_SERIAL_JTAG`, to be confirmed). [official] schematic +
  [deduction]. The wiki mentions reserved "USB, UART, I2C, GPIO" interfaces, but apart from U8 no UART
  or I2C connector appears in the schematic.
- Other GPIO in use (schematic + `config.h`): I2S MCLK=12, SCLK=43, LRCK=38, DSDIN=21, ASDOUT=39, PA_CTRL=11;
  RTC_INT=10; IMU_INT=13; TF card CLK=1, CMD/MOSI=44, D0/MISO=17, CS/D3=14; I2C SDA=47, SCL=48 (1.8 V).
  **Nothing else free.** [official]

## 6. Supported panels and HUB75 driver of the examples

- Product page: resolutions 64×64, 64×32, 80×40, 96×48; "Maximum Resolution (Cascaded) 6 × 64 × 64". Scan types
  not stated. [official]
- WLED wiki: example setting for a **P2.5 64×32** panel ("HUB75 (Half Scan)", 64×32). [official]
- **ESP-IDF examples** (IDF v5.5.2): the BSP uses the **`esphome/esp-hub75` ^0.3.5** component (`idf_component.yml`),
  the same driver as the ESPHome `hub75` platform. Documented settings (user guide + `sdkconfig.defaults`):
  64×64 panel, `LAYOUT_ROWS=2`, `LAYOUT_COLS=1`, `TOP_LEFT_DOWN_ZIGZAG`, "Standard" scan, "Generic" driver,
  8 bits, **20 MHz**, minimum refresh 60 Hz, brightness 128. LVGL buffers: allocated in internal RAM then
  fall back to PSRAM. No explicit PSRAM setting in `sdkconfig.defaults`. [official]
- **Arduino examples** (arduino-esp32 v3.3.7): **ESP32-HUB75-MatrixPanel-I2S-DMA** library (local copy),
  example 01 for a 64×32 panel, chain of 1, `driver = FM6126A`, `clkphase = false`. [official]
- WLED: build `ESP32-S3_Waveshare_HUB75`, `memory_type: opi_opi`, ESP32-HUB75-MatrixPanel-DMA library 3.0.14,
  `S3_LCD_DIV_NUM=20`. **WLED limits the chain to 4 panels** (`min(chainLength, 4U)`), so no 6 panels in a single
  chain with WLED. [third party]

## Dimensions and mounting

Source: official 2D drawing `sources/ESP32-S3-RGB-Matrix-2D.pdf` (front, side and back views). The written dimensions
are [official]; the positions measured to scale on the drawing (≈ 23.6 px/mm at 600 dpi, ± 0.3 mm) are
[deduction].

- **Outline**: 50.01 × 42 mm, R2 corners. Notch of about 1.4 × 5 mm in the top right corner, next to the
  module's antenna which reaches the top edge. [official] dimensions + [deduction] notch
- **Thicknesses**: 1.6 mm PCB; front-side components up to 5.6 mm (USB-C, TF card, connectors); on the back, the
  HUB75 header J1 protrudes **8.5 mm**. [official]
- **Mounting**: **2 "2xM2.5" holes** in the two bottom corners, **42.54 mm spacing**, centres about 3.7 mm from the
  side edges and 3.5 mm from the bottom edge. Annular pads about 5.4 mm in diameter, drill about 2.8 mm.
  No other mounting hole. [official] spacing and thread + [deduction] positions and diameters
- **These two holes are very probably the panels' 5 V output terminals**: the schematic has only two mechanical
  items, H2 and H3, "贴片螺母" (SMD nuts) tied to `USB_5V` and to GND ("Screen_Power" block). The drawing
  has no other terminal. So **one mounting hole is at +5 V potential**: do not screw the board onto metal
  standoffs connected to each other or to a chassis. [deduction, high probability, to check with an
  ohmmeter on receipt]
- Thread: the drawing says M2.5, the schematic describes the nuts as "M3*5.5*2.5+M3.6*1.5", and the image of the
  screw bag on the product page is named "M3×5". To check on receipt. [official, contradictory]
- **Product photos** (2026-11-29, `sources/ESP32-S3-RGB-Matrix-photo-*.jpg`): both holes carry **SMD nuts
  on the front side**, raised (≈ Ø 5.5 × 2.5 mm), silkscreened **5V** and **GND**. This agrees with the schematic ("M3*5.5*2.5",
  Ø 3.6 × 1.5 shoulder in the PCB) and the "M3×5" bag: **M3** thread very likely, the "M2.5" on the drawing
  would be wrong. The tallest front-side component (5.6 mm) is the **SPK** connector (white 2-pin JST PH, bottom
  edge); other parts: 4-pin SH1.0 **GPIO** connector (GND, 3V3, IO46, IO45), 2-pin SH1.0 **RTC** connector
  (top), **BOOT** and **RESET** buttons, **MIC1** / **MIC2** microphones, TF card, 2 USB-C (**POWER** at the top,
  **USB** at the bottom). The antenna of the ESP32-S3-WROOM-2 module (black) overhangs the PCB in the top right corner: the PCB
  is cut out there by about 5 mm and it is the antenna that sets the 42 mm dimension. On the back: J1, two 74HC245 in TSSOP,
  QFN chips, nothing taller than about 2 mm apart from J1. [official] photos + [deduction] dimensions measured to
  scale (≈ 8.9 px/mm on the dimensioned photo)
- **Fusion model**: `controller_waveshare_ESP32-S3-RGB-Matrix` in the Fusion
  folder `megazillo/models/` (2026-11-29), envelope model made from the 2D drawing and the photos: PCB with the drawing's
  outline, cutout under the antenna, SMD nuts, component envelopes (typical heights where the drawing gives
  none), J1 on the back, 2 mm zone for the back-side SMD parts, `hub75_j1` joint origin on the mating face
  of J1. To be adjusted to the received board.
- **Connector positions** (front view, top edge up):
  - 2 × USB-C on the **left edge**, centres about 9.8 mm and 22.5 mm from the top edge. Which one is H1 (data) and
    which one is H4 (POWER): not stated on the drawing (see the silkscreen or the photos). [deduction]
  - Through-hole 2×8 grid at 2.54 mm pitch for J1 (HUB75), axes about 16.4 and 18.9 mm from the left edge, from 1.6 to
    19.4 mm from the top edge; the female header is soldered **on the back**, the board plugs directly onto the panel's HUB75
    input (or via a 16-pin ribbon cable). [deduction]
  - RESET and BOOT buttons on the top edge, between J1 and the module. ESP32-S3-WROOM-2 module at the top right, antenna
    towards the top edge. [deduction]
  - TF card in the middle of the bottom edge; at the bottom right, a 2-pin connector at 2.0 mm pitch (speaker, PH2.0
    according to the schematic) and a small 4-pin connector (U8, SH1.0, GPIO45/46). [deduction]

## 7. ESPHome, WLED, price and availability

- **ESPHome**: no `board:` preset for this board (presets present in
  `esphome/components/hub75/boards/`: adafruit, apollo, huidu, trinity; `dev` branch as of 2026-11-25). No
  community configuration found. Pins are declared by hand. [third party]
- **WLED**: officially supported (web installer, "Advanced" mode, "HUB75 Matrix", layout
  "Waveshare ESP32-S3-RGB-Matrix"). [official] wiki + [third party] WLED repository
- **Price**: Waveshare 24.99 USD (SKU 34422); Electrokit (Sweden) 399 SEK incl. VAT, out of stock at the time of the research.
  No Amazon EU or AliExpress offer found during the first search (AliExpress: see below). [official] / [third party]
- **Buying from France (checked on 2026-11-29)**: the Waveshare site (21.53 €) only offers express shipping
  (DHL / FedEx / UPS, about 38 € shipping), although its shipping page announces E-packet for France. On
  AliExpress, resellers with the official Waveshare photos: "Shenzhen Gintech Electronic Trade"
  (https://fr.aliexpress.com/item/1005012768509036.html, 24.79 € + 5.69 € shipping, 97.6 % positive feedback, 17 reviews
  at 5.0 including one that confirms the 16 MB of PSRAM) and "IClemon" (https://fr.aliexpress.com/item/1005012187346495.html,
  24.99 € + 3.29 €, 95.6 %, 10 reviews at 4.9). No known clone of this board; on receipt, check the Waveshare
  silkscreen and the `ESP32-S3-WROOM-2-N32R16V` module.

Project ESPHome configuration: `projects/megazillo/esphome/devices/megazillo-waveshare.yaml` in the
`zilloscope-sdk` base (validated by `esphome config`
and compiled under ESPHome 2026.11.1 on 2026-11-26, not flashed yet). Board-specific settings:

- **Octal flash**: `esp32: flash_mode: opi`, which enables `CONFIG_ESPTOOLPY_OCT_FLASH` (seen in the generated sdkconfig).
  Without it, ESPHome leaves the IDF default flash mode (DIO). WLED also declares `memory_type: opi_opi` for
  this board. [third party] ESPHome code `esp32/__init__.py` + WLED; consequence of omitting it at boot not verified
- `flash_size: 16MB` out of the 32 MB: beyond that, OTA requires experimental IDF features. [third party] ESPHome
- `psram: mode: octal, speed: 80MHz` (the IDF defaults to 40 MHz on S3). [third party] esp-hub75 0.4.0 docs, `MENUCONFIG.md`
- Strapping: only GPIO3 (C) triggers ESPHome's warning; GPIO2 (OE) is not a boot pin on the
  ESP32-S3. [third party] ESPHome

## Unverified points / to confirm

1. **Exact meaning of "10A"** and current rating of the M3 nuts and the `USB_5V` traces: not stated by Waveshare.
2. **3.3 V → SN74HC245 at 5 V margin**: out of spec in the worst case; to validate on the bench with the real supply (actual
   `USB_5V` voltage) and the chosen clock. Lower `clock_speed` if artefacts appear.
3. **Pin 8 (E) of the chosen 64x32 panels**: GND, NC or E? To check on the panel (continuity pin 8 ↔ pin
   4/16) before first power-up. Also check what esp-hub75 does with `e_pin` on a 32-row panel.
4. **Octal flash mode under ESPHome** (how to declare the OPI flash of a WROOM-2): to validate with `esphome config` /
   `compile`. WLED uses `memory_type: opi_opi`.
5. **U8 connector type** (4-pin SH1.0 according to the supplied cable, not written in the schematic).
6. **Mechanical compatibility of J1** (female header) with the input connector of the chosen panels (Waveshare
   also provides a 16-pin ribbon cable in its kit).
7. **Operating temperature**: product page −40 to +85 °C, module −40 to 65 °C (without PSRAM ECC).
8. Price and stock in Europe (Amazon, AliExpress, EU Waveshare resellers): nothing found.
9. **Mounting holes = panels' 5 V / GND terminals?** (H2/H3) and actual thread (M2.5 on the drawing, M3 in the
   nuts' designation): to check with an ohmmeter and a gauge on receipt.
10. The repository's `hardware/` folder only contains the schematic and the 2D drawing: no bill of materials (BOM), no
    3D model or DXF published. Search of 2026-11-29: nothing either on Waveshare's "Resources" page, nor
    on GrabCAD, Printables or MakerWorld; the community project NickoScope/waveshare-rgb-matrix-p2-64x64
    represents the board as a plain box (`enclosure/cad/mockups.step.py`). The Fusion model will be made from the
    2D drawing ("Envelope" section).

## Sources

- Official schematic: [ESP32-S3-RGB-Matrix-Schematics.pdf](https://github.com/waveshareteam/ESP32-S3-RGB-Matrix/blob/main/hardware/schematics/ESP32-S3-RGB-Matrix-Schematics.pdf)
- 2D drawing: [ESP32-S3-RGB-Matrix-2D.pdf](https://github.com/waveshareteam/ESP32-S3-RGB-Matrix/blob/main/hardware/dimensions/ESP32-S3-RGB-Matrix-2D.pdf)
- Waveshare example repository: [waveshareteam/ESP32-S3-RGB-Matrix](https://github.com/waveshareteam/ESP32-S3-RGB-Matrix)
  - [sdkconfig.defaults (ESP-IDF)](https://github.com/waveshareteam/ESP32-S3-RGB-Matrix/blob/main/example/idf_v5.5.2/sdkconfig.defaults)
  - [hub75_bridge.cpp](https://github.com/waveshareteam/ESP32-S3-RGB-Matrix/blob/main/example/idf_v5.5.2/components/bsp/esp32_s3_matrix/hub75_bridge.cpp)
  - [config.h (BSP pins)](https://github.com/waveshareteam/ESP32-S3-RGB-Matrix/blob/main/example/idf_v5.5.2/components/bsp/esp32_s3_matrix/include/bsp/config.h)
  - [idf_component.yml](https://github.com/waveshareteam/ESP32-S3-RGB-Matrix/blob/main/example/idf_v5.5.2/components/bsp/esp32_s3_matrix/idf_component.yml)
  - [esp32s3-default-pins.hpp (Arduino)](https://github.com/waveshareteam/ESP32-S3-RGB-Matrix/blob/main/example/arduino_v3.3.7/01_SimpleTestShapes/platforms/esp32s3/esp32s3-default-pins.hpp)
  - [01_SimpleTestShapes.ino](https://github.com/waveshareteam/ESP32-S3-RGB-Matrix/blob/main/example/arduino_v3.3.7/01_SimpleTestShapes/01_SimpleTestShapes.ino)
- Product page: [waveshare.com/esp32-s3-rgb-matrix.htm](https://www.waveshare.com/esp32-s3-rgb-matrix.htm)
- Wiki: [docs.waveshare.com/ESP32-S3-RGB-Matrix](https://docs.waveshare.com/ESP32-S3-RGB-Matrix),
  [Instructions-For-Use](https://docs.waveshare.com/ESP32-S3-RGB-Matrix/Instructions-For-Use),
  [WLED](https://docs.waveshare.com/ESP32-S3-RGB-Matrix/WLED),
  [FAQ](https://docs.waveshare.com/ESP32-S3-RGB-Matrix/FAQ),
  [Resources-And-Documents](https://docs.waveshare.com/ESP32-S3-RGB-Matrix/Resources-And-Documents),
  [LED Matrix tutorial (pin table)](https://docs.waveshare.com/ESP32-Peripheral-Tutorials/Display/LED-Matrix)
- Module datasheet: [ESP32-S3-WROOM-2 v1.7 (Espressif)](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-2_datasheet_en.pdf)
- Buffer datasheet: [SN74HC245 (TI)](https://www.ti.com/lit/ds/symlink/sn74hc245.pdf)
- WLED (commit 57d6788): [platformio.ini](https://github.com/wled/WLED/blob/57d6788a8e41a05ce16cb85cac031b97e212631d/platformio.ini),
  [wled00/bus_manager.cpp](https://github.com/wled/WLED/blob/57d6788a8e41a05ce16cb85cac031b97e212631d/wled00/bus_manager.cpp)
- Upstream Arduino library: [esp32s3-default-pins.hpp (ESP32-HUB75-MatrixPanel-DMA)](https://github.com/mrfaptastic/ESP32-HUB75-MatrixPanel-DMA/blob/master/src/platforms/esp32s3/esp32s3-default-pins.hpp)
- ESPHome: [hub75 documentation](https://esphome.io/components/display/hub75/),
  [board presets (dev)](https://github.com/esphome/esphome/tree/dev/esphome/components/hub75/boards)
- Reseller: [Electrokit](https://www.electrokit.com/en/esp32-s3-driver-board-for-64x64px-rgb-led-matrixes)
  (price taken from a search result, page not opened)

## Board received, plugged onto a MuenLed panel (2026-12-09)

Photo: `docs/hardware/panel-p2.5-64x32/sources/muenled-received-back-controller.png`. Plugged onto the HUB75 input,
the board covers the left quarter of the panel's back (seen from the back) down to the bottom row of inserts: its GND nut (H3)
lands almost on the panel's bottom middle insert (x ≈ 67), which can no longer take a screw. The two USB-C
face the panel's short side (towards the right flank of the display seen from the front). **Unusable with the board plugged in** (observed
by the user on 2026-12-09): no room to plug a USB-C connector between the socket and the rim of the panel's
frame. First flash and USB troubleshooting: board removed from the panel; OTA afterwards. Powering the board in
the enclosure: through its H2 / H3 nuts, as planned. Protrusion on the back of the panel: **3 to
4 mm** beyond the flat back (ruler, 2026-12-09); the board rests on the back of the panel, **slightly raised by the rim** of the plastic frame,
without hindering the connector (close-up: `docs/hardware/panel-p2.5-64x32/sources/muenled-received-back-controller-closeup.png`;
its bottom edge is level with the bottom row of inserts, the GND nut covers part of the middle insert).
The panel's power plug, once connected, protrudes further (see the panel sheet).
