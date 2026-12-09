# Fonctions optionnelles : étude

[English](../optional-features.md) | **Français**

État au 2026-11-25 : **étude, rien n'est codé ni commandé.** Ce document rassemble les fonctions qu'on pourrait
ajouter à Megazillo en option, ce que le matériel permet, et les choix déjà faits avec l'utilisateur. Une fonction
optionnelle est un bloc facultatif du YAML : absente, elle n'est pas compilée ; présente, le simulateur la lit dans
le même YAML et l'imite (comme la lumière E1.31).

## 1. Ce que permet le contrôleur

### Waveshare ESP32-S3-RGB-Matrix (contrôleur retenu)

Fiche : `docs/fr/hardware/waveshare-esp32-s3-rgb-matrix/specs.md`.

- **Composants embarqués**, accessibles par le firmware sans rien brancher : micro (ES7210), sortie haut-parleur
  (ES8311 + connecteur PH2.0), température et humidité (SHTC3), accéléromètre (QMI8658), horloge sur pile
  (PCF85063), carte microSD. Le bus I2C de la carte (IO47/48) n'est sorti sur aucun connecteur. [officiel] schéma
- **Seules broches libres sorties : connecteur U8** (1 = IO45, 2 = IO46, 3 = 3V3, 4 = GND, SH1.0 d'après la nappe
  livrée). L'ESP32-S3 route I2C ou UART sur n'importe quelle broche : U8 peut porter **un bus I2C à nous** (ou un
  UART), donc plusieurs modules I2C. [officiel] + [déduction]
- **Limites de U8** :
  - IO46 est une broche de démarrage : une résistance de rappel I2C (ou la ligne TX d'un module UART) tire IO46 vers
    le haut. Le démarrage normal et l'OTA restent intacts, mais on ne peut plus entrer en mode de téléchargement par
    le bouton BOOT (datasheet WROOM-2, §4.1). [officiel] + [déduction]
  - 3,3 V seulement.
  - Ordre des broches inverse de Qwiic / STEMMA QT : une nappe Qwiic branchée telle quelle mettrait la masse sur
    IO45. [déduction]
- **Alimentation de la carte** : en plus des deux USB-C, les écrous M3 H2 (+5 V) et H3 (GND), donnés par Waveshare
  comme sortie vers les dalles, sont reliés directement au 5 V de la carte et peuvent servir d'entrée (non documenté
  par Waveshare). Petit fusible sur la branche, rien sur l'USB-C H4 dans ce cas, courant des dalles hors de la carte.
  Détails : fiche, §4. [officiel] schéma + [déduction]

### Pont I2C → UART (si un module UART devait aller sur U8)

ESPHome gère les ponts WeiKai (`wk2132_i2c`, etc.) : ils créent des UART que les composants radar acceptent par
`uart_id` (YAML d'essai validé par `esphome config`). **Défaut constaté dans le code** (`weikai.cpp`, 2026.10.1 et
2026.11.1) : la partie fractionnaire du diviseur vaut toujours 0. Avec le quartz habituel de 14,7456 MHz, seules les
vitesses qui divisent exactement 921 600 marchent (115 200 oui ; 256 000, vitesse par défaut du LD2410, devient
307 200). Sans objet avec le choix ci-dessous (capteurs hors du boîtier).

## 2. Architecture retenue : capteurs sur un ESP secondaire

Les capteurs optionnels vont **hors du boîtier, sur un second ESP32** (C3, C6 ou S3, à choisir) avec son propre
ESPHome. Il n'impose rien au contrôleur de l'afficheur (broches, boucle de rendu) et peut fonctionner seul.

**Décision de l'utilisateur (2026-11-25), pour le prototype** : un **boîtier capteurs séparé** du boîtier de
Megazillo, avec **sa propre alimentation**, posé **sur le mur, au centre du bureau** (les deux places sont alors
symétriques de part et d'autre de l'axe du radar). L'intégrer plus tard dans le boîtier de Megazillo reste une
évolution possible, **hors du prototype actuel** : voir § 2.1.

```
                     ┌─────────────────────┐
  radar LD6004 ─────►│                     │── packet_transport ──► Megazillo
  (autres capteurs) ►│   ESP secondaire    │   (UDP ou ESP-NOW,     (animations)
                     │   (ESPHome + API)   │    quelques ms)
                     │                     │── API native ────────► Home Assistant
                     └─────────────────────┘                        (automatisations)
```

- **Vers Megazillo : `packet_transport`** (présent dans ESPHome 2026.10, transports `udp` et `espnow`, chiffrement
  possible). Un appareil y partage ses capteurs avec un autre ; l'envoi part à chaque nouvelle valeur. Latence de
  quelques millisecondes, sans passer par HA.
- **Vers HA : l'API native de l'ESP secondaire**, comme tout appareil ESPHome. Toutes ses entités (présence, zones,
  nombre de personnes, luminosité…) restent disponibles pour les automatisations.
