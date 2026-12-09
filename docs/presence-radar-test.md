# HLK-LD6004 presence radar test bench

**English** | [Français](fr/presence-radar-test.md)

Goal: test the Hi-Link HLK-LD6004 60 GHz radar **on its own**, before designing it into anything, to find out
whether it reliably sees the user and/or his wife sitting at the desk, each in their own seat, including when still.

Decided framework:

- The radar will live in **its own enclosure**, with **its own power supply** and its own ESP32 ("sidecar"), outside
  the display enclosure, fixed to the wall **at the centre of the desk**, above the screens: the two seats are
  symmetrical, left and right of the radar axis, 1–2 m from it, 60–80 cm apart. Integration into the display
  enclosure remains possible later, outside the scope of this test.
- Two detection zones: **left seat = `detection_area_0`**, **right seat = `detection_area_1`** (left and right as seen
  by the seated people, facing the wall). Interference zones for fans, curtains, PCs; `hold_delay` for departure;
  sensitivity `medium` or `high` (`low` only sees movement).
- The X/Y positions will later drive the display's animations: here we only check their rate and their stability.

Radar sheet and sources: `hardware/hlk-ld6004/specs.md`. ESPHome configuration:
`../firmware/devices/radar-test.yaml` (standalone: it does not depend on the zilloscope core). **ESPHome ≥ 2026.11 required** (`ld6004` component introduced in 2026.11.0; the
YAML carries `min_version: 2026.11.0`). The local ESPHome has been on 2026.11.1 since 2026-11-26: `esphome config`
passes (fake secrets); the Home Assistant ESPHome add-on also works if it is on 2026.11.

## 1. Hardware to buy

| Part | Qty | Note |
|---|---|---|
| **Hi-Link HLK-LD6004** radar | 1 | The kit with cable and USB-serial adapter (CH340), if offered, also allows the Hi-Link PC tool; not essential |
| **ESP32-S3-DevKitC-1** board (v1.1, N8 or N16R8, either) | 1 | see § 2.1 |
| **MCP1826S-3302E/AB** LDO (Microchip, 3.3 V 1 A, TO-220-3 package) | 1 | see § 2.2; available from Mouser, Farnell, LCSC, AliExpress |
| 4.7 µF ceramic capacitor (≥ 10 V) | 1 | LDO input |
| 10 µF ceramic capacitor (≥ 6.3 V) | 1 | LDO output |
| 100 µF electrolytic capacitor (≥ 6.3 V) + 100 nF ceramic | 1 + 1 | as close as possible to the radar's 3V3/GND pins |
| Male headers **at 1.27 mm pitch**, 1 × 5 | 2 | or wires soldered directly, see § 3 |
| 1.27 mm pitch ribbon cable (10 conductors) or thin AWG 28–30 wire | 30 cm | radar ↔ board link |
| Perfboard (2.54 mm pitch), small | 1 | carries the LDO, the capacitors and the cable entry |
| **5 V ≥ 2 A** USB charger + USB-C data cable | 1 | the bench's own power supply; the cable is also used for the first flash |
| Female-female Dupont wires | ~8 | board ↔ DevKitC |
| Multimeter; oscilloscope if available | — | checking the 3.3 V and the ripple |

## 2. Choices and rationale

### 2.1 Board: ESP32-S3-DevKitC-1

- Same chip as the display controller (ESP32-S3): same ESP-IDF toolchain, already cached, and same know-how;
  Espressif reference board, documented (guide and schematic in `hardware/hlk-ld6004/sources/`), sold everywhere.
  Also suits the future sidecar (an ESP32-C3 or C6 would do as well: only a free UART is needed).
- Two USB ports: "USB" (native USB of the ESP32-S3, where the logs come out with
  `logger: hardware_uart: USB_SERIAL_JTAG`) and "UART" (USB-serial bridge, UART0). UART0 (GPIO43/44) stays free.
- Pins used (connector J1 of the v1.1 guide):

