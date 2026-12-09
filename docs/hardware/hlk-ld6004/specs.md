# Hi-Link HLK-LD6004 (60 GHz 3D presence radar) — datasheet

**English** | [Français](../../fr/hardware/hlk-ld6004/specs.md)

Research of 2026-11-25, for the test bench `docs/presence-radar-test.md`: a radar placed on the wall at the centre of the
desk, in its own enclosure with its own power supply, which must see one or two people seated side by side
at 1–2 m. ESPHome component `ld6004` (ESPHome ≥ 2026.11).

Confidence legend:
- **[official]**: Hi-Link datasheet (`HLK-LD6004-module-spec-V1.1-zh.pdf`, in Chinese, translated by me) or
  datasheet from the manufacturer of a component.
- **[ESPHome]**: documentation or source code of the ESPHome component `ld6004` (2026.11.1), which implements the Hi-Link
  serial protocol.
- **[third party]**: other source (blog, reseller).
- **[deduction]**: deduced by me from one or more sources, not written as such in these sources.

The cited files are in `sources/` (see `sources/README.md`); the useful pages of the datasheet are rendered as PNG
in `sources/derived/`.

## Summary table

| Item | Value | Confidence / source |
|---|---|---|
| Chip | ADT6101P: 57–64 GHz transceiver, 2T2R antenna in package (AIP), Cortex-M3, 1 MB of flash | [official] datasheet §1 |
| Frequency | 58–64 GHz (FMCW) | [official] datasheet §4.3 |
| Transmit power / antenna gain | 12 dBm typ. / 4 dBi typ. | [official] datasheet §4.3 |
| Beam width (−3 dB) | ±60° horizontally and vertically | [official] datasheet §2, §4.3 |
| Tracked targets | 3 people at most, X/Y/Z coordinates, speed (Doppler index) | [official] datasheet §2; [ESPHome] |
| Range in side mounting | 0 to 6 m; seated motionless person ≈ 4.5 m on axis, ≈ 3 m towards ±60° | [official] datasheet §4.1; “seated” values read on the graph p. 11 [deduction] |
| Distance accuracy | ≈ 0.4 m | [official] datasheet §4.1 |
| Recognition rate | 95 % typ. | [official] datasheet §4.1 |
| Mounting | ceiling (“top”) or wall (“side”), selected by command; recommended wall height 1.5–2 m | [official] datasheet §2, §6.4 and diagram p. 10 |
| Power supply | 3.1–3.5 V (3.3 V typ.), **source ≥ 1 A**, **ripple ≤ 50 mV**, switching converter ≥ 2 MHz | [official] datasheet §4.2, §6.1, §7 |
| Current | 135 mA typ. (2T2R permanent), 600 mA max.; low-power mode: 2.5 mA on average with nobody present | [official] datasheet §4.2, §6.2 5) 6) |
| Logic levels | 3.3 V | [official] datasheet §6.1 |
| Serial link | UART0, 115200 baud, 8 bits, no parity, 1 stop | [official] datasheet §6.1; [ESPHome] (fixed values) |
| OUT output (P20) | high level when someone is in a detection zone (default), configurable | [official] datasheet §5.2, §6.2 10) |
| Boot | **BOOT1 must be low** at boot; BOOT0 high (internal pull-up) = boot from the module's flash | [official] datasheet §5.4 |
| Dimensions | 35 × 7 mm, two rows of 5 pins at **1.27 mm pitch** at the ends | [official] datasheet §2, §5.1 (V1.1 “modification of the dimensions”) |
| Temperature | −20 to 85 °C (operating) | [official] datasheet §4.2 |
| Zones | 4 detection, 4 interference (masks), 4 dwell, retained when powered off | [official] datasheet §6.2; [ESPHome] |
| Radar firmware update | separate Hi-Link tool; ESPHome does not update the radar | [official] datasheet §6.3; [ESPHome] |

## 1. Pinout

**Datasheet V1.1 (drawing “模块引脚图”, p. 5, antenna side):**

