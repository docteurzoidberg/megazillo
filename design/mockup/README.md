# 3D mockup

**English** | [Français](README.fr.md)

Static page to view Megazillo assembled or as an exploded view, in French and English: `index.html`, `main.js`,
`style.css` and the model `megazillo.glb`. No npm, no build: three.js comes from jsDelivr (version pinned in the
importmap of `index.html`). Adapted from the Raidmaster 403 and Claudemètre pages. It shows the enclosure designed in Fusion
(`docs/enclosure.md`), through the Blender mockup derived from it. It is published on GitHub Pages,
https://docteurzoidberg.github.io/megazillo/, by the workflow `.github/workflows/pages.yml` (on every push to `main` that
changes the page or its model). The single-file version below is for the maintainer's private artifact. The README images in `docs/images/`
(renders) come from `design/blender/scripts/render_readme.py`, run in Blender after a rebuild of the mockup, then
converted to WebP (`ffmpeg -i <render>.png -c:v libwebp -quality 88 docs/images/render-<name>.webp`).

To view it locally:

```bash
python3 -m http.server -d design/mockup 8000
```

then http://localhost:8000. URL parameters: `?lang=fr|en`, `?explode=40` (opening in %, without the opening
animation), `?view=iso|front|side|back`, `?screen=off`.

## Where the model comes from

The enclosure is designed in Fusion (design "megazillo"); the Blender mockup and this page derive from it
(2026-12-09):

```
Fusion "megazillo"
   │ design/fusion/scripts/export_mockup_parts.py
   ▼
design/blender/fusion_export/   parts.json (parts, positions, colours) + meshes.bin.gz (meshes)
   │ design/blender/scripts/build_enclosure_d.py, in the open Blender
   ▼
design/blender/enclosure-d.blend   collections D_assembly (one per page group) and D_exploded
   │ design/blender/scripts/export_mockup.py + parts.json
   ▼
megazillo.glb ──► tools/standalone_page.py ──► artifact "Megazillo éclaté"
```

Procedure: skill `update-mockup`. The Fusion export gives one mesh per enclosure part and one per external
model (panel, controller, socket, insert, screw, WAGO), shared by all its instances. The Blender script does not
model anything: it sorts the parts, overrides a few colours (`LOOKS`: panels, acrylic, WAGO housing,
panel links) and adds the lit screen. The page export saves nothing in the scene: it puts the image
`led_content` (192 × 64) on the luminous surface and sorts each object into a group.

The model carries everything the page displays:

- **`parts.json`**: groups of the list, in order, with their objects (name prefixes or collections), their
  exploded-view offset (mm, Blender frame: x right, y towards the wall, z up) and their name and sheet in
  **French and English**. `{size}` and `{count}` are replaced at export by the dimensions and the number of parts
  of the group, measured in the scene; `{size:frame}` by the dimensions of another group; `{version}` by the version
  of the exported Fusion design. The Blender script reuses the same offsets for its exploded copy.
- **Hardware**: counted in the scene (prefixes `shcs_`, `fhcs_`, `ins_`; the screws of the LP-16 socket, supplied
  with it, are not counted), the sentence is built by the page.
  In the exploded view, each screw comes out of its hole by 30 mm and each insert by 15 mm, along its axis
  (`explode_pull`, computed by `build_enclosure_d.py` and added to the group's offset), in the page as in the
  exploded copy in Blender.
- **Fingerprint**: SHA-256 of the Fusion export, of `build_enclosure_d.py`, `parts.json` and `export_mockup.py`.
  `tools/check_mockup.py` recomputes it without Blender and tells whether the GLB is stale. It does not see a Fusion
  design changed since the last export: redo the export after each version of the design.

A part added to the design makes the export fail as long as no group of `parts.json` takes it. The interface texts
(buttons, help) are in `TEXTS`, at the top of `main.js`.

## Updating

- **Claude Code hook** (`.claude/settings.json`, `.claude/hooks/mockup-reminder.sh`): after a change of
  the Fusion export, `build_enclosure_d.py`, `parts.json` or `export_mockup.py`, Claude gets a reminder to redo
  the mockup.
- **Git hook** (`.githooks/pre-commit`): refuses a commit touching the design if the GLB is stale. To enable
  once per clone: `git config core.hooksPath .githooks`.
- **Skill `update-mockup`**: Fusion export, rebuild in Blender, export, standalone page, check,
  republishing.

## Tools

| File | Role |
| --- | --- |
| `tools/check_mockup.py` | is the GLB up to date? (exit code 0 or 1) |
| `tools/standalone_page.py <folder>` | single-file page for the artifact (three.js and model inside), plus `test.html` |
| `tools/serve_csp.py <folder>` | test server with a CSP close to that of artifacts, port 8931 |
