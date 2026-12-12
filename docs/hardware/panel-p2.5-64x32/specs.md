# HUB75 P2.5 64×32 panel: mechanical dimensions

**English** | [Français](../../fr/hardware/panel-p2.5-64x32/specs.md)

Working sheet for the enclosure design. Two sources, which do not describe the same product:

| Source | Product | What it gives |
|---|---|---|
| Waveshare dimensioned drawing (product image) | Waveshare RGB-Matrix-P2.5-64x32 (the one we target) | **160 × 80 × 14.5 mm**; a standoff protrudes at the back (height not dimensioned) |
| `sources/RGB-Matrix-P2.5-64x32-2D.dwg` (Waveshare repository) | same panel | full 2D drawing, **not read yet**: no DWG tool on the workstation (AutoCAD 2018, `AC1032`) |
| `sources/adafruit-5036-RGB-Matrix.*` (Adafruit_CAD_Parts repository) | Adafruit 5036, 64×32 P2.5 | 3D model of the rear frame: **160 × 80 × 17.5 mm**, inserts, bosses |

Correction of 2026-12-09 (probe in Fusion): the 17.5 mm of the Adafruit model **include 2 pins of 3 mm**;
its flat back is at **14.5 mm**, like the Waveshare drawing and the received MuenLed panels. The model matches the
received panels (outline, back, inserts, bosses, pins); only the connectors are missing from it.

## Fixings of the Adafruit 5036 model

Model frame, **seen from the back**: origin in a corner, x along the length (0 to 160), y along the height (0 to 80),
LED face at z = 0, back at z = 17.5.

**6 threaded brass inserts** (outer Ø 4.7, probably M3), flush at z = 12 to 14.5:

| x | y |
|---|---|
| 16.7 | 7.7 |
| 66.7 | 7.7 |
| 143.3 | 7.7 |
| 16.7 | 72.7 |
| 93.3 | 72.7 |
| 143.3 | 72.7 |

The middle inserts are not symmetrical (66.7 at the bottom, 93.3 at the top): a keying feature, or room for the
connectors.

**10 round bosses Ø 9.8** (without insert, probably the seats for the magnets): 4 in the corners
(7.2 / 152.8; 7.3 / 72.8) and 6 along the edges at x = 41.05, 81.05, 116.05 (y = 7.3 and 72.8).

**Not modelled** by Adafruit: the HUB75 input and output connectors and the VH4 power connector.

## For the enclosure

- **Design panel: Adafruit 5036** (2026-11-25), because we have its 3D model; it matches the received MuenLed
  panels, except for the position of the empty bosses (below). Working thickness 14.5 mm, flat back
  (`panel_t` of the Fusion design; the 17.5 of the model include the 3 mm pins).
- Decisions of 2026-12-09, details in `docs/enclosure.md` § 4 and § 5:
  - each panel is **screwed to the back plate by its 4 corner inserts** (M3×12 socket head screws, 7 mm into the insert); the
    middle inserts are not used (the bottom one is hidden by the controller on the top right panel);
  - back plate supports in the middle of each side: central boss of the long sides (column Ø 9.8, stud Ø 6.6),
    pin of the short sides (column Ø 7 drilled Ø 2.6);
  - link bars between panels in the empty corner bosses, at 15 centre-to-centre across a joint,
    Ø 7.2 studs press-fitted into the Ø 7 holes.

## Candidate panel: AliExpress 1005008394801350 (“Led Card Store”), surveyed on 2026-11-29

Source: listing https://fr.aliexpress.com/item/1005008394801350.html and its photos (`sources/aliexpress-*`). The
seller's technical sheet is empty: everything comes from the photos, to be confirmed on a received panel.