| Signal | GPIO | J1 pin | Why |
|---|---|---|---|
| ESP32 TX → radar RX0 | **GPIO17** | J1-10 | default U1TXD pin of UART1 [Espressif guide]; not strapping, not USB, not PSRAM |
| ESP32 RX ← radar TX0 | **GPIO18** | J1-11 | default U1RXD pin of UART1 |
| Radar OUT / P20 → ESP32 (optional) | **GPIO16** | J1-9 | next to the other two, free (XTAL_32K_N, no 32 kHz crystal on the board) |
| 5 V to the LDO | 5V | J1-21 | |
| Ground | G | J1-22 | |

  Pins avoided on the ESP32-S3: strapping GPIO0, 3, 45, 46; USB GPIO19/20; GPIO26–32 (flash); GPIO33–37
  (octal PSRAM of the R8 versions); GPIO38 (RGB LED of the v1.1).

### 2.2 Radar 3.3 V supply: dedicated MCP1826S LDO

Hi-Link requirements: 3.1–3.5 V, source **≥ 1 A**, ripple **≤ 50 mV**, switching ≥ 2 MHz if a DC-DC converter is used.

- **Not the DevKitC's 3V3**: its SGM2212 regulator delivers 800 mA and already powers the ESP32-S3 (peaks of 355 mA
  during Wi-Fi transmission); the radar can draw 600 mA. See `hardware/hlk-ld6004/specs.md` § 4.
- **LDO rather than DC-DC**: no switching, hence no added high-frequency ripple and no "≥ 2 MHz" constraint, and the
  charger's ripple is attenuated by the LDO's PSRR (60 dB at 100 Hz, less at high frequency, hence the output
  capacitors). At typical current, dissipation stays low: (4.6 − 3.3) V × 0.135 A ≈ 0.18 W;
  even 0.6 A continuous (≈ 0.8 W) is fine in TO-220 without a heatsink, with a temperature rise of a few tens of degrees
  (estimate).
- **MCP1826S rather than AMS1117**: the DevKitC's 5V goes through a 1N5819HW Schottky diode (0.32 V at 0.1 A, 0.45 V at
  1 A). With a low USB 5 V (4.75 V), ≈ 4.3 V remains at the regulator input. The MCP1826S's max. 0.4 V dropout
  leaves a regulated 3.3 V; the AMS1117's 1.3 V would drop to ≈ 3.0 V, below the radar's minimum.
- **Current budget on the 5 V**: ESP32-S3 ≈ 0.1 A on average, peaks 0.36 A; radar 0.135 A typ., 0.6 A max. Average
  ≈ 0.25–0.5 A, within the 1 A of the 1N5819HW diode (repetitive peak rating 1.5 A) and within a 2 A charger. On a PC
  USB 2.0 port (0.5 A) it works on average for the first flash and debugging, but long tests are done
  on the charger, like the future sidecar on its own power supply. [deduction from the datasheets cited in the sheet]
- **Checks before connecting the radar**: LDO output unloaded then loaded (a 33 Ω ½ W resistor ≈ 100 mA):
  3.25–3.35 V on the multimeter. With an oscilloscope (AC coupling, 20 MHz bandwidth limit, short ground), radar running:
  peak-to-peak ripple ≤ 50 mV. Without an oscilloscope, the ripple is not verified: note it in the results.

### 2.3 Connecting a 1.27 mm pitch module

The module is 35 × 7 mm with two rows of 5 pins at 1.27 mm pitch at the ends (datasheet V1.1). Either:

1. **Soldered wires** (the simplest): 1.27 mm ribbon cable or AWG 28–30 wires soldered directly onto the pads
   needed, the other end on the perfboard. Short power wires (≤ 15 cm); 3V3 and GND side by side.
2. **1.27 mm headers** soldered onto the module, then 1.27 mm ribbon cable with an IDC connector, or a
   1.27 → 2.54 mm adapter. Cleaner, removable, but more parts.

**Read the silkscreen of the received module before soldering**: the ESPHome documentation (manual V1.0) puts an RST on
pin 5 and no BOOT1, datasheet V1.1 puts BOOT1 on the left row (see the sheet, § 1).

- **BOOT1 → GND**: the datasheet requires BOOT1 low at boot (internal pull-up). Connect BOOT1 to
  the GND pin of the same row with a short wire (careful: BOOT1 is next to 3V3).
- SWCLK, SWDIO and the 3V3 of the left row: not wired (the Hi-Link reference schematic only uses the right
  row).
