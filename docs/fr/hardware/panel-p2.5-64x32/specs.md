# Panneau HUB75 P2,5 64×32 : cotes mécaniques

[English](../../../hardware/panel-p2.5-64x32/specs.md) | **Français**

Fiche de travail pour la conception du boîtier. Deux sources, qui ne décrivent pas le même produit :

| Source | Produit | Ce qu'elle donne |
|---|---|---|
| Plan coté Waveshare (image produit) | Waveshare RGB-Matrix-P2.5-64x32 (celui qu'on vise) | **160 × 80 × 14,5 mm** ; une colonnette dépasse au dos (hauteur non cotée) |
| `docs/hardware/panel-p2.5-64x32/sources/RGB-Matrix-P2.5-64x32-2D.dwg` (dépôt Waveshare) | même panneau | plan 2D complet, **pas encore lu** : aucun outil DWG sur le poste (AutoCAD 2018, `AC1032`) |
| `docs/hardware/panel-p2.5-64x32/sources/adafruit-5036-RGB-Matrix.*` (dépôt Adafruit_CAD_Parts) | Adafruit 5036, 64×32 P2,5 | modèle 3D du cadre arrière : **160 × 80 × 17,5 mm**, inserts, bossages |

Correction du 2026-12-09 (sonde dans Fusion) : les 17,5 mm du modèle Adafruit **comprennent 2 ergots de 3 mm** ;
son dos plat est à **14,5 mm**, comme le plan Waveshare et les panneaux MuenLed reçus. Le modèle correspond aux
panneaux reçus (contour, dos, inserts, bossages, ergots) ; seuls les connecteurs n'y sont pas.

## Fixations du modèle Adafruit 5036

Repère du modèle, **vu de dos** : origine dans un coin, x sur la longueur (0 à 160), y sur la hauteur (0 à 80),
face des LED à z = 0, dos à z = 17,5.

**6 inserts filetés en laiton** (Ø extérieur 4,7, sans doute M3), affleurant à z = 12 à 14,5 :

| x | y |
|---|---|
| 16,7 | 7,7 |
| 66,7 | 7,7 |
| 143,3 | 7,7 |
| 16,7 | 72,7 |
| 93,3 | 72,7 |
| 143,3 | 72,7 |

Les inserts du milieu ne sont pas symétriques (66,7 en bas, 93,3 en haut) : un détrompeur, ou la place des
connecteurs.

**10 bossages ronds Ø 9,8** (sans insert, sans doute les appuis des aimants) : 4 dans les coins
(7,2 / 152,8 ; 7,3 / 72,8) et 6 en bordure à x = 41,05, 81,05, 116,05 (y = 7,3 et 72,8).

**Non modélisés** par Adafruit : les connecteurs HUB75 d'entrée et de sortie et le connecteur d'alimentation VH4.

## Pour le boîtier

- **Panneau de conception : Adafruit 5036** (2026-11-25), parce qu'on a son modèle 3D ; il correspond aux dalles
  MuenLed reçues, sauf la position des bossages vides (ci-dessous). Épaisseur de travail 14,5 mm, dos plat
  (`panel_t` du design Fusion ; les 17,5 du modèle comprennent les ergots de 3).
- Décisions du 2026-12-09, détail dans `docs/fr/enclosure.md` § 4 et § 5 :
  - chaque dalle est **vissée au fond par ses 4 inserts d'angle** (CHC M3×12, 7 mm dans l'insert) ; les inserts
    du milieu ne servent pas (celui du bas est caché par le contrôleur sur la dalle haut droite) ;
  - appuis du fond au milieu de chaque côté : bossage central des grands côtés (colonne Ø 9,8, téton Ø 6,6),
    ergot des petits côtés (colonne Ø 7 percée Ø 2,6) ;
  - barrettes de liaison entre dalles dans les bossages vides d'angle, à 15 d'entraxe en travers d'un joint,
    tétons Ø 7,2 en force dans les trous Ø 7.

## Panneau candidat : AliExpress 1005008394801350 (« Led Card Store »), relevé le 2026-11-29

