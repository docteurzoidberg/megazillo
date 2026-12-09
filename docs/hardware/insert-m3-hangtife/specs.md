# M3 heat-set inserts: Hangtife HLTI-M3-SET01

**English** | [Français](../../fr/hardware/insert-m3-hangtife/specs.md)

Brass inserts from the user's stock, the same as in the 403 projects (console-haut, console-centrale).
Source: seller datasheet `sources/insert_hangtife_M3_HLTI-M3-SET01.png` (index: `sources/README.md`), confirmed
by the user on 2026-12-09 (photo of the bag).

| Quantity | Value | Source |
|---|---|---|
| Designation | M3 × 5 × 4: M3 thread, outer Ø 5, length 4 | datasheet |
| Smooth end (entry side) | Ø 4.25 | datasheet |
| **Recommended hole** | **Ø 4.31 to 4.35** | datasheet |
| Depth, blind hole | **5 minimum** | datasheet |
| Wall around the hole | **1.6 minimum** | datasheet |
| Soldering iron tip | Ø 5.2 / 4.7, end Ø 2.2 × 3 | datasheet |

## Adopted rule

**Hole Ø 4.3, at least 5 deep, at least 1.6 of wall** (rule given by the user on 2026-12-09;
console-haut drills Ø 4.33 × 6 and sinks the insert by 0.3).

## In the enclosure (Fusion, 2026-12-09)

- Parameters: `insert_d` 4.3, `insert_p` 6 (sockets of the back plate columns and of the side plates in the frame),
  `insert_p_min` 5 (LP-16 plate, wall of 6 under the inclined face).
- Check (probes): 20 sockets of the frame at 6 deep, closed bottom or shoulder, wall ≥ 1.6; 4 sockets
  of the LP-16 at 5, wall of at least 2.9.
- Before: Ø 4.2 × 4.5, taken without a source from the Claudemètre (too narrow, too short for a blind hole).
