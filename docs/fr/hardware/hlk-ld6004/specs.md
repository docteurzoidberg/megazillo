# Hi-Link HLK-LD6004 (radar de présence 3D 60 GHz) — fiche technique

[English](../../../hardware/hlk-ld6004/specs.md) | **Français**

Recherche du 2026-11-25, pour le banc d'essai `docs/fr/presence-radar-test.md` : un radar posé au mur au centre du
bureau, dans son propre boîtier avec sa propre alimentation, qui doit voir une ou deux personnes assises côte à côte
à 1–2 m. Composant ESPHome `ld6004` (ESPHome ≥ 2026.11).

Légende de confiance :
- **[officiel]** : fiche technique Hi-Link (`HLK-LD6004-module-spec-V1.1-zh.pdf`, en chinois, traduite par moi) ou
  datasheet du fabricant d'un composant.
- **[ESPHome]** : documentation ou code source du composant ESPHome `ld6004` (2026.11.1), qui implémente le protocole
  série de Hi-Link.
- **[tiers]** : autre source (blog, revendeur).
- **[déduction]** : déduit par moi d'une ou plusieurs sources, non écrit tel quel dans ces sources.

Les fichiers cités sont dans `docs/hardware/hlk-ld6004/sources/` (voir `docs/hardware/hlk-ld6004/sources/README.md`) ; les pages utiles de la fiche sont rendues en PNG
dans `docs/hardware/hlk-ld6004/sources/derived/`.

## Tableau récapitulatif

| Élément | Valeur | Confiance / source |
|---|---|---|
| Puce | ADT6101P : émetteur-récepteur 57–64 GHz, antenne 2T2R en boîtier (AIP), Cortex-M3, 1 Mo de flash | [officiel] fiche §1 |
| Fréquence | 58–64 GHz (FMCW) | [officiel] fiche §4.3 |
| Puissance d'émission / gain d'antenne | 12 dBm typ. / 4 dBi typ. | [officiel] fiche §4.3 |
| Ouverture (−3 dB) | ±60° en horizontal et en vertical | [officiel] fiche §2, §4.3 |
| Cibles suivies | 3 personnes au plus, coordonnées X/Y/Z, vitesse (indice Doppler) | [officiel] fiche §2 ; [ESPHome] |
| Portée en montage latéral | 0 à 6 m ; personne assise immobile ≈ 4,5 m dans l'axe, ≈ 3 m vers ±60° | [officiel] fiche §4.1 ; valeurs « assis » lues sur le graphique p. 11 [déduction] |
| Précision en distance | ≈ 0,4 m | [officiel] fiche §4.1 |
| Taux de reconnaissance | 95 % typ. | [officiel] fiche §4.1 |
| Montage | plafond (« top ») ou mur (« side »), choix par commande ; hauteur murale conseillée 1,5–2 m | [officiel] fiche §2, §6.4 et schéma p. 10 |
| Alimentation | 3,1–3,5 V (3,3 V typ.), **source ≥ 1 A**, **ondulation ≤ 50 mV**, convertisseur à découpage ≥ 2 MHz | [officiel] fiche §4.2, §6.1, §7 |
| Courant | 135 mA typ. (2T2R permanent), 600 mA max. ; mode basse consommation : 2,5 mA en moyenne sans personne | [officiel] fiche §4.2, §6.2 5) 6) |
| Niveaux logiques | 3,3 V | [officiel] fiche §6.1 |
| Liaison série | UART0, 115200 bauds, 8 bits, sans parité, 1 stop | [officiel] fiche §6.1 ; [ESPHome] (valeurs imposées) |
| Sortie OUT (P20) | niveau haut quand quelqu'un est dans une zone de détection (par défaut), configurable | [officiel] fiche §5.2, §6.2 10) |
| Démarrage | **BOOT1 doit être au niveau bas** au démarrage ; BOOT0 haut (rappel interne) = démarrage sur la flash du module | [officiel] fiche §5.4 |
| Dimensions | 35 × 7 mm, deux rangées de 5 broches au **pas de 1,27 mm** aux extrémités | [officiel] fiche §2, §5.1 (V1.1 « modification des dimensions ») |
| Température | −20 à 85 °C (fonctionnement) | [officiel] fiche §4.2 |
| Zones | 4 de détection, 4 d'interférence (masques), 4 de séjour (« dwell »), gardées hors tension | [officiel] fiche §6.2 ; [ESPHome] |
| Mise à jour du firmware radar | outil Hi-Link à part ; ESPHome ne met pas le radar à jour | [officiel] fiche §6.3 ; [ESPHome] |

## 1. Brochage

**Fiche V1.1 (dessin « 模块引脚图 », p. 5, côté antenne) :**

