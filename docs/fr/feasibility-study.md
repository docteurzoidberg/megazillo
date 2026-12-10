# Étude de faisabilité : afficheur HUB75 6 panneaux sous ESPHome

[English](../feasibility-study.md) | **Français**

Étude menée le 2026-11-25, sur le papier : aucun matériel acheté, aucun firmware compilé pour un appareil.
Les chiffres viennent du code des pilotes lu à la source, des fiches et schémas des fabricants (dossiers
`docs/hardware/*/sources/`) et de calculs. Les estimations sont signalées comme telles.

## 1. Cible

| | |
|---|---|
| Panneaux | 6 × HUB75 64×32 au pas de 2,5 mm (P2,5), balayage 1/16 |
| Résolution | 192 × 64 pixels (bandeau horizontal), soit 12 288 pixels |
| Surface lumineuse | 480 × 160 mm (3 colonnes × 2 rangées de panneaux de 160 × 80 mm) |
| Firmware | ESPHome, composant natif `hub75` (pilote `esp-hub75`) |
| Contenu | généré sur l'ESP32 (texte, horloge, graphiques), 30 fps ou plus visés |
| Alimentation | 5 V pris sur une prise Molex libre de l'alimentation modulaire du PC |

## 2. Contrôleur

Le pilote `esp-hub75` range l'image en **plans de bits** : la mémoire vaut
**pixels × profondeur de couleur (bits) × 1 octet**, plus quelques Ko de descripteurs DMA. Pour 12 288 pixels :

| Profondeur | Simple tampon | Double tampon |
|---|---|---|
| 6 bits | 72 Ko | 144 Ko |
| 8 bits | 96 Ko | 192 Ko |
| 10 bits | 120 Ko | 240 Ko |

- **Jusqu'à la version 0.3.5** (celle d'ESPHome 2026.10 et 2026.11.1), sur ESP32-S3, ces tampons vont **uniquement en SRAM
  interne**, d'un seul bloc. Avec le WiFi et l'API, il reste environ 190 à 220 Ko (estimation) : le double tampon
  en 8 bits ne passe pas, le 6 bits passe de justesse.
- **La version 0.4.0** (sortie le 2026-11-23) place les tampons en **PSRAM octale** (`HUB75_EXTERNAL_FRAMEBUFFERS`,
  PSRAM octale à 80 MHz conseillée). La PSRAM quad est trop lente : à 20 MHz, le flux HUB75 lit 40 Mo/s.
- **Retenu : ESP32-S3 avec PSRAM octale, pilote ≥ 0.4.0, 8 bits en double tampon** (2 × 96 Ko en PSRAM).
- ESPHome 2026.11.1 embarque encore la 0.3.5. `projects/megazillo/esphome/devices/megazillo-waveshare.yaml` (socle `zilloscope-sdk`) impose la 0.4.0 par
  `esp32: framework: components:` (ESPHome l'accepte, avec un avertissement « version conflict ») et active
  `CONFIG_HUB75_EXTERNAL_FRAMEBUFFERS` (option Kconfig de la 0.4.0, S3 et P4, exige `CONFIG_SPIRAM`). Entre 0.3.5 et
  0.4.0, les en-têtes publics ne font qu'ajouter des champs et renommer des types de balayage en gardant les
  anciens noms : le composant `hub75` d'ESPHome compile tel quel (vérifié à la compilation du 2026-11-26 ; le fonctionnement
  en PSRAM reste à vérifier sur la carte). Sources : archives 0.3.5 et 0.4.0 du registre Espressif (`esphome/esp-hub75`),
  https://github.com/esphome-libs/esp-hub75/blob/v0.4.0/docs/MENUCONFIG.md (PSRAM octale à 80 MHz conseillée sur S3,
  repli : baisser l'horloge HUB75, puis revenir aux tampons internes).

Cartes étudiées (fiches dans `docs/hardware/`) :

| Carte | Module | Verdict |
|---|---|---|
| **Waveshare ESP32-S3-RGB-Matrix** | WROOM-2 N32R16V (flash et PSRAM octales 16 Mo) | **recommandée** : prévue pour 6 panneaux, exemples du fabricant sur `esp-hub75`, 24,99 $. Brochage HUB75 connu, pas de préréglage ESPHome, 2 GPIO libres seulement |
| Adafruit MatrixPortal S3 | PSRAM quad 2 Mo | écartée |
| Huidu HD-WF2 | sans PSRAM | écartée |
| Carte faite maison (N16R8) | — | inutile, le commerce suffit |