- **Common ground**: radar GND, LDO GND and DevKitC G on the same point of the board.
- **OUT (P20) → GPIO16**: optional but useful, it gives the module's presence verdict independently of the UART
  ("Radar OUT Pin" entity, high level = presence in a detection zone in `presence_high` mode).

### 2.4 Wiring diagram

```
 USB charger 5 V / 2 A
        |  USB-C cable
        v
 +-------------------------------+
 | ESP32-S3-DevKitC-1 v1.1       |                 perfboard
 |                               |
 |  5V     (J1-21) --------------+-----+------> 1 VIN  MCP1826S-3302 (TO-220)
 |                               |     = C1 4.7 µF        2 GND (tab)
 |  G      (J1-22) --------------+-----+------> 2 GND     3 VOUT --+-- C2 10 µF
 |                               |     |                           |
 |                               |     |        near the radar:    +-- C3 100 µF + C4 100 nF
 |                               |     |                           |
 |                               |     +---------------------------)--> GND  (right row)
 |                               |                                 +--> 3V3  (right row)
 |  GPIO17 U1TXD (J1-10) --------+-------------------------------------> RX   (right row)
 |  GPIO18 U1RXD (J1-11) <-------+-------------------------------------- TX   (right row)
 |  GPIO16       (J1-9)  <-------+-------------------------------------- OUT  (right row, optional)
 +-------------------------------+
                                       HLK-LD6004, left row:
                                         BOOT1 ---- GND (same row)
                                         SWCLK, SWDIO, 3V3: not wired
```

Commissioning order: LDO alone (voltage check), then radar, then DevKitC connected. Never connect the radar's
3V3 to the DevKitC's 3V3.

## 3. Temporary mounting

```
 Top view                                        Side view
                wall                              wall
 ===============[R]===============               |
      screen(s)      screen(s)                   [R]  radar, 1.5–1.8 m above the floor, flat against the wall
                                                  |    (≥ 20–30 cm above the top of the screens)
 ---------------- desk -----------------         |#|  screen
                                                  |  ---------- desk (≈ 0.75 m)
     (L)  <-- 60-80 cm -->  (R)                   |              O  head ≈ 1.2–1.3 m
   left seat             right seat               |  <-- 1-2 m --|
   X > 0 (to check)      X < 0                    |             /|  seated person
             Y: 1 to 2 m from the wall
```

- Radar **at the centre of the desk**, on the wall, above the screens; **long side horizontal**, **antenna face towards
  the room** (side with the big square chip), silkscreen readable (SWD/BOOT1 row on the left seen from the front).
  Wall height recommended by Hi-Link: 1.5–2 m.
- **Tilt**: flat against the wall for the baseline (0°). The people are ≈ 15–35° below the axis and ≈ 10–25° to the
  side, well within the ±60° aperture; flat, the radar's axes stay aligned with the room, which simplifies the
  zones. Variant to try if still detection is weak: a 10–15° downward wedge (the Y and Z coordinates are then
  tilted by as much).
- The radar → chest line must pass **above** the screens: nothing metallic in between.
- Temporary fixing: small plate or printed bracket stuck with adhesive putty or double-sided tape, cable to the
  DevKitC placed on a shelf or on the back of a screen. Nothing in front of the antenna face (no cover, no metal enclosure).
- `installation_mode` = **`side`**.

## 4. Commissioning

1. Add the `radar_test_api_key` key to `firmware/devices/secrets.yaml` (`openssl rand -base64 32`); `wifi_ssid` and
   `wifi_password` are already there.
