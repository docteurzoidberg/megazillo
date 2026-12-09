# Maquette 3D

[English](README.md) | **Français**

Page statique pour voir Megazillo assemblé ou éclaté, en français et en anglais : `index.html`, `main.js`,
`style.css` et le modèle `megazillo.glb`. Pas de npm ni de build : three.js vient de jsDelivr (version fixée dans
l'importmap de `index.html`). Reprise des pages du Raidmaster 403 et du Claudemètre. Elle montre le boîtier conçu dans Fusion
(`docs/fr/enclosure.md`), par la maquette Blender qui en dérive. Elle est publiée sur GitHub
Pages, https://docteurzoidberg.github.io/megazillo/, par le workflow `.github/workflows/pages.yml` (à chaque envoi sur `main` qui
change la page ou son modèle). La version en un seul fichier ci-dessous sert à l'artefact privé du mainteneur. Les images du README dans
`docs/images/` (rendus) viennent de `design/blender/scripts/render_readme.py`, lancé dans Blender après une
reconstruction de la maquette, puis converties en WebP (`ffmpeg -i <rendu>.png -c:v libwebp -quality 88 docs/images/render-<nom>.webp`).

Pour la voir en local :

```bash
python3 -m http.server -d design/mockup 8000
```

puis http://localhost:8000. Paramètres d'adresse : `?lang=fr|en`, `?explode=40` (ouverture en %, sans l'animation
du début), `?view=iso|front|side|back`, `?screen=off`.

## D'où vient le modèle

Le boîtier est conçu dans Fusion (design « megazillo ») ; la maquette Blender et cette page en dérivent
(2026-12-09) :

```
Fusion « megazillo »
   │ design/fusion/scripts/export_mockup_parts.py
   ▼
design/blender/fusion_export/   parts.json (pièces, positions, couleurs) + meshes.bin.gz (maillages)
   │ design/blender/scripts/build_enclosure_d.py, dans le Blender ouvert
   ▼
design/blender/enclosure-d.blend   collections D_assembly (une par groupe de la page) et D_exploded
   │ design/blender/scripts/export_mockup.py + parts.json
   ▼
megazillo.glb ──► tools/standalone_page.py ──► artefact « Megazillo éclaté »
```

Marche à suivre : skill `update-mockup`. L'export Fusion donne un maillage par pièce du boîtier et un par modèle
externe (dalle, contrôleur, embase, insert, vis, WAGO), partagé par tous ses exemplaires. Le script Blender ne
modélise rien : il range les pièces, remplace quelques couleurs (`LOOKS` : dalles, acrylique, boîtier des WAGO,
barrettes) et ajoute l'écran allumé. L'export de la page n'enregistre rien dans la scène : il met l'image
`led_content` (192 × 64) sur la surface lumineuse et range chaque objet dans un groupe.

Le modèle porte tout ce que la page affiche :

- **`parts.json`** : groupes de la liste, dans l'ordre, avec leurs objets (préfixes de nom ou collections), leur
  déplacement à l'éclaté (mm, repère de Blender : x à droite, y vers le mur, z en haut) et leur nom et fiche en
  **français et en anglais**. `{size}` et `{count}` sont remplacés à l'export par les cotes et le nombre de pièces
  du groupe, mesurés dans la scène ; `{size:frame}` par les cotes d'un autre groupe ; `{version}` par la version du
  design Fusion exporté. Le script Blender reprend les mêmes déplacements pour sa copie éclatée.
- **Visserie** : comptée dans la scène (préfixes `shcs_`, `fhcs_`, `ins_` ; les vis de l'embase LP-16, fournies avec
  elle, ne sont pas comptées), la phrase est faite par la page.
  À l'éclaté, chaque vis sort de son trou de 30 mm et chaque insert de 15 mm, le long de son axe
  (`explode_pull`, calculé par `build_enclosure_d.py` et ajouté au déplacement du groupe), dans la page comme dans la
  copie éclatée de Blender.
- **Empreinte** : SHA-256 de l'export Fusion, de `build_enclosure_d.py`, `parts.json` et `export_mockup.py`.
  `tools/check_mockup.py` la recalcule sans Blender et dit si le GLB est en retard. Elle ne voit pas un design
  Fusion modifié depuis le dernier export : refaire l'export après chaque version du design.

Une pièce ajoutée au design fait échouer l'export tant qu'aucun groupe de `parts.json` ne la prend. Les textes de
l'interface (boutons, aide) sont dans `TEXTS`, en tête de `main.js`.

## Mise à jour

- **Hook Claude Code** (`.claude/settings.json`, `.claude/hooks/mockup-reminder.sh`) : après une modification de
  l'export Fusion, `build_enclosure_d.py`, `parts.json` ou `export_mockup.py`, Claude reçoit un rappel de refaire
  la maquette.
- **Hook Git** (`.githooks/pre-commit`) : refuse un commit qui touche au design si le GLB est en retard. À activer
  une fois par clone : `git config core.hooksPath .githooks`.
- **Skill `update-mockup`** : export Fusion, reconstruction dans Blender, export, page autonome, contrôle,
  republication.

## Outils

| Fichier | Rôle |
| --- | --- |
| `tools/check_mockup.py` | le GLB est-il à jour ? (code de sortie 0 ou 1) |
| `tools/standalone_page.py <dossier>` | page en un seul fichier pour l'artefact (three.js et modèle dedans), plus `test.html` |
| `tools/serve_csp.py <dossier>` | serveur d'essai avec une CSP proche de celle des artefacts, port 8931 |