```
 left row                 right row
   GND    o                  o  3V3
   SWCLK  o                  o  GND
   SWDIO  o   [AIP chip]     o  RX   (RX0, UART0)
   BOOT1  o                  o  TX   (TX0, UART0)
   3V3    o                  o  OUT  (P20, also UART2 TX)
```

- The reference schematic (§5.3) only wires the **right row**: 5-pin connector 3V3, GND, RX0, TX0, OUT.
  [official]
- §5.4: “BOOT1 and BOOT0 both have a pull-up to high level in the module. **Before the module boots,
  BOOT1 must be tied low.**” BOOT1 is on the left row; BOOT0 is not brought out. [official]
- SWCLK / SWDIO: debugging only. [official]

**Inconsistencies between sources, to be settled on the received module (silkscreen):**

- The ESPHome documentation numbers 10 pins: 1 = 3.3V, 2 = TX2 (OUT), 3 = RX0, 4 = TX0, **5 = RST** (active-low
  reset, internal pull-up), 6 = GND, 7 = 3.3V, 8 = SWCLK, 9 = SWDIO, 10 = GND, without BOOT1. It cites the user manual
  V1.0, not findable today. [ESPHome]
- Table §5.2 of datasheet V1.1 lists 9 pins without numbers, without RST or BOOT1, whereas the drawing shows BOOT1, and
  table §5.4 gives “BOOT1 = Pin8, BOOT0 = Pin12”, numbers that match neither of the two pinouts.
  [official]
- **Conclusion [deduction]**: the pinout changed between module versions (V1.1 of the datasheet says “modification of the
  dimensions”); we rely on the **silkscreen** of the received unit. Tying BOOT1 to GND cannot hurt (it is the
  required level) and avoids booting from the wrong device.

## 2. Frame and mounting

- Frame attached to the module, origin at the radar, in metres. Drawing “方向标识” (p. 11): **X** along the long side, **Z**
  along the short side, **Y** comes out of the antenna face into the room. [official]; same description on the ESPHome side:
  “mounted on the wall, long side horizontal: X left/right, Y depth, Z height”. [ESPHome]
- On this drawing, seen from the front (antenna side, SWD/BOOT1 row on the left, silkscreen readable), **X+ points to the left
  of the observer** and Z+ upwards. [deduction, reading of the drawing]: to check first during the test (a
  person on the left of the desk must read X > 0).
- The `installation_mode` setting (top / side) must match the mounting. [ESPHome]
- Default detection zone: 6 × 4 m (“Reset Detection Area” restores it). [official] §6.2 18)
- Outside the detection zones, the module still sees the targets (coordinates published), but OUT only goes
  high for a target in a detection zone; a target in an interference zone triggers nothing.
  [official] §6.2
- Global Z range: “the radar is the origin, so Z min = 0” (§6.2 20): the sentence obviously targets ceiling
  mounting; in wall mounting seated people are **below** the radar (Z < 0). [deduction] Read the value with
  **Get Z Range** before touching it.

## 3. Settings (Hi-Link tool, taken over by ESPHome)

| Setting | Effect | Source |
|---|---|---|
| Sensitivity `low` / `medium` / `high` | `low` only detects motion | [official] §6.2 13); [ESPHome] |
| Trigger speed `fast` / `medium` / `slow` | delay between detection and triggering: 0.5 / 1 / 5 s | [official] §6.2 14) |
| Hold time (`hold_delay`) | how long presence is held after detection, 0–65535 s | [official] §6.2 3); range [ESPHome] |
| Lifetime in dwell zone (`dwell_lifetime`) | counter = seconds × 20 (default 300 = 15 s). “Weak signal” zones (bed, glass partition): the target is kept as long as it still produces a few points. Independent of `hold_delay` | [official] §6.2 4); default [ESPHome] |
| Output interval (`output_interval`) | one frame every N frames of 50 ms (default 1 = 50 ms) | [official] §6.2 5); [ESPHome] |
| Working mode | normal, low power (1T1R with nobody, 2T2R after a movement), radar off with P20 high or low, high reflectivity (“room with a lot of metal”) | [official] §6.2 6)–9) |
| P20 mode | presence high (default) / low, constant high / low, 500 ms pulse high / low | [official] §6.2 10) |
| Automatic interference generation | installed, **empty room**, disturbance sources switched on: the module masks the spurious points | [official] §6.2 15) |
| “Person absent” reset | forces the absent state (useful when testing with a long hold time) | [official] §6.2 19) |