Source : annonce https://fr.aliexpress.com/item/1005008394801350.html et ses photos (`docs/hardware/panel-p2.5-64x32/sources/aliexpress-*`). Fiche
technique du vendeur vide : tout vient des photos, à confirmer sur un panneau reçu.

- Carte `P2.5-16S-V1.0`, boîtier plastique marqué « P2.5-1 80x160 », balayage 1/16 (« 16Scan » dans le titre).
- Puces de colonnes **Fuman FM6124** (lues sur la photo du vendeur, lot étiqueté `P2.5-2304-…`) : dans la liste
  compatible. L'étiquette d'un lot de 2025 (photo d'acheteur) porte `16238S/7262FJ` : peut-être une autre puce de
  colonnes (ICN2038S ?), illisible. Pilotes de lignes **TC7262FJ** (×4), tampon d'entrée **74HC245** (niveaux 5 V :
  voir la remarque sur le 3,3 V dans l'étude).
- **6 inserts laiton** au dos, disposés comme sur le modèle Adafruit 5036 (mesure sur la photo, à ±1 mm près :
  x ≈ 17 / 95 / 144 en haut, 17 / 69 / 144 en bas, milieux décalés) ; 10 bossages ronds comme l'Adafruit.
- LED SMD noires carrées, probablement 2121 (le vendeur vend la version 128×64 en SMD2121) : environ 0,4 mm entre
  deux boîtiers (une grille alvéolée aurait porté sur le bord des LED ; grille abandonnée le 2026-12-09).
- Connecteur d'alimentation 4 broches au centre, deux HUB75 (entrée, sortie). Câbles d'alimentation et de données
  fournis (avis d'acheteurs). Avis : fonctionne avec WLED et l'Adafruit MatrixPortal S3 (ESP32-S3).
- Épaisseur non donnée : à mesurer (14,5 mm Waveshare, 17,5 mm Adafruit).
- Prix relevé : 9,39 € pièce, port standard 24,05 € pour 6 pièces (≈ 80 € les 6, livraison annoncée du 10 au 13
  décembre). Vendeur à 95,5 % d'avis positifs, plus de 1 000 ventes, 25 avis à 5,0.

**Panneau commandé (2026-11-29)** : 3 pièces chez « MuenLed Store », https://fr.aliexpress.com/item/1005003283228359.html
(9,49 €, SMD2121 et 1/16 annoncés). La photo du dos de cette annonce est la même photo d'usine que celle de Led Card
Store (carte `P2.5-16S-V1.0`, étiquette `P2.5-2304-216K101`) : même panneau, mêmes remarques que ci-dessus. L'annonce
ne dit rien des câbles fournis.

## Panneaux reçus (MuenLed, 3 pièces, 2026-12-09) : relevés

Mesures de l'utilisateur, **à la règle** (pas de pied à coulisse) : ±0,5 à 1 mm, à reprendre au pied à coulisse
avant les cotes fines du boîtier.

| Cote | Valeur | Remarque |
|---|---|---|
| Épaisseur : face des LED → dos du cadre plastique (hors connecteurs) | 14 à 14,5 mm | 14,5 probable d'après l'utilisateur, comme le plan Waveshare et le dos plat du modèle Adafruit 5036 (ses 17,5 comprennent les ergots) |
| Connecteurs (HUB75 entrée / sortie, alimentation) | ne dépassent pas du dos | logés dans l'épaisseur du cadre plastique |
| Ergots au dos | 2 par panneau, dépassent du dos | un sur chaque petit côté, en diagonale : flanc gauche dans la moitié basse, flanc droit dans la moitié haute (photos `docs/hardware/panel-p2.5-64x32/sources/muenled-received-back-*`) ; sans doute les colonnettes du plan Waveshare ; **dépassent d'environ 2,5 mm, Ø ≈ 2 mm** (règle) ; présents dans le modèle Adafruit 5036 (3 mm, section ≈ 1,5 mm), aux mêmes places |
| Inserts laiton | 6, **M3** (vis M3 essayée), disposés comme l'Adafruit 5036 | d'après les photos, dans le même repère (rangée du haut : milieu à droite du centre) : haut ≈ 15 / 92 / 144, bas ≈ 14 / 67 / 146 mm, à ±2 mm (perspective) |
| Connecteurs | HUB75 entrée à gauche (≈ x 35), alimentation 4 broches au centre (≈ x 77, `+5V` en haut, `GND` en bas), HUB75 sortie à droite (≈ x 120) | dos vu comme sur les photos ; flèches de chaînage de gauche à droite ; estimé sur photo |
| Bossages ronds | 10 logements creux, **symétriques** (panneau retourné de 180°, ils retombent à la même place), contrairement aux inserts | photo de l'utilisateur du 2026-12-09 (deux panneaux bord à bord, l'un retourné, vus de dos) : les bossages de bordure se font face d'un panneau à l'autre ; ceux de chaque grand côté sont au **milieu (x = 80)** et à **80 ± 36 environ** (± 1 mm, photo), alors que l'Adafruit les met à 41,05 / 81,05 / 116,05 (non symétriques). Entraxe en travers du joint des rangées : **15 mm** (épreuves d'entraxe, 2026-12-09), soit 7,5 du grand bord (7,2 / 7,3 sur l'Adafruit) ; **15 aussi en travers d'un joint vertical** (7,5 du petit bord) et sur les bossages du milieu (barrettes définitives essayées par l'utilisateur, 2026-12-09) |
| Longueur | 160 mm | règle, conforme |
| Hauteur | 80 mm | règle, conforme |
| Jonction de deux panneaux bord à bord | pas des LED continu | à l'œil : l'écart à la jonction semble égal au pas de 2,5 ; les panneaux se posent bord à bord, sans jeu |
| Planéité de la face des LED | plate | règle sur la tranche, dans la longueur : pas de jour visible |
| Saillie au dos, câbles branchés | contrôleur 3 à 4 mm ; **fiche d'alimentation plus saillante** | la fiche VH branchée est le point le plus en arrière ; **fiche, nappes et coude des fils : 15 à 20 mm derrière le dos des panneaux** (estimation de l'utilisateur, 2026-12-09) : réserver 20 mm |
| Fiche de nappe HUB75, branchée et pliée comme au montage | **8 mm** derrière le dos du panneau ; haut de la fiche à **25 mm** du bord haut, fiche de sortie à environ **35 mm** du bord latéral le plus proche (panneau non retourné, vu de dos) | règle, sur un panneau du haut (2026-12-11) ; la rangée du bas est retournée de 180° : la fiche y finit à 25 mm du bord bas du panneau. Exclut le haut-parleur dans le fond au-dessus d'une fiche (`docs/fr/enclosure.md`, Haut-parleur) |
| Puces | colonnes **FM6124H**, lignes **TC7262G** (marquage « FM ») | lues par l'utilisateur le 2026-12-09 ; FM6124H = famille FM6124 attendue (registres à décalage, pas une puce PWM) ; TC7262G = variante du TC7262FJ vu sur la photo du vendeur |
| Ordre des couleurs | **RBG** (vert et bleu échangés) | constaté à l'allumage le 2026-12-09, corrigé dans le firmware du socle (`d128b8e`) |
| Fournitures du colis | nappe HUB75 et câble d'alimentation | nappes de **20 cm d'axe à axe** des connecteurs ; aimants non signalés |
| Saillie devant les LED | aucune | rien ne dépasse le plan des LED (cadre, vis, composants) |
| Contrôleur Waveshare enfiché sur l'entrée HUB75 | **cache l'insert du milieu de la rangée du bas** (x ≈ 67, vu de dos) | photo `docs/hardware/panel-p2.5-64x32/sources/muenled-received-back-controller.png` : l'écrou GND (H3) de la carte tombe presque dessus, l'écrou 5V (H2) frôle l'insert du coin bas gauche ; la carte descend jusqu'à la rangée d'inserts du bas. Ce panneau (haut droite de l'afficheur vu de face, carte côté flanc droit) n'aura pas de vis sous cet insert |
