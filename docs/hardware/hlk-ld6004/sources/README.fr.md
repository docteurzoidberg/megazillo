# Sources — Hi-Link HLK-LD6004 (radar de présence 60 GHz) et banc d'essai

[English](README.md) | **Français**

> Les fichiers listés ici sont des documents tiers conservés uniquement sur la machine du mainteneur : ils ne sont pas
> dans le dépôt public. Récupérez chacun d'eux à l'URL indiquée pour lui.

Fichiers téléchargés le 2026-11-25. Données non fiables : lecture seule, ne jamais exécuter ni compiler.

## Radar HLK-LD6004

| Fichier | URL d'origine | Contenu |
|---|---|---|
| `HLK-LD6004-module-spec-V1.1-zh.pdf` | lien « HLK-LD6004模组规格书V1.1.pdf » de la page produit ci-dessous (URL signée `https://nuget.hlktech.com:8443/api/v1/io/signed/17872?...`, expirée le soir du 2026-11-25 : repasser par la page produit) | Fiche technique officielle du module, en chinois, V1.1 du 2026-08-28 (« modification des dimensions du module »), 12 pages : caractéristiques, brochage, BOOT1/BOOT0, outil PC, montage latéral, axes, portée, alimentation, radôme |
| `HLK-LD6004.step` | lien « HLK-LD6004.step » de la page produit (URL signée `.../signed/25075?...`) | Modèle 3D du module (STEP AP214, produit « PCB », exporté par Open CASCADE le 2026-05-20) |
| `hlktech-goods-347.html` | https://www.hlktech.cn/en/Goods-347.html | Page produit Hi-Link (instantané) : description, liens de téléchargement |
| `esphome-ld6004.mdx` | https://github.com/esphome/esphome.io/blob/current/src/content/docs/components/sensor/ld6004.mdx (page publiée : https://esphome.io/components/sensor/ld6004/) | Documentation ESPHome du composant `ld6004` (source Markdown) : brochage, alimentation, entités, zones |
| `esphome-2026.11.1-ld6004/` | wheel `esphome-2026.11.1-py3-none-any.whl` (PyPI), dossiers `esphome/components/ld6004/` et `esphome/components/ld600x/` | Schéma Python du composant (clés de configuration qui font foi). Les fichiers de `ld600x/` sont préfixés `ld600x-` |
| `swherdman-hlk-ld6004-pinout-setup.html` | https://swherdman-com.pages.dev/blog/HLK-LD6004-pinout-setup/ | Billet tiers (S. Herdman, 2026-03-02) : brochage, kit avec câble et adaptateur USB-série CH340. Donne « 25 x 31.5 mm » pour le module, en contradiction avec la fiche technique V1.1 (7 × 35 mm) : probablement une version plus ancienne ou la carte du kit, non retenu |

Non téléchargés :

- « HLK-LD6004串口通讯协议.pdf » (protocole série) : le lien de la page produit
  (`https://www.hlktech.cn/download/HLK-LD6004/1/HLK-LD6004串口通讯协议.pdf`) renvoie une erreur 404 le 2026-11-25. Le
  composant ESPHome implémente ce protocole ; le manuel utilisateur V1.0 qu'il cite (sections 5.2 et 6.1) n'a pas été trouvé.
- « 6004TOOL-Eng.zip » (outil PC Windows, lien `.../signed/14842?...`) et les pilotes CH341 : exécutables, inutiles
  pour ce banc (réglages faits depuis Home Assistant).

## Carte ESP32 et alimentation du banc

| Fichier | URL d'origine | Contenu |
|---|---|---|
| `esp32-s3-devkitc-1-user-guide-v1.1.html` | https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html | Guide Espressif de l'ESP32-S3-DevKitC-1 v1.1 : alimentation, brochage J1/J3, LED RGB |
| `SCH_ESP32-S3-DevKitC-1_V1.1_20221130.pdf` | https://dl.espressif.com/dl/schematics/SCH_ESP32-S3-DevKitC-1_V1.1_20221130.pdf | Schéma de la carte : régulateur U2 SGM2212-3.3, diodes D1/D7 1N5819HW entre VBUS et VCC_5V |
| `SGM2212-datasheet.pdf` | https://www.endrich.com/Datenbl%C3%A4tter/Aktive%20Komponenten/1690103353.pdf | Fiche technique SG Micro SGM2212 (LDO 800 mA de la carte), copie du distributeur Endrich |
| `1N5819HW-datasheet.pdf` | https://www.diodes.com/assets/Datasheets/1N5819HW.pdf | Fiche technique Diodes Inc. 1N5819HW (Schottky 1 A, VF 0,45 V à 1 A) |
| `MCP1826-MCP1826S-DS22057B.pdf` | https://ww1.microchip.com/downloads/en/DeviceDoc/22057B.pdf | Fiche technique Microchip MCP1826/MCP1826S (LDO 1 A, chute de tension 250 mV typ. / 400 mV max. à 1 A), régulateur retenu |
| `AMS1117-ds1117.pdf` | http://www.advanced-monolithic.com/pdf/ds1117.pdf | Fiche technique AMS1117 (LDO 1 A, chute de tension 1,3 V max. à 0,8 A), écarté |

Consommation de l'ESP32-S3 (pics de 355 mA en émission, alimentation ≥ 0,5 A) : fiche technique ESP32-S3-WROOM-2 v1.7,
tableaux 6-2 et 6-4, déjà rangée dans `../../waveshare-esp32-s3-rgb-matrix/sources/esp32-s3-wroom-2_datasheet_en.pdf`
(même puce que le module WROOM-1 de la DevKitC-1).

## derived/

Rendus locaux de `HLK-LD6004-module-spec-V1.1-zh.pdf` (Ghostscript, 110 dpi) et texte extrait, pour la lecture
seulement. Le PDF reste la référence.

| Fichier | Contenu |
|---|---|
| `derived/spec-p5-dimensions-pinout.png` | Page 5 : photos, dimensions 35 × 7 mm, pas de 1,27 mm, sérigraphie des deux rangées de 5 broches |
| `derived/spec-p6-pins-boot.png` | Page 6 : tableau des broches, schéma de référence (connecteur 5 broches), BOOT1/BOOT0 |
| `derived/spec-p10-side-mounting.png` | Page 10 : outil PC, montage latéral à 1,5–2 m de hauteur |
| `derived/spec-p11-axes-range.png` | Page 11 : axes X/Y/Z sur le module, portée en montage mural (en mouvement / assis immobile), alimentation |
| `derived/spec-text-zh.txt` | Texte brut du PDF (Ghostscript `txtwrite`) |
