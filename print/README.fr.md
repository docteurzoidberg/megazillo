# Impression

[English](README.md) | **Français**

Fichiers prêts à imprimer sur la Snapmaker U1 (Snorca), et leurs générateurs. Aucun 3MF n'embarque de profil de
filament ni de `project_settings.config` : imprimante, process et filaments sont ceux choisis dans Snorca. Ouvrir par
**Fichier → Ouvrir un projet**.

| Dossier / fichier | Contenu |
|---|---|
| `fit-coupons/links_final.3mf`, `links_final.recipe.json` | 12 barrettes de liaison définitives (entraxe 15, tétons Ø 7,2 en force ; 10 + 2 de rechange), PETG noir (tête 3) : 8,8 g, 29 min |
| `fit-coupons/wall_template_left.3mf`, `_middle`, `_right` (+ recettes) | patron de perçage du mur en 3 morceaux à queues d'aronde : contour du boîtier accroché, trous Ø 3 sur l'axe des vis (x ±180, z 60,3), 1 mm, PETG noir (tête 3) : 3 × 12 g, 3 × 23 min |

Les STL viennent du dossier d'export de Fusion (`%TEMP%\megazillo\export` sous Windows), donné par `MZ_FUSION_EXPORT`
dans `.env` (modèle : `.env.example`). Charger `.env` avant les commandes ci-dessous :

```bash
set -a; . ./.env; set +a
```

## Régénérer les barrettes et le patron de perçage

Les épreuves d'emmanchement et d'entraxe (`fit_coupons.py`, fonctions `run` et `run_pitch`) sont validées : leurs
fichiers d'impression ne sont plus gardés ici.

Barrettes définitives : dans Fusion (design « megazillo-test-coupons »), `run_final` puis
`export(None, 'link_final', 'links_final')` de `design/fusion/scripts/fit_coupons.py`, puis :

```bash
impression-3d projet print/fit-coupons/links_final.recipe.json --stl-dir "$MZ_FUSION_EXPORT/links_final" -o print/fit-coupons/links_final.3mf
```

Patron de perçage : dans Fusion, `wall_template.py` (`run`, lit les cotes du design « megazillo ») puis
`export(None, 'wall_template', 'wall_template')` de `fit_coupons.py`, puis pour chaque morceau :

```bash
for p in left middle right; do impression-3d projet print/fit-coupons/wall_template_$p.recipe.json --stl-dir "$MZ_FUSION_EXPORT/wall_template" -o print/fit-coupons/wall_template_$p.3mf; done
```
