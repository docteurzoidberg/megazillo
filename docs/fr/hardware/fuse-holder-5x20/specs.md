# Porte-fusible de panneau pour cartouche 5 × 20

[English](../../../hardware/fuse-holder-5x20/specs.md) | **Français**

Porte-fusible de panneau à capuchon moleté, pour cartouche 5 × 20 mm, celui de la plaque à fusible du Claudemètre.
Sur le Megazillo, il est posé sur la plaque `side_plate_lp16_fuse`, à côté de l'embase LP-16, et protège l'arrivée des
deux paires +5 V / GND (un seul fusible pour les deux, décision du 2026-12-11). Pas encore acheté : modèle, filet et
calibre à confirmer sur la pièce reçue.

Source : modèle GrabCAD `docs/hardware/fuse-holder-5x20/sources/fuse_holder.step` (index :
`docs/hardware/fuse-holder-5x20/sources/README.md`), export Fusion en mm. Rien n'indique qu'il vient d'un fabricant.
Dans Fusion : `megazillo/models/fuse_holder_5x20` (copie de `porte_fusible_5x20` du Claudemètre). Repère du modèle :
Z est l'axe, +Z vers le capuchon, origine près du sommet du capuchon.

| Élément | Diamètre | Z (mm) | Source |
|---|---|---|---|
| Capuchon | Ø 14 à la base, Ø 12,5 environ sur le moletage | +0,5 à −7 | STEP |
| Collerette | Ø 15 | −7 à −10 | STEP |
| Filet | Ø 11 environ | −10 à −18,6 | STEP |
| Corps arrière | Ø 8, méplat à y = −3,5 | −18,6 à −30 | STEP |
| Cosse latérale | 3 de large, sur le méplat | −25,9 à −21,1 | STEP |
| Cosse arrière | 3 de large | −35 à −30 | STEP |
| Écrou | 15 sur plats (17,3 sur angles), 2,5 d'épaisseur | — | STEP |
| Rondelles | 2 × Ø 15, 0,5 d'épaisseur | — | STEP |

Déduit du modèle :

- **Devant le panneau** : 10,5, du capuchon à l'arrière de la collerette.
- **Derrière le panneau** : 20 jusqu'au bout du corps, 25 jusqu'au bout de la cosse arrière, fil non compté.
- **Épaisseur de panneau** : 5 au plus, une fois écrou et rondelles comptés (8,6 de filet).
- **Le filet est à mesurer** : Ø 11 sur le modèle, alors que ce type de porte-fusible se monte souvent en M12. Le
  perçage de la plaque (Ø 11,5) en dépend.
- **Calibre** : le modèle ne le donne pas. Ce type de porte-fusible se vend couramment pour 10 A ; à vérifier sur la
  pièce achetée, face au fusible choisi (calibre encore ouvert, voir `docs/fr/enclosure.md`).
