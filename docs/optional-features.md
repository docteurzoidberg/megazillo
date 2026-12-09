# Optional features: study

**English** | [Français](fr/optional-features.md)

Status on 2026-11-25: **study, nothing is coded or ordered.** This document gathers the features that could be
added to Megazillo as options, what the hardware allows, and the choices already made with the user. An optional
feature is an optional block of the YAML: absent, it is not compiled; present, the simulator reads it in
the same YAML and imitates it (like the E1.31 light).

## 1. What the controller allows

### Waveshare ESP32-S3-RGB-Matrix (chosen controller)

Sheet: `docs/hardware/waveshare-esp32-s3-rgb-matrix/specs.md`.

- **On-board components**, reachable by the firmware without plugging anything in: microphone (ES7210), speaker output
  (ES8311 + PH2.0 connector), temperature and humidity (SHTC3), accelerometer (QMI8658), battery-backed clock
  (PCF85063), microSD card. The board's I2C bus (IO47/48) is not brought out on any connector. [official] schematic
- **Only free pins brought out: connector U8** (1 = IO45, 2 = IO46, 3 = 3V3, 4 = GND, SH1.0 according to the supplied
  ribbon cable). The ESP32-S3 routes I2C or UART to any pin: U8 can carry **an I2C bus of our own** (or a
  UART), hence several I2C modules. [official] + [deduction]
- **Limits of U8**:
  - IO46 is a strapping pin: an I2C pull-up resistor (or the TX line of a UART module) pulls IO46
    high. Normal boot and OTA remain intact, but download mode can no longer be entered with
    the BOOT button (WROOM-2 datasheet, §4.1). [official] + [deduction]
  - 3.3 V only.
  - Pin order reversed compared to Qwiic / STEMMA QT: a Qwiic cable plugged in as is would put ground on
    IO45. [deduction]
- **Board power**: in addition to the two USB-C ports, the M3 nuts H2 (+5 V) and H3 (GND), given by Waveshare
  as an output to the panels, are connected directly to the board's 5 V and can be used as an input (not documented
  by Waveshare). Small fuse on the branch, nothing on USB-C H4 in that case, panel current off the board.
  Details: sheet, §4. [official] schematic + [deduction]

### I2C → UART bridge (should a UART module have to go on U8)

ESPHome supports the WeiKai bridges (`wk2132_i2c`, etc.): they create UARTs that the radar components accept through
`uart_id` (test YAML validated by `esphome config`). **Defect found in the code** (`weikai.cpp`, 2026.10.1 and
2026.11.1): the fractional part of the divider is always 0. With the usual 14.7456 MHz crystal, only the
baud rates that divide 921,600 exactly work (115,200 yes; 256,000, the LD2410's default rate, becomes
307,200). Not applicable with the choice below (sensors outside the enclosure).

## 2. Chosen architecture: sensors on a secondary ESP

The optional sensors go **outside the enclosure, on a second ESP32** (C3, C6 or S3, to be chosen) with its own
ESPHome. It imposes nothing on the display controller (pins, render loop) and can work on its own.

**User's decision (2026-11-25), for the prototype**: a **separate sensor box**, apart from Megazillo's
enclosure, with **its own power supply**, placed **on the wall, at the centre of the desk** (the two seats are then
symmetrical on either side of the radar's axis). Integrating it later into Megazillo's enclosure remains a
possible evolution, **outside the current prototype**: see § 2.1.

```
                     ┌─────────────────────┐
  LD6004 radar  ────►│                     │── packet_transport ──► Megazillo
  (other sensors) ──►│    secondary ESP    │   (UDP or ESP-NOW,     (animations)
                     │   (ESPHome + API)   │    a few ms)
                     │                     │── native API ────────► Home Assistant
                     └─────────────────────┘                        (automations)
```

- **To Megazillo: `packet_transport`** (present in ESPHome 2026.10, `udp` and `espnow` transports, encryption
  possible). A device shares its sensors with another one through it; a send goes out on each new value. Latency of
  a few milliseconds, without going through HA.
- **To HA: the secondary ESP's native API**, like any ESPHome device. All its entities (presence, zones,
  number of people, brightness…) remain available for automations.