Zones and settings are retained when powered off (“掉电保存”). [official] §6.2

**On the ESPHome side** [ESPHome]: the X/Y/Z positions and the Doppler index are limited by default to 1 update per second
(`throttle_with_priority: 1s` + repeat after 1 s); giving your own `filters:` replaces these defaults. A
`target_N` slot stays with the same person as long as they are tracked without interruption; two people very close together
can merge into one target. The point cloud stream is heavy at 115200 baud.

## 4. Power supply: what to remember

- Hi-Link requirements (§7, repeated §6.1): “the module is very demanding on the power supply: 3.1–3.5 V, ripple
  ≤ 50 mV, current ≥ 1 A; with a switching power supply, frequency ≥ 2 MHz”. [official]
- **The 3V3 of a development board is not suitable** [deduction]: on the ESP32-S3-DevKitC-1 v1.1, the 3V3 comes
  from an SGM2212-3.3 (U2) [official, Espressif schematic] rated for **800 mA** [official, SG Micro datasheet], which already
  powers the ESP32-S3 (peaks of 355 mA in Wi-Fi 802.11b transmission, recommended supply ≥ 0.5 A [official, datasheet
  ESP32-S3-WROOM-2 v1.7, same chip, stored in `../waveshare-esp32-s3-rgb-matrix/sources/`]). 600 + 355 mA exceed
  800 mA, and the 1 A margin required by Hi-Link is not there.
- Regulator chosen for the bench: LDO **MCP1826S-3302** (Microchip, TO-220-3: 1 = VIN, 2 = GND/tab,
  3 = VOUT): 1 A, dropout 250 mV typ. / 400 mV max. at 1 A, stable with 1 µF ceramic at the output, PSRR 60 dB at 100 Hz.
  [official, datasheet DS22057B] An LDO has no switching frequency: the ≥ 2 MHz requirement does not apply to it.
  [deduction]
- AMS1117-3.3 rejected: guaranteed dropout 1.3 V max. at 0.8 A [official, AMS datasheet]; behind the 1N5819HW diode of the
  DevKitC (0.45 V at 1 A [official, Diodes datasheet]) and a USB 5 V at 4.75 V, ≈ 3.0 V remains, below the minimum of
  3.1 V. [deduction]

## 5. Radome (for the future enclosure)

[official] §8: material with low permittivity and low losses, smooth surface, uniform thickness. Thickness
T = N · c / (2 f √εr); distance antenna – inner face of the cover d = N · c / (2 f), i.e. **N × 2.5 mm** at 60 GHz.
Hi-Link table: polycarbonate εr 2.9, ABS 2.0–3.5, PEEK 3.2, PTFE 2, PMMA 2.6, glass 5.75, PE 2.3, PBT 2.9–4.0.
PLA and PETG are not listed: their εr (≈ 2.6–3.1 according to the literature, not sourced here) is to be checked before drawing
the cover. [deduction] For the test bench: nothing in front of the antenna face (an adhesive tape or a thin cover for
holding only).

## 6. Open points

- Exact pinout of the purchased unit (RST or BOOT1 on the left row): see the silkscreen.
- Official serial protocol: Hi-Link link returning 404 on 2026-11-25; only the ESPHome code is authoritative here.
- Default values of the module (hold time, sensitivity, speed, zones 1 to 3): to read back with the
  **Get …** buttons at first boot and to write down.
- Exact content of detection zones 1 to 3 after “Reset Detection Area”, and behaviour of a zero-size zone:
  not documented.