- **Entité par entité** : les positions X/Y (20 par seconde) passent en `internal: true`, envoyées seulement à
  Megazillo, pour ne pas remplir l'historique de HA. Présence, zones et compte de personnes vont à HA.
- **Repli possible par HA** (capteurs importés dans Megazillo par `homeassistant`) : ça marche, mais avec 150 à
  300 ms de délai irrégulier et des dizaines d'écritures par seconde dans l'historique. [estimation]


### 2.1 Intégration future dans le boîtier de Megazillo (évolution, pas pour le prototype)

Ce qu'il faut garder en tête pour ne pas fermer la porte, sans rien changer au prototype :

- **Garder le capteur indépendant du contrôleur de l'afficheur** : même intégré, il resterait un ESP secondaire
  dans le boîtier (même firmware, même `packet_transport`), simplement alimenté par la distribution 5 V du boîtier
  avec son régulateur 3,3 V dédié. Megazillo ne verrait aucune différence. Autre possibilité : radar directement
  sur U8 de la Waveshare en UART (115 200 bauds, sans pont), au prix des limites de U8 (§ 1) et du bus I2C.
- **Vue du radar** : jamais derrière les dalles. Il faudrait une fenêtre dans le cadre (ou une
  zone de l'acrylique hors des dalles). L'atténuation de l'acrylique fumé à 60 GHz est à mesurer. [à vérifier]
- **Position** : intégré, le radar serait à la hauteur et à l'aplomb de l'afficheur, plus forcément au centre du
  bureau : les zones et la calibration seraient à refaire.
- **Bruit** : le balayage HUB75 tout près du radar est à essayer avant d'intégrer.

## 3. Présence et position : radar HLK-LD6004 (choix)

### Le besoin

Savoir si l'utilisateur et/ou sa femme sont **assis au bureau**, même immobiles, et savoir quand ils sont partis ;
donner leur position aux animations de l'afficheur. Le bureau est contre le mur de l'afficheur ; le capteur sera sur
ce mur, au-dessus des écrans du PC, à **1 à 2 m** des personnes, assises côte à côte (60 à 80 cm d'écart). Un seul
radar si possible.

### Choix : un seul LD6004 (60 GHz)

D'après la doc ESPHome (`ld6004.mdx`, dépôt esphome.io) [officiel] :

| Besoin | LD6004 |
|---|---|
| Présence immobile | « detects moving people up to about 6 m straight ahead, and motionless people at a shorter distance » (distance non chiffrée). `sensitivity` : `medium` ou `high` (`low` ne détecte que le mouvement). |
| Départ | `hold_delay` (0 à 65 535 s) ; zones d'exclusion pour ventilateurs, rideaux, climatisation ; bouton `auto_interference`. |
| Place par place | 4 zones de détection, chacune avec son capteur de présence (`detection_area_0` à `_3`). |
| Positions | jusqu'à 3 personnes en X/Y/Z, une trame toutes les 50 ms (`output_interval`). Précision ≈ 0,4 m. |
| Liaison | UART 115 200 bauds imposés, logique 3,3 V. |

**Configuration prévue** : `installation_mode: side`, boîtier capteurs sur le mur au centre du bureau, au-dessus des
écrans, légèrement incliné vers les bustes ;
**zone 0 = place gauche, zone 1 = place droite** ; zones d'exclusion apprises pièce vide ; `z_min` / `z_max` pour
ignorer le sol et le dessus du bureau.

```
                         mur
 ════════════════════════════════════════════════════
      [ Megazillo ]     ▼ boîtier capteurs, au centre du bureau
        [ écran ]         (LD6004 au-dessus des écrans, incliné vers le bas)
 ┌──────────────────────────────────────────────────┐
 │                      bureau                      │
 └──────────────────────────────────────────────────┘
      ┌────────────────┐        ┌────────────────┐
      │ zone 0         │        │ zone 1         │   ▲
      │ place gauche   │        │ place droite   │   │ 1 à 2 m
      └────────────────┘        └────────────────┘   ▼
```

Les zones sont préférées au suivi des cibles pour la présence : la doc prévient que deux personnes proches peuvent
fusionner en une cible, et qu'un numéro de cible peut changer ou être repris. Les X/Y restent utiles aux animations
(qui est à gauche, quelqu'un se lève, s'approche).

**Limites connues** [officiel] doc ESPHome :

- précision ≈ 0,4 m (presque la largeur de l'afficheur, 48 cm) : les animations réagissent à la place dans la pièce,
  pas à un geste devant l'écran ;
- alimentation 3,1 à 3,5 V avec **1 A disponible**, ondulation ≤ 50 mV, découpage ≥ 2 MHz s'il y en a un ;
  135 mA en moyenne, 600 mA en pointe : régulateur dédié ;
- module de 35 × 7 mm, broches au pas de 1,27 mm ; BOOT1 doit être bas au démarrage ;
- composant **apparu dans ESPHome 2026.11** : ESPHome local passé en 2026.11.1 le 2026-11-26 ; pas encore de retour
  d'usage ;
- un radar ne sait pas **qui** est assis : convention (« la gauche, c'est moi ») ou croisement dans HA (session du
  PC, téléphone en BLE), à décider ;
- 60 GHz ne traverse ni écran ni métal : vue dégagée sur les bustes obligatoire.

**Essai avant adoption** : banc d'essai et protocole dans `docs/fr/presence-radar-test.md` (ESP de développement +
LD6004, quatre vérifications : immobile seul 5 min, deux côte à côte, temps avant « absent », fausses présences PC
allumé).

### Repli : LD2410 pour la présence, LD6004 pour les positions

Si l'essai montre que la présence immobile du LD6004 ne tient pas à 1-2 m : ajouter un **LD2410** classique sur le
même ESP secondaire. Il distingue mouvement et immobilité, se règle par tranche de 0,75 m (seuils de mouvement et
d'immobilité, mode ingénierie) et c'est le plus éprouvé. La présence finale devient un capteur combiné
`LD2410 présent OU zone LD6004 présente`, avec un délai avant « absent ». Le LD6004 ne sert plus qu'aux positions.
Le reste de l'architecture ne change pas. À vérifier alors : gêne mutuelle entre un radar 24 GHz et un 60 GHz
(a priori faible, bandes différentes) [déduction].

### Radars examinés et écartés

| Radar | Pourquoi pas |
|---|---|
| LD2410 seul | présence très bonne mais pas de position : pas d'animations |
| LD2410S (ESPHome 2026.11) | présence et distance seulement, réglages réduits |
| LD2450 | 3 cibles X/Y éprouvées, mais perd souvent une personne immobile : il faudrait un second radar |
| LD2460 (ESPHome 2026.11) | jusqu'à 5 cibles X/Y, mais pas de capteur de présence dans ESPHome |

## 4. Animations qui réagissent aux personnes

- **Entrée « cibles »** dans la logique commune : positions reçues par `packet_transport`, converties en colonnes de
  l'afficheur (calibration : position et angle du radar par rapport à l'afficheur).
- **Effets** : à imaginer (yeux qui suivent, particules qui fuient, projecteur…). Les positions arrivent à 20 Hz avec
  0,4 m de précision : l'effet lisse ou anticipe entre deux mesures.
- **Miroir** : la carte HA et la page recalculent les images de l'appareil à partir de son état. Pour rester au pixel
  près, Megazillo republie les positions **qu'il a utilisées**, avec le numéro du pas (capteur du genre
  `motion_state`, 5 à 10 par seconde, exclu de l'historique), et la carte les rejoue (elle affiche déjà avec 500 ms
  de retard). Sinon, accepter un miroir approximatif pour ces effets, comme pour le mode stream.
- **Simulateur** : personne fictive (souris devant l'afficheur simulé, ou scénario rejoué).

## 5. Autres fonctions candidates (non décidées)

| Fonction | Matériel | Remarques |
|---|---|---|
| Luminosité automatique | capteur de lumière I2C (VEML7700, BH1750…) | plutôt sur l'ESP secondaire (vue dégagée, pas derrière l'acrylique fumé) ; aussi utile à HA |
| Effets qui réagissent au son | micro ES7210 de la Waveshare | coût du calcul (FFT) à côté du rendu |
| Sons de notification, carillon, voix | ES8311 + haut-parleur (PH2.0) | place du haut-parleur dans le boîtier |
| Limiteur thermique | SHTC3 de la Waveshare | mesure le boîtier chauffé par les LED, pas la pièce |
| Heure sans HA ni Wi-Fi | PCF85063 | |
| Images et GIF sur l'appareil | microSD | |
| Ventilateur piloté | PWM (sur U8 ou via un PCA9685 en I2C) | dépend de la ventilation à valider |
| Boutons, encodeur | extenseur d'E/S I2C (MCP23017…) sur U8, ou ESP secondaire | |
| Carrousel de pages, texte défilant, mode nuit, image envoyée depuis HA, petits jeux originaux | logiciel seul | |

## 6. Suite

1. Banc d'essai du LD6004 (`docs/fr/presence-radar-test.md`), décision LD6004 seul ou repli.
2. Mise à jour d'ESPHome ≥ 2026.11 (accord de l'utilisateur).
3. Boîtier capteurs séparé (décidé) : carte de l'ESP secondaire, alimentation, boîtier imprimé, pose au centre du
   bureau au-dessus des écrans.
4. Choix des autres fonctions de la section 5.
5. Firmware : entrée « cibles », `packet_transport`, republication pour le miroir, effets.
6. Plus tard, en évolution : intégration éventuelle dans le boîtier de Megazillo (§ 2.1).