- **Entity by entity**: the X/Y positions (20 per second) are set to `internal: true`, sent only to
  Megazillo, so as not to fill HA's history. Presence, zones and people count go to HA.
- **Possible fallback through HA** (sensors imported into Megazillo with `homeassistant`): it works, but with 150 to
  300 ms of irregular delay and dozens of writes per second into the history. [estimate]


### 2.1 Future integration into Megazillo's enclosure (evolution, not for the prototype)

What to keep in mind so as not to close the door, without changing anything in the prototype:

- **Keep the sensor independent of the display controller**: even integrated, it would remain a secondary ESP
  in the enclosure (same firmware, same `packet_transport`), simply powered by the enclosure's 5 V distribution
  with its dedicated 3.3 V regulator. Megazillo would see no difference. Another option: radar directly
  on the Waveshare's U8 over UART (115,200 baud, no bridge), at the cost of U8's limits (§ 1) and of the I2C bus.
- **Radar's view**: never behind the panels. A window in the frame would be needed (or an
  area of the acrylic outside the panels). The attenuation of the smoked acrylic at 60 GHz is to be measured. [to check]
- **Position**: integrated, the radar would be at the height and plumb with the display, no longer necessarily at the centre of the
  desk: the zones and the calibration would have to be redone.
- **Noise**: the HUB75 scan right next to the radar is to be tried before integrating.

## 3. Presence and position: HLK-LD6004 radar (choice)

### The need

Know whether the user and/or his wife are **sitting at the desk**, even motionless, and know when they have left;
give their position to the display's animations. The desk is against the display's wall; the sensor will be on
that wall, above the PC screens, **1 to 2 m** from the people, seated side by side (60 to 80 cm apart). A single
radar if possible.

### Choice: a single LD6004 (60 GHz)

According to the ESPHome docs (`ld6004.mdx`, esphome.io repository) [official]:

| Need | LD6004 |
|---|---|
| Motionless presence | "detects moving people up to about 6 m straight ahead, and motionless people at a shorter distance" (distance not quantified). `sensitivity`: `medium` or `high` (`low` only detects motion). |
| Leaving | `hold_delay` (0 to 65,535 s); exclusion zones for fans, curtains, air conditioning; `auto_interference` button. |
| Seat by seat | 4 detection areas, each with its own presence sensor (`detection_area_0` to `_3`). |
| Positions | up to 3 people in X/Y/Z, one frame every 50 ms (`output_interval`). Accuracy ≈ 0.4 m. |
| Link | UART at a mandatory 115,200 baud, 3.3 V logic. |

**Planned configuration**: `installation_mode: side`, sensor box on the wall at the centre of the desk, above the
screens, slightly tilted towards the upper bodies;
**zone 0 = left seat, zone 1 = right seat**; exclusion zones learned with the room empty; `z_min` / `z_max` to
ignore the floor and the desk top.

```
                         wall
 ════════════════════════════════════════════════════
      [ Megazillo ]     ▼ sensor box, at the centre of the desk
        [ screen ]        (LD6004 above the screens, tilted downwards)
 ┌──────────────────────────────────────────────────┐
 │                       desk                       │
 └──────────────────────────────────────────────────┘
      ┌────────────────┐        ┌────────────────┐
      │ zone 0         │        │ zone 1         │   ▲
      │ left seat      │        │ right seat     │   │ 1 to 2 m
      └────────────────┘        └────────────────┘   ▼
```

Zones are preferred to target tracking for presence: the docs warn that two people close together can
merge into one target, and that a target number can change or be reused. The X/Y remain useful for animations
(who is on the left, someone stands up, comes closer).

**Known limits** [official] ESPHome docs:

- accuracy ≈ 0.4 m (almost the width of the display, 48 cm): the animations react to the seat in the room,
  not to a gesture in front of the screen;
- power supply 3.1 to 3.5 V with **1 A available**, ripple ≤ 50 mV, switching ≥ 2 MHz if there is any;
  135 mA on average, 600 mA peak: dedicated regulator;