```
 rangée gauche            rangée droite
   GND    o                  o  3V3
   SWCLK  o                  o  GND
   SWDIO  o   [puce AIP]     o  RX   (RX0, UART0)
   BOOT1  o                  o  TX   (TX0, UART0)
   3V3    o                  o  OUT  (P20, aussi UART2 TX)
```

- Le schéma de référence (§5.3) ne câble que la **rangée droite** : connecteur 5 broches 3V3, GND, RX0, TX0, OUT.
  [officiel]
- §5.4 : « BOOT1 et BOOT0 ont tous deux un rappel au niveau haut dans le module. **Avant le démarrage du module,
  BOOT1 doit être relié au niveau bas.** » BOOT1 est sur la rangée gauche ; BOOT0 n'est pas sorti. [officiel]
- SWCLK / SWDIO : débogage seulement. [officiel]

**Incohérences entre sources, à trancher sur le module reçu (sérigraphie) :**

- La documentation ESPHome numérote 10 broches : 1 = 3.3V, 2 = TX2 (OUT), 3 = RX0, 4 = TX0, **5 = RST** (reset actif
  bas, rappel interne), 6 = GND, 7 = 3.3V, 8 = SWCLK, 9 = SWDIO, 10 = GND, sans BOOT1. Elle cite le manuel utilisateur
  V1.0, introuvable aujourd'hui. [ESPHome]
- Le tableau §5.2 de la fiche V1.1 liste 9 broches sans numéro ni RST ni BOOT1, alors que le dessin montre BOOT1, et le
  tableau §5.4 donne « BOOT1 = Pin8, BOOT0 = Pin12 », numéros qui ne correspondent à aucun des deux brochages.
  [officiel]
- **Conclusion [déduction]** : le brochage a changé entre versions du module (la V1.1 de la fiche dit « modification des
  dimensions ») ; on se fie à la **sérigraphie** de l'exemplaire reçu. Relier BOOT1 à GND ne peut pas nuire (c'est le
  niveau exigé) et évite un démarrage sur le mauvais périphérique.

## 2. Repère et montage

- Repère lié au module, origine au radar, en mètres. Dessin « 方向标识 » (p. 11) : **X** le long du grand côté, **Z**
  le long du petit côté, **Y** sort de la face antenne vers la pièce. [officiel] ; même description côté ESPHome :
  « monté au mur, grand côté horizontal : X gauche/droite, Y profondeur, Z hauteur ». [ESPHome]
- Sur ce dessin, vu de face (côté antenne, rangée SWD/BOOT1 à gauche, sérigraphie lisible), **X+ pointe vers la gauche
  de l'observateur** et Z+ vers le haut. [déduction, lecture du dessin] : à vérifier en premier lors du test (une
  personne à gauche du bureau doit lire X > 0).
- Le réglage `installation_mode` (top / side) doit correspondre au montage. [ESPHome]
- Zone de détection par défaut : 6 × 4 m (« Reset Detection Area » la rétablit). [officiel] §6.2 18)
- Hors des zones de détection, le module voit toujours les cibles (coordonnées publiées), mais OUT ne passe au niveau
  haut que pour une cible dans une zone de détection ; une cible dans une zone d'interférence ne déclenche rien.
  [officiel] §6.2
- Plage Z globale : « le radar est l'origine, donc Z min = 0 » (§6.2 20) : la phrase vise visiblement le montage au
  plafond ; en montage mural les personnes assises sont **sous** le radar (Z < 0). [déduction] Lire la valeur avec
  **Get Z Range** avant d'y toucher.

## 3. Réglages (outil Hi-Link, repris par ESPHome)

| Réglage | Effet | Source |
|---|---|---|
| Sensibilité `low` / `medium` / `high` | `low` ne détecte que le mouvement | [officiel] §6.2 13) ; [ESPHome] |
| Vitesse de déclenchement `fast` / `medium` / `slow` | délai entre la détection et le déclenchement : 0,5 / 1 / 5 s | [officiel] §6.2 14) |
| Temporisation (`hold_delay`) | durée de maintien de la présence après détection, 0–65535 s | [officiel] §6.2 3) ; plage [ESPHome] |
| Durée de vie en zone de séjour (`dwell_lifetime`) | compteur = secondes × 20 (défaut 300 = 15 s). Zones « à signal faible » (lit, cloison vitrée) : la cible est gardée tant qu'elle produit encore quelques points. Indépendante de `hold_delay` | [officiel] §6.2 4) ; défaut [ESPHome] |
| Intervalle de sortie (`output_interval`) | une trame toutes les N trames de 50 ms (défaut 1 = 50 ms) | [officiel] §6.2 5) ; [ESPHome] |
| Mode de travail | normal, basse consommation (1T1R sans personne, 2T2R après un mouvement), radar coupé avec P20 haut ou bas, forte réflectivité (« pièce avec beaucoup de métal ») | [officiel] §6.2 6)–9) |
| Mode P20 | présence haut (défaut) / bas, constant haut / bas, impulsion 500 ms haut / bas | [officiel] §6.2 10) |
| Génération auto des interférences | installé, **pièce vide**, sources de perturbation allumées : le module masque les points parasites | [officiel] §6.2 15) |
| Remise à zéro « personne absente » | force l'état absent (utile en essai avec une longue temporisation) | [officiel] §6.2 19) |

