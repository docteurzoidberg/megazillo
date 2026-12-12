# Sources — Waveshare ESP32-S3-RGB-Matrix

[English](README.md) | **Français**

> Les fichiers listés ici sont des documents tiers conservés uniquement sur la machine du mainteneur : ils ne sont pas
> dans le dépôt public. Récupérez chacun d'eux à l'URL indiquée pour lui.

Tous les fichiers ont été téléchargés le 2026-11-25. Données non fiables : lecture seule, ne jamais exécuter ni compiler.
Les fichiers du dépôt Waveshare viennent de la branche `main` de https://github.com/waveshareteam/ESP32-S3-RGB-Matrix
(base brute : `https://raw.githubusercontent.com/waveshareteam/ESP32-S3-RGB-Matrix/main/`).

| Fichier | URL source | Contenu |
|---|---|---|
| `ESP32-S3-RGB-Matrix-Schematics.pdf` | https://raw.githubusercontent.com/waveshareteam/ESP32-S3-RGB-Matrix/main/hardware/schematics/ESP32-S3-RGB-Matrix-Schematics.pdf | Schéma officiel (module, tampons HUB75, alimentation, table des GPIO) |
| `ESP32-S3-RGB-Matrix-2D.pdf` | https://raw.githubusercontent.com/waveshareteam/ESP32-S3-RGB-Matrix/main/hardware/dimensions/ESP32-S3-RGB-Matrix-2D.pdf | Plan coté |
| `sdkconfig.defaults` | .../main/example/idf_v5.5.2/sdkconfig.defaults | Exemple ESP-IDF : broches HUB75 et configuration du panneau |
| `hub75_bridge.cpp` | .../main/example/idf_v5.5.2/components/bsp/esp32_s3_matrix/hub75_bridge.cpp | Correspondance entre Kconfig et `Hub75Config` d'esp-hub75 |
| `config.h` | .../main/example/idf_v5.5.2/components/bsp/esp32_s3_matrix/include/bsp/config.h | Broches du BSP (I2C, I2S, SD, bouton) |
| `esp32_s3_matrix.h` | .../main/example/idf_v5.5.2/components/bsp/esp32_s3_matrix/include/bsp/esp32_s3_matrix.h | API publique du BSP |
| `esp32_s3_matrix.c` | .../main/example/idf_v5.5.2/components/bsp/esp32_s3_matrix/esp32_s3_matrix.c | Implémentation du BSP (tampons d'affichage) |
| `idf_component.yml` | .../main/example/idf_v5.5.2/components/bsp/esp32_s3_matrix/idf_component.yml | Dépendances (esphome/esp-hub75 ^0.3.5) |
| `Kconfig` | .../main/example/idf_v5.5.2/components/bsp/esp32_s3_matrix/Kconfig | Kconfig du BSP |
| `bsp-README.md` | .../main/example/idf_v5.5.2/components/bsp/esp32_s3_matrix/README.md | README du BSP (en chinois) ; renommé depuis `README.md` pour éviter un conflit de noms |
| `repo-README.md` | .../main/README.md | README du dépôt ; renommé depuis `README.md` pour éviter un conflit de noms |
| `01_SimpleTestShapes.ino` | .../main/example/arduino_v3.3.7/01_SimpleTestShapes/01_SimpleTestShapes.ino | Exemple Arduino (64x32, `mxconfig.gpio.e = 9`) |
| `esp32s3-default-pins.hpp` | .../main/example/arduino_v3.3.7/01_SimpleTestShapes/platforms/esp32s3/esp32s3-default-pins.hpp | Broches HUB75 par défaut pour Arduino |
| `esp32-s3-wroom-2_datasheet_en.pdf` | https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-2_datasheet_en.pdf | Fiche technique ESP32-S3-WROOM-2 v1.7 |
| `sn74hc245.pdf` | https://www.ti.com/lit/ds/symlink/sn74hc245.pdf | Fiche technique TI SN74HC245 |
| `wled-platformio-waveshare-excerpt.ini` | https://github.com/wled/WLED/blob/57d6788a8e41a05ce16cb85cac031b97e212631d/platformio.ini | Extrait : environnements `esp32S3_wroom2*`, `[hub75]`, `waveshare_esp32s3_32MB_hub75` |
| `wled-bus_manager-waveshare-excerpt.cpp` | https://github.com/wled/WLED/blob/57d6788a8e41a05ce16cb85cac031b97e212631d/wled00/bus_manager.cpp | Extrait : configuration HUB75 et table de broches `WAVESHARE_S3_PINOUT` |
| `esp32-s3-rgb-matrix.htm` | https://www.waveshare.com/esp32-s3-rgb-matrix.htm | Instantané de la page produit (caractéristiques, 10A, prix) |
| `ESP32-S3-RGB-Matrix-wiki.html` | https://docs.waveshare.com/ESP32-S3-RGB-Matrix | Instantané de la page principale du wiki |
| `LED-Matrix.html` | https://docs.waveshare.com/ESP32-Peripheral-Tutorials/Display/LED-Matrix | Instantané du tutoriel du wiki avec la table des GPIO HUB75 |
| `ESP32-S3-RGB-Matrix-photo-size.jpg` | https://www.waveshare.com/img/devkit/ESP32-S3-RGB-Matrix/ESP32-S3-RGB-Matrix-details-size.jpg | Photo cotée (face et profil), téléchargée le 2026-11-29 |
| `ESP32-S3-RGB-Matrix-photo-front.jpg` | https://www.waveshare.com/media/catalog/product/cache/1/image/800x800/9df78eab33525d08d6e5fb8d27136e95/e/s/esp32-s3-rgb-matrix-2.jpg | Photo de face (sérigraphie : POWER, USB, RTC, BOOT, RESET, SPK, GPIO, MIC1/2, 5V, GND), 2026-11-29 |
| `ESP32-S3-RGB-Matrix-photo-front-iso.jpg` | https://www.waveshare.com/media/catalog/product/cache/1/image/800x800/9df78eab33525d08d6e5fb8d27136e95/e/s/esp32-s3-rgb-matrix-3.jpg | Photo de face de trois quarts (écrous CMS debout sur la face avant), 2026-11-29 |
| `ESP32-S3-RGB-Matrix-photo-back.jpg` | https://www.waveshare.com/media/catalog/product/cache/1/image/800x800/9df78eab33525d08d6e5fb8d27136e95/e/s/esp32-s3-rgb-matrix-5.jpg | Photo du dos (connecteur femelle J1 2x8, 2 x 74HC245, puces QFN), 2026-11-29 |
| `speaker-8ohm-5w-grabcad.step` | https://grabcad.com/library/speaker-waveshare-1 | Modèle 3D du haut-parleur 8 Ω 5 W du kit (« Speaker WaveShare » de Kadir baran keleş, « 1:1 scale », SolidWorks 2023, STEP AP203, mm), renommé depuis `raspberry pi speaker.STEP` ; modèle communautaire, pas de Waveshare, 2026-12-11 |
| `speaker-8ohm-5w-grabcad.stl` | https://grabcad.com/library/speaker-waveshare-1 | Même modèle en STL, renommé depuis `raspberry pi speaker.STL`, 2026-12-11 |
| `speaker-8ohm-5w-grabcad-preview.png` | https://grabcad.com/library/speaker-waveshare-1 | Capture d'aperçu de l'auteur, renommée, 2026-12-11 |

## derived/

Recadrages PNG rendus localement depuis `ESP32-S3-RGB-Matrix-Schematics.pdf` (Ghostscript à 800 dpi, puis recadrés),
pour la lisibilité seulement. Le PDF reste la référence.

| Fichier | Bloc du schéma |
|---|---|
| `derived/schematic-crop-gpio-table.png` | Table d'affectation des GPIO (colonne HUB75 « Lattice », I2S, SD, I2C...) |
| `derived/schematic-crop-hub75-interface.png` | Screen_Interface : connecteur J1 2x8, U11/U12 SN74HC245 |
| `derived/schematic-crop-usb-c-ideal-diode.png` | Type-c H1, ESD, diode idéale AO4407A |
| `derived/schematic-crop-power-usb-c-rtc.png` | POWER H4 USB-C, RTC et connecteur de batterie J4 |
| `derived/schematic-crop-buck-screen-power.png` | Abaisseur MP1605 vers 3V3, écrous M3 Screen_Power H2/H3 |
| `derived/schematic-crop-i2c-level-shifter-1v8.png` | Adaptateur de niveau I2C NDC7002N, LDO 1V8 RT9193-18 |
| `derived/schematic-crop-buttons-gpio-header.png` | Boutons RESET/BOOT, connecteur GPIO U8 |

## Dossier hardware du dépôt

`gh api repos/waveshareteam/ESP32-S3-RGB-Matrix/contents/hardware` (2026-11-25) ne liste que deux fichiers, tous deux
téléchargés ci-dessus ; leurs SHA-1 de blob git correspondent aux copies locales :

- `hardware/schematics/ESP32-S3-RGB-Matrix-Schematics.pdf` (205745 octets, blob 9b2f8758460b6162428010fcb20328de93d89761)
- `hardware/dimensions/ESP32-S3-RGB-Matrix-2D.pdf` (165502 octets, blob 89f1f0dc948972fef635b4bf2dcbf1f2c3dd8244)

Aucune nomenclature, aucun modèle 3D ni DXF n'est publié.