- 35 × 7 mm module, pins at 1.27 mm pitch; BOOT1 must be low at boot;
- component **introduced in ESPHome 2026.11**: local ESPHome moved to 2026.11.1 on 2026-11-26; no usage feedback
  yet;
- a radar does not know **who** is sitting: convention ("the left one is me") or cross-checking in HA (PC
  session, phone over BLE), to be decided;
- 60 GHz goes through neither screen nor metal: a clear view of the upper bodies is mandatory.

**Test before adoption**: test bench and protocol in `docs/presence-radar-test.md` (development ESP +
LD6004, four checks: motionless alone for 5 min, two side by side, time before "absent", false presences with the PC
on).

### Fallback: LD2410 for presence, LD6004 for positions

If the test shows that the LD6004's motionless presence does not hold at 1-2 m: add a classic **LD2410** on the
same secondary ESP. It distinguishes motion and stillness, is tuned in 0.75 m gates (motion and
stillness thresholds, engineering mode) and it is the most proven. The final presence becomes a combined sensor
`LD2410 present OR LD6004 zone present`, with a delay before "absent". The LD6004 is then only used for positions.
The rest of the architecture does not change. To check then: mutual interference between a 24 GHz radar and a 60 GHz one
(a priori low, different bands) [deduction].

### Radars examined and rejected

| Radar | Why not |
|---|---|
| LD2410 alone | very good presence but no position: no animations |
| LD2410S (ESPHome 2026.11) | presence and distance only, reduced settings |
| LD2450 | 3 proven X/Y targets, but often loses a motionless person: a second radar would be needed |
| LD2460 (ESPHome 2026.11) | up to 5 X/Y targets, but no presence sensor in ESPHome |

## 4. Animations that react to people

- **"Targets" input** in the common logic: positions received through `packet_transport`, converted into columns of
  the display (calibration: position and angle of the radar relative to the display).
- **Effects**: to be imagined (eyes that follow, fleeing particles, spotlight…). Positions arrive at 20 Hz with
  0.4 m accuracy: the effect smooths or anticipates between two measurements.
- **Mirror**: the HA card and the page recompute the device's frames from its state. To stay pixel-exact,
  Megazillo republishes the positions **it used**, with the step number (sensor of the
  `motion_state` kind, 5 to 10 per second, excluded from the history), and the card replays them (it already displays with a 500 ms
  delay). Otherwise, accept an approximate mirror for these effects, as for the stream mode.
- **Simulator**: fictitious person (mouse in front of the simulated display, or replayed scenario).

## 5. Other candidate features (not decided)

| Feature | Hardware | Remarks |
|---|---|---|
| Automatic brightness | I2C light sensor (VEML7700, BH1750…) | rather on the secondary ESP (clear view, not behind the smoked acrylic); also useful to HA |
| Sound-reactive effects | Waveshare's ES7210 microphone | cost of the computation (FFT) alongside rendering |
| Notification sounds, chime, voice | ES8311 + speaker (PH2.0) | room for the speaker in the enclosure |
| Thermal limiter | Waveshare's SHTC3 | measures the enclosure heated by the LEDs, not the room |
| Time without HA or Wi-Fi | PCF85063 | |
| Images and GIFs on the device | microSD | |
| Controlled fan | PWM (on U8 or via a PCA9685 over I2C) | depends on the ventilation to be validated |
| Buttons, encoder | I2C I/O expander (MCP23017…) on U8, or secondary ESP | |
| Page carousel, scrolling text, night mode, image sent from HA, small original games | software only | |

## 6. Next steps

1. LD6004 test bench (`docs/presence-radar-test.md`), decision LD6004 alone or fallback.
2. ESPHome update to ≥ 2026.11 (user's agreement).
3. Separate sensor box (decided): secondary ESP board, power supply, printed box, mounting at the centre of the
   desk above the screens.
4. Choice of the other features from section 5.
5. Firmware: "targets" input, `packet_transport`, republishing for the mirror, effects.
6. Later, as an evolution: possible integration into Megazillo's enclosure (§ 2.1).