Adaptation de niveau : la Waveshare a des 74**HC**245 alimentés en 5 V. Un « 1 » à 3,3 V est hors spécification
d'une entrée HC en 5 V : ça marche presque toujours, à tester.

## 3. Rafraîchissement et images par seconde

- **Balayage des panneaux** (DMA, sans le processeur) : 95 à 171 Hz en 8 bits à 20 MHz, environ 114 Hz si la PSRAM
  impose 13 MHz. Le pilote réduit la précision des nuances sombres pour tenir la fréquence demandée.
- **Images par seconde du contenu** : dessiner les 12 288 pixels prend environ 6 à 9 ms en SRAM, 10 à 20 ms en
  PSRAM (estimations, aucune mesure publiée). La boucle ESPHome tourne toutes les 16 ms : **30 à 50 fps** visés.
- **Tâche dédiée** (composant externe) : rythme régulier et jusqu'à environ 60 fps en PSRAM. `flip_buffer()` ne
  bascule qu'en fin de balayage et n'attend pas : au plus une image tous les 2 balayages, et jamais deux bascules
  dans le même balayage. Optionnel.

## 4. Panneaux

- **Compatibles** : balayage 1/16 (`STANDARD_TWO_SCAN`) ou 1/8 (`SCAN_1_8_32PX_*`) ; puces GENERIC, FM6126A,
  ICN2038S, FM6124, MBI5124, DP3246.
- **Incompatibles** : 64×32 en balayage 1/4 ; puces PWM à mémoire (ICN2153, MBI5153, DP5125…).
- Déclarer `e_pin` même en 1/16 (le pilote la tient au niveau bas ; sur la Waveshare, sinon l'entrée flotte).
- Panneau de conception : **Adafruit 5036** (modèle 3D disponible, 160 × 80 × 17,5 mm, 6 inserts M3). Le panneau
  commandé n'est pas choisi ; voir `docs/fr/hardware/panel-p2.5-64x32/specs.md`.

## 5. Alimentation

- Panneau P2,5 64×32 (Waveshare) : 12 W maximum, soit 2,5 A en plein blanc à pleine luminosité.
- Avec l'acrylique fumé à 21 % de transmission (PLEXIGLAS GS Grey 7C83), la luminosité doit monter :

| Contenu | Puissance estimée (6 panneaux) |
|---|---|
| Texte sur fond noir | ~10 à 12 W |
| Graphiques colorés | ~17 à 27 W |
| Image très claire, pleine luminosité | **~40 W (8 A)** |
| Plein blanc, pleine luminosité (à interdire par le firmware) | 72 W (15 A) |

- **Molex de l'alimentation du PC** : environ 8 à 10 A par câble ; SATA exclu (~4,5 A). Deux câbles conseillés,
  de la **même marque** que l'alimentation. L'afficheur ne s'allume qu'avec le PC.
- **LP-16 4 pôles** en entrée : deux paires +5 V / GND, soit 4 A par broche au pire réaliste.
- **Plafond de luminosité dans le firmware**, pas seulement une valeur par défaut. Luminosité réglée depuis
  Home Assistant selon l'heure ou la lumière ambiante.

## 6. Boîtier

Style **D** retenu (rétro / militaire, cadre kaki arrondi), étudié dans la maquette Blender (`design/blender/`).
Le boîtier a ensuite été conçu dans Fusion sur les dalles reçues ; sa description technique est dans
`docs/fr/enclosure.md`. En bref (2026-12-09) :

- façade : acrylique fumé de 3 mm à 21 % de transmission (PLEXIGLAS GS Grey 7C83), en un seul morceau, directement
  contre les LED, sans grille alvéolée ;
- cadre 502 × 182 × 48 en 4 pièces (coupes à ±80, toutes ≤ 250 × 250 mm pour la U1), jonctions invisibles :
  languettes moulées, clés en queue d'aronde glissées par l'arrière, rainure en V en façade ;
- dalles vissées au fond par leurs 4 inserts d'angle (CHC M3×12 dans des puits), liées entre elles par des
  barrettes emmanchées dans leurs bossages vides ;
- fond en 3 pièces, fixé par FHC M3×12 sur inserts, 2 trous de serrure pour l'accrochage mural ;
- LP-16 sur une plaque à bossage du flanc droit, connecteur vers le bas.
