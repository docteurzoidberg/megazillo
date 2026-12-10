# Printing

**English** | [Français](README.fr.md)

Files ready to print on the Snapmaker U1 (Snorca), and their generators. No 3MF embeds a filament profile or a
`project_settings.config`: printer, process and filaments are the ones chosen in Snorca. Open with
**File → Open project**.

| Folder / file | Content |
|---|---|
| `fit-coupons/links_final.3mf`, `links_final.recipe.json` | 12 final panel links (pitch 15, Ø 7.2 press-fit pegs; 10 + 2 spares), black PETG (head 3): 8.8 g, 29 min |
| `fit-coupons/wall_template_left.3mf`, `_middle`, `_right` (+ recipes) | wall drilling template in 3 dovetailed pieces: outline of the hung enclosure, Ø 3 holes on the screw axis (x ±180, z 60.3), 1 mm, black PETG (head 3): 3 × 12 g, 3 × 23 min |
| `fit-coupons/flute_coupon.3mf`, `flute_coupon.recipe.json` | flute coupon: 39 mm slice of the top border around the cut x = −80 (frame_left, frame_top), copied with its flutes (4 × 0.9 at 16 mm pitch, 3 on the coupon) down to the window; front lip, flutes on the R5 edge, cut hidden in a flute. 6 keys numbered 1 to 6, clearance per side 0.20 / 0.15 / 0.10 / 0.05 / 0 / −0.05 mm, to choose `key_fit` (light press). Frame pieces front face on the bed with a 5 mm brim, khaki PETG (head 2); keys flat, black PETG (head 3): 13.1 g, 1 h 08 |

The STL files come from the Fusion export folder (`%TEMP%\megazillo\export` on Windows), given by `MZ_FUSION_EXPORT`
in `.env` (template: `.env.example`). Load `.env` before the commands below:

```bash
set -a; . ./.env; set +a
```

## Regenerate the panel links and the drilling template

The press-fit and pitch test coupons (`fit_coupons.py`, functions `run` and `run_pitch`) are validated: their
print files are no longer kept here.

Final panel links: in Fusion (design "megazillo-test-coupons"), `run_final` then
`export(None, 'link_final', 'links_final')` of `design/fusion/scripts/fit_coupons.py`, then:

```bash
impression-3d projet print/fit-coupons/links_final.recipe.json --stl-dir "$MZ_FUSION_EXPORT/links_final" -o print/fit-coupons/links_final.3mf
```

Drilling template: in Fusion, `wall_template.py` (`run`, reads the dimensions of the "megazillo" design) then
`export(None, 'wall_template', 'wall_template')` from `fit_coupons.py`, then for each piece:

```bash
for p in left middle right; do impression-3d projet print/fit-coupons/wall_template_$p.recipe.json --stl-dir "$MZ_FUSION_EXPORT/wall_template" -o print/fit-coupons/wall_template_$p.3mf; done
```

## Regenerate the flute coupon

In Fusion, with "megazillo" active and "megazillo-test-coupons" open, `run` then `export` of
`design/fusion/scripts/flute_coupon.py` (the slice and its flutes are copied from "megazillo" as it is open, so rerun it
after changing the `flute_*` parameters), then:

```bash
impression-3d projet print/fit-coupons/flute_coupon.recipe.json --stl-dir "$MZ_FUSION_EXPORT/flute_coupon" -o print/fit-coupons/flute_coupon.3mf
```
