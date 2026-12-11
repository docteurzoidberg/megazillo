# Panel fuse holder for 5 × 20 cartridges

**English** | [Français](../../fr/hardware/fuse-holder-5x20/specs.md)

Panel fuse holder with a knurled cap, for a 5 × 20 mm cartridge, the one of the Claudemètre's fuse plate. On the
Megazillo it sits on the plate `side_plate_lp16_fuse`, next to the LP-16 socket, and protects the feed of both
+5 V / GND pairs (one fuse for both, decision of 2026-12-11). Not bought yet: model, thread and current rating to be
confirmed on the part received.

Source: GrabCAD model `sources/fuse_holder.step` (index: `sources/README.md`), Fusion export in mm. Nothing says it
comes from a manufacturer. In Fusion: `megazillo/models/fuse_holder_5x20` (copy of the Claudemètre's
`porte_fusible_5x20`). Frame of the model: Z is the axis, +Z towards the cap, origin near the top of the cap.

| Item | Diameter | Z (mm) | Source |
|---|---|---|---|
| Cap | Ø 14 at the base, about Ø 12.5 on the knurl | +0.5 to −7 | STEP |
| Collar | Ø 15 | −7 to −10 | STEP |
| Thread | about Ø 11 | −10 to −18.6 | STEP |
| Rear body | Ø 8, flat at y = −3.5 | −18.6 to −30 | STEP |
| Side tab | 3 wide, on the flat | −25.9 to −21.1 | STEP |
| Rear tab | 3 wide | −35 to −30 | STEP |
| Nut | 15 across flats (17.3 across corners), 2.5 thick | — | STEP |
| Washers | 2 × Ø 15, 0.5 thick | — | STEP |

Deduced from the model:

- **In front of the panel**: 10.5, from the cap to the back of the collar.
- **Behind the panel**: 20 to the end of the body, 25 to the end of the rear tab, wire not counted.
- **Panel thickness**: 5 at most once the nut and washers are counted (8.6 of thread).
- **The thread is to be measured**: Ø 11 on the model, while this kind of holder is often M12. The hole of the
  plate (Ø 11.5) depends on it.
- **Current rating**: not given by the model. Holders of this kind are commonly sold for 10 A; to be checked on the
  part bought, against the fuse chosen (rating still open, see `docs/enclosure.md`).