2. Compile and flash `firmware/devices/radar-test.yaml` (ESPHome ≥ 2026.11, at the user's request), first
   flash over USB, then add the device in Home Assistant (ESPHome integration, API key above).
3. In the boot logs: no UART error, `Work Mode` = `normal`, `Radar Firmware Version` filled in
   (otherwise: TX/RX swapped, BOOT1, power supply).
4. Read and **note the factory values**: buttons **Get Hold Delay**, **Get Sensitivity**, **Get Trigger Speed**,
   **Get Z Range**, **Get Installation**, **Get Areas** (sensors Detection 0–3, Interference 0–3, Dwell 0).
5. Set **Installation Mode** = `side`, then **Get Installation** to confirm. **Sensitivity** = `medium`,
   **Trigger Speed** = `medium`, **Hold Delay** = 10 s for the rest of the tests (shorter = faster measurements).
6. **Reference frame**: each person sits alone in their seat for 1 min; note the mean X, Y, Z and their spread (Target 1
   X/Y/Z). Check the sign: the left seat must give X > 0 (otherwise the radar is upside down, or the Hi-Link drawing
   reads the other way: swap the zones). Also note the standing position next to the desk and 2–3 m behind.

## 5. Setting the zones from Home Assistant

The zones are written to the module and kept when powered off. For each one:

1. **Area ID** = the desired zone (`detection_area_0`, `detection_area_1`, `interference_area_N`, `dwell_area_N`).
2. Set the six numbers **Area X Min / X Max / Y Min / Y Max / Z Min / Z Max** (m, step 0.1).
3. Press **Apply Area**, then **Get Areas**, and check the `Detection N …` / `Interference N …` sensors.

Starting values (radar at ≈ 1.6 m above the floor, to be refined with the measurements of § 4 step 6: X boundary midway
between the two seats, margin of at least 0.3 m around each person, the accuracy being ≈ 0.4 m):

| Zone | X min | X max | Y min | Y max | Z min | Z max |
|---|---|---|---|---|---|---|
| `detection_area_0` (left seat) | 0.0 | 1.0 | 0.4 | 2.2 | -1.2 | 0.3 |
| `detection_area_1` (right seat) | -1.0 | 0.0 | 0.4 | 2.2 | -1.2 | 0.3 |

- `detection_area_2` and `_3`: check after **Get Areas** that they are empty or outside the desk; otherwise move them
  into a useless corner (for example X 2.9–3.0, Y 5.9–6.0, Z 0.9–1.0), the behaviour of a zero-size zone
  not being documented. **Reset Detection Area** restores the factory 6 × 4 m zone.
- **Interference zones**: automatic first (test T4), by hand only for a specific source (pedestal fan,
  curtain): a box around the source.
- **Dwell zones**: fallback lever if a still person drops out (see § 8).

## 6. What to watch

**In Home Assistant** ("History" card on these entities, one line per entity):

- `Left Seat Presence`, `Right Seat Presence` (zones 0 and 1): the verdict under test;
- `Target Count`, `Target 1/2/3 Presence`;
- `Target N X / Y / Z`, `Target N Cluster` (a cluster change = the slot has changed person);
- `Presence` (any target or any zone), `Radar OUT Pin` (the module's hardware verdict);
- `Work Mode`, `WiFi Signal`, `Uptime` (a reboot spoils a test).

**In the logs** (`esphome logs radar-test.yaml --device radar-test.local` with ESPHome ≥ 2026.11, always
under `timeout`, redirected to one file per test; or the "Logs" window of the Home Assistant ESPHome add-on): timestamped `[D][binary_sensor…]` and `[D][sensor…]` lines of the entities above,
warnings from the `ld6004` component (invalid frames, rejected zone). Position rate: count the updates
of `Target 1 X` over 60 s. The YAML limits them to 4 per second (`position_throttle: 250ms`); to measure the module's raw
rate, temporarily set the substitution to `50ms` (one radar frame = 50 ms) for the duration of a test.

**To note for each test**: start / end date and time, settings (sensitivity, speed, `hold_delay`, interference
zones yes/no), who is where, what was running (PC, fans, window, curtain), and the dropouts
(time, duration).

## 7. Protocol

Recommended order: T4a before any interference generation, then T4b, then the rest. Each test with a
still person is done first in `medium`, then in `high`.

| No. | Test | Procedure | Proposed criterion (to be validated) |
|---|---|---|---|
| T4a | False positives, **without** interference | Empty room, PC on, fans running (PC, desk, room), curtain / window as usual, 20 min | no zone 0/1 "on", `Target Count` = 0 |
| — | Interference generation | Same situation, empty room: **Auto Interference**, then **Get Areas** and note Interference 0–3 | — |
| T4b | False positives, **with** interference | As T4a, 20 min (then a night if possible) | no presence |
| T1 | Alone, seated, still | Each person alone in their seat, reading without moving (breathing only), **5 min** | their zone stays "on" without gaps; the other zone stays "off" |
| T2 | Side by side | Both seated, still for 5 min, then typing on the keyboard for 5 min | both zones "on" at the same time; `Target Count` = 2, no merging, no cluster jumping |
| T3 | Departure | One person gets up and leaves the room; time until their zone switches to "off". `hold_delay` = 10 s then 30 s | "off" within `hold_delay` + a few seconds; never before `hold_delay` |
| T5 | Typing | Alone, typing for 5 min | zone "on" continuously |
| T6 | Standing | Get up, stand in front of one's seat for 30 s, sit back down | note whether the zone holds (Z max) |
| T7 | Walking behind | One person seated; another walks back and forth behind, at 2–3 m, 1 min | the other seat's zone does not light up; the seated target keeps its slot |
| T8 | Sensitivity | T1 in `low`, `medium`, `high` | `low` should drop out (movement only); keep the lowest setting that holds |
| T9 | Trigger speed | Arrival at one's seat in `fast`, `medium`, `slow`; T4 replayed in `fast` | arrival delay ≈ 0.5 / 1 / 5 s; no false positive in `fast` |
| T10 | Positions | Seated still for 2 min then moving slowly from one side to the other | rate (updates / s), X/Y spread when still (max − min) |
| T11 | Real session | 1–2 h of normal work, two people | number of dropouts in the history |

## 8. If a test fails

In order:

1. Settings: sensitivity `high`, longer `hold_delay` (30–60 s), enlarged zones, interference regenerated in an empty
   room; `Work Mode Setting` = `high_reflectivity` if the surroundings are very metallic (screens, desk legs).
2. **Dwell zones** on each seat (`dwell_area_0`, `_1`, same footprint as the detection zones) with
   `Dwell Lifetime` = 600 to 1200 (30 to 60 s): Hi-Link intends them for weak-signal targets.
3. Mounting: tilt 10–15° downwards, raise or lower the radar, check that no screen hides the upper bodies.
4. **Fallback** if still presence remains unreliable (T1 or T2): add an **HLK-LD2410** radar (24 GHz, ESPHome
   `ld2410` component, known for still presence) per seat or for the desk, which is authoritative for presence, and
   keep the LD6004 **for positions only** (animations). If it is the separation of the two seats that fails
   (T2, T7): either two LD2410s each aimed at one seat, or overall presence from the LD2410 and left / right
   assignment from the LD6004's X.

## 9. Results

Radar: firmware `…`; height `… m`; tilt `…°`; radar ↔ seats distance: left `… m`, right `… m`;
measured 3.3 V ripple `… mV` (or "not measured").

Factory values read: hold delay `…`, sensitivity `…`, speed `…`, Z range `…`, zones `…`.

| No. | Date / time | Sens. | Speed | Hold (s) | Interf. | Who / where | Duration | Zone 0 | Zone 1 | Target Count | Dropouts (count / max duration) | Verdict | Remarks |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T4a | | | | | no | nobody | 20 min | | | | | | |
| T4b | | | | | yes | nobody | 20 min | | | | | | |
| T1 | | medium | | | | left alone | 5 min | | | | | | |
| T1 | | medium | | | | right alone | 5 min | | | | | | |
| T1 | | high | | | | left alone | 5 min | | | | | | |
| T1 | | high | | | | right alone | 5 min | | | | | | |
| T2 | | | | | | both, still | 5 min | | | | | | |
| T2 | | | | | | both, typing | 5 min | | | | | | |
| T3 | | | | 10 | | left leaves | — | delay: | | | | | |
| T3 | | | | 30 | | right leaves | — | | delay: | | | | |
| T5 | | | | | | | 5 min | | | | | | |
| T6 | | | | | | | 30 s | | | | | | |
| T7 | | | | | | | 1 min | | | | | | |
| T8 | | low | | | | | 5 min | | | | | | |
| T9 | | | fast | | | | | arrival: | | | | | |
| T9 | | | slow | | | | | arrival: | | | | | |
| T10 | | | | | | | 2 min | rate: | X/Y spread: | | | | |
| T11 | | | | | | both | 1–2 h | | | | | | |

Conclusion: LD6004 alone / LD6004 + LD2410 / other: `…`