- Board `P2.5-16S-V1.0`, plastic housing marked “P2.5-1 80x160”, 1/16 scan (“16Scan” in the title).
- Column chips **Fuman FM6124** (read on the seller's photo, batch labelled `P2.5-2304-…`): in the compatible
  list. The label of a 2025 batch (buyer photo) reads `16238S/7262FJ`: maybe another column
  chip (ICN2038S?), illegible. Row drivers **TC7262FJ** (×4), input buffer **74HC245** (5 V levels:
  see the remark on 3.3 V in the study).
- **6 brass inserts** at the back, laid out as on the Adafruit 5036 model (measured on the photo, within ±1 mm:
  x ≈ 17 / 95 / 144 at the top, 17 / 69 / 144 at the bottom, offset middles); 10 round bosses like the Adafruit.
- Black square SMD LEDs, probably 2121 (the seller sells the 128×64 version in SMD2121): about 0.4 mm between
  two packages (an egg-crate grid would have rested on the edge of the LEDs; grid dropped on 2026-12-09).
- 4-pin power connector in the centre, two HUB75 (input, output). Power and data cables
  supplied (buyer reviews). Reviews: works with WLED and the Adafruit MatrixPortal S3 (ESP32-S3).
- Thickness not given: to be measured (14.5 mm Waveshare, 17.5 mm Adafruit).
- Price noted: €9.39 each, standard shipping €24.05 for 6 pieces (≈ €80 for the 6, delivery announced from 10 to 13
  December). Seller with 95.5 % positive reviews, more than 1,000 sales, 25 reviews at 5.0.

**Panel ordered (2026-11-29)**: 3 pieces from “MuenLed Store”, https://fr.aliexpress.com/item/1005003283228359.html
(€9.49, SMD2121 and 1/16 announced). The back photo of this listing is the same factory photo as the Led Card
Store one (board `P2.5-16S-V1.0`, label `P2.5-2304-216K101`): same panel, same remarks as above. The listing
says nothing about the supplied cables.

## Received panels (MuenLed, 3 pieces, 2026-12-09): measurements

User's measurements, **with a ruler** (no caliper): ±0.5 to 1 mm, to be taken again with a caliper
before the fine dimensions of the enclosure.

| Dimension | Value | Remark |
|---|---|---|
| Thickness: LED face → back of the plastic frame (excluding connectors) | 14 to 14.5 mm | 14.5 likely according to the user, like the Waveshare drawing and the flat back of the Adafruit 5036 model (its 17.5 include the pins) |
| Connectors (HUB75 input / output, power) | do not protrude from the back | housed within the thickness of the plastic frame |
| Pins at the back | 2 per panel, protrude from the back | one on each short side, diagonally: left side in the lower half, right side in the upper half (photos `sources/muenled-received-back-*`); probably the standoffs of the Waveshare drawing; **protrude by about 2.5 mm, Ø ≈ 2 mm** (ruler); present in the Adafruit 5036 model (3 mm, section ≈ 1.5 mm), at the same places |
| Brass inserts | 6, **M3** (M3 screw tried), laid out like the Adafruit 5036 | from the photos, in the same frame (top row: middle right of centre): top ≈ 15 / 92 / 144, bottom ≈ 14 / 67 / 146 mm, within ±2 mm (perspective) |
| Connectors | HUB75 input on the left (≈ x 35), 4-pin power in the centre (≈ x 77, `+5V` at the top, `GND` at the bottom), HUB75 output on the right (≈ x 120) | back seen as on the photos; chaining arrows from left to right; estimated on photo |
| Round bosses | 10 hollow sockets, **symmetrical** (panel turned by 180°, they fall back at the same place), unlike the inserts | user's photo of 2026-12-09 (two panels edge to edge, one turned, seen from the back): the edge bosses face each other from one panel to the other; those of each long side are in the **middle (x = 80)** and at **80 ± 36 approx.** (± 1 mm, photo), whereas the Adafruit puts them at 41.05 / 81.05 / 116.05 (not symmetrical). Centre-to-centre across the joint between rows: **15 mm** (spacing test pieces, 2026-12-09), i.e. 7.5 from the long edge (7.2 / 7.3 on the Adafruit); **15 also across a vertical joint** (7.5 from the short edge) and on the middle bosses (final link bars tried by the user, 2026-12-09) |
| Length | 160 mm | ruler, as specified |
| Height | 80 mm | ruler, as specified |
| Junction of two panels edge to edge | continuous LED pitch | by eye: the gap at the junction seems equal to the 2.5 pitch; the panels sit edge to edge, without play |
| Flatness of the LED face | flat | ruler on edge, along the length: no visible light gap |
| Protrusion at the back, cables plugged in | controller 3 to 4 mm; **power plug protrudes more** | the plugged VH plug is the rearmost point; **plug, ribbons and wire bend: 15 to 20 mm behind the back of the panels** (user's estimate, 2026-12-09): reserve 20 mm |
| HUB75 ribbon plug, plugged and folded as mounted | **8 mm** behind the back of the panel; top of the plug **25 mm** from the top edge, output plug about **35 mm** from the nearest side edge (panel not turned, seen from the back) | ruler, on a top panel (2026-12-11); the bottom row is turned 180°: there the plug ends 25 mm from the bottom edge of the panel. Rules out the speaker in the back cover above a plug (`docs/enclosure.md`, Speaker) |
| Chips | columns **FM6124H**, rows **TC7262G** (marking “FM”) | read by the user on 2026-12-09; FM6124H = expected FM6124 family (shift registers, not a PWM chip); TC7262G = variant of the TC7262FJ seen on the seller's photo |
| Colour order | **RBG** (green and blue swapped) | observed at power-on on 2026-12-09, corrected in the core's firmware (`d128b8e`) |
| Parcel contents | HUB75 ribbon and power cable | ribbons of **20 cm from axis to axis** of the connectors; magnets not mentioned |
| Protrusion in front of the LEDs | none | nothing protrudes beyond the LED plane (frame, screws, components) |
| Waveshare controller plugged on the HUB75 input | **hides the middle insert of the bottom row** (x ≈ 67, seen from the back) | photo `sources/muenled-received-back-controller.png`: the board's GND nut (H3) falls almost on it, the 5V nut (H2) grazes the bottom left corner insert; the board goes down to the bottom row of inserts. This panel (top right of the display seen from the front, board on the right side) will have no screw under this insert |