Les zones et réglages sont gardés hors tension (« 掉电保存 »). [officiel] §6.2

**Côté ESPHome** [ESPHome] : les positions X/Y/Z et l'indice Doppler sont limités par défaut à 1 mise à jour par seconde
(`throttle_with_priority: 1s` + répétition après 1 s) ; donner ses propres `filters:` remplace ces défauts. Un
emplacement `target_N` reste à la même personne tant qu'elle est suivie sans interruption ; deux personnes très proches
peuvent fusionner en une cible. Le flux de nuage de points est lourd à 115200 bauds.

## 4. Alimentation : ce qu'il faut retenir

- Exigences Hi-Link (§7, répétées §6.1) : « le module est très exigeant sur l'alimentation : 3,1–3,5 V, ondulation
  ≤ 50 mV, courant ≥ 1 A ; avec une alimentation à découpage, fréquence ≥ 2 MHz ». [officiel]
- **Le 3V3 d'une carte de développement ne convient pas** [déduction] : sur l'ESP32-S3-DevKitC-1 v1.1, le 3V3 vient
  d'un SGM2212-3.3 (U2) [officiel, schéma Espressif] donné pour **800 mA** [officiel, datasheet SG Micro], qui alimente
  déjà l'ESP32-S3 (pointes de 355 mA en émission Wi-Fi 802.11b, alimentation recommandée ≥ 0,5 A [officiel, datasheet
  ESP32-S3-WROOM-2 v1.7, même puce, rangée dans `docs/hardware/waveshare-esp32-s3-rgb-matrix/sources/`]). 600 + 355 mA dépassent
  800 mA, et la marge de 1 A demandée par Hi-Link n'y est pas.
- Régulateur retenu pour le banc : LDO **MCP1826S-3302** (Microchip, TO-220-3 : 1 = VIN, 2 = GND/languette,
  3 = VOUT) : 1 A, chute 250 mV typ. / 400 mV max. à 1 A, stable avec 1 µF céramique en sortie, PSRR 60 dB à 100 Hz.
  [officiel, datasheet DS22057B] Un LDO n'a pas de fréquence de découpage : l'exigence ≥ 2 MHz ne le concerne pas.
  [déduction]
- AMS1117-3.3 écarté : chute garantie 1,3 V max. à 0,8 A [officiel, datasheet AMS] ; derrière la diode 1N5819HW de la
  DevKitC (0,45 V à 1 A [officiel, datasheet Diodes]) et un 5 V USB à 4,75 V, il reste ≈ 3,0 V, sous le minimum de
  3,1 V. [déduction]

## 5. Radôme (pour le futur boîtier)

[officiel] §8 : matériau à faible permittivité et faibles pertes, surface lisse, épaisseur uniforme. Épaisseur
T = N · c / (2 f √εr) ; distance antenne – face intérieure du capot d = N · c / (2 f), soit **N × 2,5 mm** à 60 GHz.
Tableau Hi-Link : polycarbonate εr 2,9, ABS 2,0–3,5, PEEK 3,2, PTFE 2, PMMA 2,6, verre 5,75, PE 2,3, PBT 2,9–4,0.
PLA et PETG n'y figurent pas : leur εr (≈ 2,6–3,1 selon la littérature, non sourcé ici) est à vérifier avant de dessiner
le capot. [déduction] Pour le banc d'essai : rien devant la face antenne (un ruban adhésif ou un capot fin pour le
maintien seulement).

## 6. Points non résolus

- Brochage exact de l'exemplaire acheté (RST ou BOOT1 sur la rangée gauche) : voir la sérigraphie.
- Protocole série officiel : lien Hi-Link en 404 le 2026-11-25 ; seul le code ESPHome en fait foi ici.
- Valeurs par défaut du module (temporisation, sensibilité, vitesse, zones 1 à 3) : à relire avec les boutons
  **Get …** au premier démarrage et à noter.
- Contenu exact des zones de détection 1 à 3 après « Reset Detection Area », et comportement d'une zone de taille nulle :
  non documentés.
