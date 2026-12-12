# Waveshare ESP32-S3-RGB-Matrix (SKU 34422) — fiche technique

[English](../../../hardware/waveshare-esp32-s3-rgb-matrix/specs.md) | **Français**

Recherche du 2026-11-25, étude de faisabilité sur papier : 6 dalles HUB75 64x32 P2.5 (scan 1/16) chaînées en
64x192, plateforme ESPHome `hub75` (esp-hub75), dalles alimentées à part par le rail 5 V Molex d'une alimentation PC.

Légende de confiance :
- **[officiel]** : document Waveshare (schéma, dépôt GitHub, page produit, wiki) ou datasheet du fabricant du composant.
- **[tiers]** : source tierce (WLED, ESPHome, revendeur).
- **[déduction]** : déduit par moi d'une ou plusieurs sources, non écrit tel quel dans ces sources.

Les fichiers cités sont dans `docs/hardware/waveshare-esp32-s3-rgb-matrix/sources/` (voir `docs/hardware/waveshare-esp32-s3-rgb-matrix/sources/README.md`). Les extraits du schéma agrandis sont dans
`docs/hardware/waveshare-esp32-s3-rgb-matrix/sources/derived/`.

## Tableau récapitulatif

| Élément | Valeur | Confiance / source |
|---|---|---|
| Module | **ESP32-S3-WROOM-2-N32R16V** (U1) | [officiel] schéma |
| Flash | 32 Mo **octale** (OPI), 1,8 V | [officiel] schéma + datasheet WROOM-2 v1.7 |
| PSRAM | 16 Mo **octale** (OPI), dans le boîtier de la puce, 1,8 V | [officiel] datasheet WROOM-2, tableau 1-1 |
| VDD_SPI | **1,8 V** (fixé par eFuse sur les puces « V ») → GPIO47/48 en 1,8 V | [officiel] datasheet WROOM-2, note 2 du tableau 3-1 |
| GPIO réservés par flash/PSRAM | GPIO26–32 (bus SPI interne) et GPIO33–37 (octal) : non sortis (broches 28–30 du module = NC) | [officiel] datasheet WROOM-2, tableau 3-1 |
| Brochage HUB75 | R1=4, G1=5, B1=6, R2=7, G2=15, B2=16, A=18, B=8, C=3, D=42, E=9, LAT=40, OE=2, CLK=41 | [officiel] 5 sources concordantes (détail plus bas) |
| Tampons HUB75 | 2 × **SN74HC245DBR** (U11, U12), **Vcc = USB_5V**, DIR=GND, OE=GND | [officiel] schéma |
| Niveau de sortie HUB75 | 5 V CMOS (sortie HC à 5 V) | [déduction] du schéma |
| Entrée 3,3 V → HC245 à 5 V | **Hors garantie de la datasheet** (VIH min 3,15 V à Vcc 4,5 V ; ≈3,5 V à 5 V) ; marche en pratique le plus souvent | [déduction] datasheets TI SN74HC245 et WROOM-2 |
| Connecteur HUB75 | **1 seul**, J1 : barrette femelle 2×8 au pas de 2,54 mm (avec détrompeur), au dos de la carte (la carte s'enfiche sur l'entrée de la dalle) | [officiel] schéma + plan 2D |
| Alimentation | 2 × USB-C : H1 (données + alim, via diode idéale AO4407A) et H4 (« POWER », alim seule) ; les deux sur le réseau `USB_5V` | [officiel] schéma |
| Sortie 5 V vers dalles | 2 écrous CMS (H2 = USB_5V, H3 = GND), « 5V power output for LED matrix panels » ; très probablement les 2 trous de fixation du bas | [officiel] schéma + page produit ; trous [déduction] |
| « 10A » | « Maximum Current Rating 10A » (page produit) ; ce que ça couvre n'est pas indiqué | [officiel] page produit ; interprétation [déduction] |
| Fusible / protection | Aucun fusible au schéma ; TVS LTVS16H5.0ET5G sur chaque VBUS ; ESD LESD8LH5.0CT5G sur D+/D− | [officiel] schéma |
| Régulateur 3,3 V | Abaisseur **MP1605GTF-Z** (U4) depuis USB_5V, inductance 1 µH 3,5 A | [officiel] schéma |
| USB | USB natif de l'ESP32-S3 (GPIO19/20), **pas de pont USB-UART** | [officiel] schéma |
| GPIO libres | Connecteur U8 4 broches (SH1.0 d'après la nappe fournie) : 1=IO45, 2=IO46, 3=3V3, 4=GND ; + IO0 (bouton BOOT) | [officiel] schéma + page produit |
| Boutons | Key1 = RESET (EN), Key2 = BOOT (GPIO0) | [officiel] schéma |
| Haut-parleur (kit) | **8 Ω 5 W**, un fourni, sur le connecteur **SPK** (PH2.0 2 broches) ; ni modèle ni cotes publiés ; pièce reçue d'environ **100 × 45 × 21 mm** avec **4 trous de fixation**, même boîtier que le « 8Ω 5W Speaker » vendu par Waveshare pour ses écrans HDMI (99 × 44,5 × 21 mm, 4 trous Ø 6,5 mm, [Tinytronics](https://www.tinytronics.nl/en/audio/speakers/speakers/waveshare-speaker-set-8%CF%89-5w)) ; modèle 3D : modèle communautaire GrabCAD `docs/hardware/waveshare-esp32-s3-rgb-matrix/sources/speaker-8ohm-5w-grabcad.step` (45 × 100 × 21 mm), dans Fusion sous `megazillo/models/speaker_waveshare_8ohm_5W` ; ses formes rondes aux coins (Ø 5 et Ø 6 mm, centres 38 × 93 mm) sont à vérifier sur la pièce. Mesuré à la règle sur la pièce reçue (2026-12-11, approximatif) : trous des oreilles Ø ≈ 6,5, entraxe ≈ 36–38 × 92–93, oreilles à ≈ 9,5 sous la face des membranes | [officiel] page produit (contenu du kit) ; mesuré par le mainteneur le 2026-12-11 ; [tiers] |
| Dimensions | 50,01 × 42 mm, 2 trous M2,5 à 42,54 mm d'entraxe (dont un probablement à +5 V), PCB 1,6 mm, côté face 5,6 mm, côté dos 8,5 mm (barrette J1) | [officiel] plan 2D ; +5 V [déduction] |
| Prix | 24,99 USD (Waveshare, tarifs dégressifs ≈ 24,39 / 24,09 / 23,97 USD) ; Electrokit (SE) 399 SEK TTC, en rupture | [officiel] / [tiers] |

## 1. Module, PSRAM, flash, VDD_SPI, GPIO réservés

**Vérifié :**
- Le schéma (bloc « ESP32_S3 ») indique **U1 = ESP32-S3-WROOM-2-N32R16V**. La page produit et le wiki écrivent
  seulement « ESP32-S3-N32R16 ». [officiel] `docs/hardware/waveshare-esp32-s3-rgb-matrix/sources/ESP32-S3-RGB-Matrix-Schematics.pdf`
- Datasheet ESP32-S3-WROOM-2 v1.7, tableau 1-1 : `ESP32-S3-WROOM-2-N32R16V` = flash 32 Mo (Octal SPI), PSRAM 16 Mo
  (Octal SPI), « This module uses PSRAM integrated in the chip's package ». Température ambiante annoncée pour la
  série −40 à 65 °C (la page produit dit −40 à +85 °C, ce qui ne correspond pas au module). [officiel]
  `docs/hardware/waveshare-esp32-s3-rgb-matrix/sources/esp32-s3-wroom-2_datasheet_en.pdf`
- Même datasheet, note 2 du tableau 3-1 : « As the VDD_SPI voltage of the ESP32-S3R8V and ESP32-S3R16V chips has been set
  to 1.8 V, the working voltage for GPIO47 and GPIO48 would also be 1.8 V ». Chapitre 8 : VDD_SPI fixé à 1,8 V par les
  eFuses VDD_SPI_TIEH et VDD_SPI_FORCE (donc le niveau de GPIO45 au démarrage ne compte pas pour VDD_SPI). [officiel]
- **Conséquence visible au schéma** : I2C sur IO47 (SDA) / IO48 (SCL) en domaine 1,8 V, avec un LDO **RT9193-18GB**
  (U3, 3V3 → 1V8) et un double MOSFET **NDC7002N** (M2) comme adaptateur de niveau 1,8 V ↔ 3,3 V
  (pull-ups 4,7 kΩ des deux côtés). Les capteurs (QMI8658, SHTC3, PCF85063, ES8311, ES7210) sont sur le bus
  `I2C_SDA/I2C_SCL` côté 3,3 V. [officiel] `docs/hardware/waveshare-esp32-s3-rgb-matrix/sources/derived/schematic-crop-i2c-level-shifter-1v8.png`
- Brochage du module (tableau 3-1) : broches 28, 29, 30 = **NC** (GPIO35/36/37 pris par la flash/PSRAM octale) ;
  GPIO26–32 ne sont pas sortis non plus. [officiel]

**Déduction :** GPIO47/48 ne sont utilisables qu'en 1,8 V, et ici ils sont déjà pris par l'I2C. Aucun signal HUB75
n'utilise GPIO35–37 ni GPIO47/48.

## 2. Brochage HUB75 (priorité)

| Signal HUB75 | GPIO | Broche J1 (numérotation du schéma) | Broche HUB75 standard |
|---|---|---|---|
| R1 | 4 | 15 | 1 |
| G1 | 5 | 16 | 2 |
| B1 | 6 | 13 | 3 |
| GND | — | 14 | 4 |
| R2 | 7 | 11 | 5 |
| G2 | 15 | 12 | 6 |
| B2 | 16 | 9 | 7 |
| E | 9 | 10 | 8 |
| A | 18 | 7 | 9 |
| B | 8 | 8 | 10 |
| C | 3 | 5 | 11 |
| D | 42 | 6 | 12 |
| CLK | 41 | 3 | 13 |
| LAT / STB | 40 | 4 | 14 |
| OE | 2 | 1 | 15 |
| GND | — | 2 | 16 |

Sources concordantes (5) :
1. **Schéma officiel**, tableau d'affectation (colonne « Lattice ») : IO2=OE, IO3=C, IO4=R1, IO5=G1, IO6=B1, IO7=R2,
   IO8=B, IO9=E, IO15=G2, IO16=B2, IO18=A, IO40=LAT, IO41=CLK, IO42=D. [officiel]
   `docs/hardware/waveshare-esp32-s3-rgb-matrix/sources/derived/schematic-crop-gpio-table.png`
2. **Exemple ESP-IDF Waveshare**, `sdkconfig.defaults` : `CONFIG_HUB75_PIN_R1=4` … `CONFIG_HUB75_PIN_CLK=41`, valeurs
   identiques. [officiel] `docs/hardware/waveshare-esp32-s3-rgb-matrix/sources/sdkconfig.defaults`
3. **Exemple Arduino Waveshare** : `platforms/esp32s3/esp32s3-default-pins.hpp` (identique au brochage S3 par défaut
   de la bibliothèque ESP32-HUB75-MatrixPanel-DMA) + `mxconfig.gpio.e = 9;` dans le sketch (E vaut −1 par défaut
   dans la bibliothèque). [officiel] `docs/hardware/waveshare-esp32-s3-rgb-matrix/sources/esp32s3-default-pins.hpp`, `docs/hardware/waveshare-esp32-s3-rgb-matrix/sources/01_SimpleTestShapes.ino`
4. **WLED** (`wled00/bus_manager.cpp`, bloc `WAVESHARE_S3_PINOUT`) :
   `mxconfig.gpio = {4, 5, 6, 7, 15, 16, 18, 8, 3, 42, 9, 40, 2, 41};` dans l'ordre R1 G1 B1 R2 G2 B2 A B C D E LAT
   OE CLK. Build `ESP32-S3_Waveshare_HUB75` (env `waveshare_esp32s3_32MB_hub75`). [tiers]
   `docs/hardware/waveshare-esp32-s3-rgb-matrix/sources/wled-bus_manager-waveshare-excerpt.cpp`, `docs/hardware/waveshare-esp32-s3-rgb-matrix/sources/wled-platformio-waveshare-excerpt.ini`
5. **Wiki Waveshare**, tutoriel « LED Matrix » : même tableau (R1 4, R2 7, G1 5, G2 15, B1 6, B2 16, A 18, B 8, C 3,
   D 42, E 9, CLK 41, LAT 40, OE 2). [officiel] `docs/hardware/waveshare-esp32-s3-rgb-matrix/sources/LED-Matrix.html`

Câblage J1 (schéma, bloc « Screen_Interface ») : les paires de broches de J1 sont numérotées dans l'ordre inverse
du HUB75 standard (J1 1/2 = standard 15/16, J1 3/4 = 13/14, …, J1 15/16 = standard 1/2), mais l'affectation des
signaux est celle du **HUB75 standard** (y compris E en broche 8). [déduction]
`docs/hardware/waveshare-esp32-s3-rgb-matrix/sources/derived/schematic-crop-hub75-interface.png`

Notes pour une dalle 64x32 en 1/16 :
- La broche 8 (E) est **reliée à GND** sur une partie des dalles 1/16, sur d'autres elle est non connectée. Ici E est
  une sortie active 5 V du 74HC245 (U11, B6 → A6 `E_ROW`). Si la dalle met la broche 8 à GND, il ne faut jamais que E
  passe à l'état haut. [déduction]
- ESPHome : `e_pin` est facultatif (« omit for 1/16 scan panels »). Sans `e_pin`, GPIO9 n'est pas piloté et
  **l'entrée du 74HC245 reste flottante** (pas de résistance de tirage sur ce signal au schéma) → la sortie E est
  indéterminée. À faire : soit déclarer `e_pin: 9` si le pilote le maintient à 0 en 1/16 (à vérifier dans esp-hub75),
  soit forcer GPIO9 à 0 (sortie GPIO). [déduction]
- GPIO3 (C) est une broche de configuration au démarrage (choix de la source JTAG), sans effet tant que l'eFuse
  STRAP_JTAG_SEL n'est pas programmé. GPIO39–42 sont les broches JTAG (MTCK/MTDO/MTDI/MTMS) : D, LAT, CLK les
  utilisent, le JTAG passe donc par l'USB. [officiel] datasheet WROOM-2 + [déduction]

## 3. Tampons de sortie HUB75 et niveau logique

**Vérifié (schéma, bloc « Screen_Interface ») :**
- 2 × **SN74HC245DBR** (famille HC, pas HCT). U11 : R1 G1 B1 R2 G2 B2 E B ; U12 : A D C LAT CLK OE (A7/A8 non
  utilisées).
- **Vcc (broche 20) = `USB_5V`** sur les deux, découplage 100 nF (C95, C96). DIR (broche 1) = GND → sens B → A
  (côté ESP = B, côté dalle = A). OE (broche 19) = GND → toujours actif. Pas de résistance série ni de protection ESD
  visible sur les lignes HUB75.
- Les sorties vers la dalle sont donc en **5 V**. [officiel] + [déduction]

**Compatibilité d'entrée (déduction à partir des datasheets) :**
- SN74HC245 (TI) : VIH min = 3,15 V à Vcc = 4,5 V et 4,2 V à 6 V (≈ 3,5 V par interpolation à 5,0 V).
  `docs/hardware/waveshare-esp32-s3-rgb-matrix/sources/sn74hc245.pdf`
- ESP32-S3 : VOH min = 0,8 × VDD = 2,64 V (charge haute impédance, VDD = 3,3 V). VOH typique ≈ 3,3 V sur une entrée
  CMOS. `docs/hardware/waveshare-esp32-s3-rgb-matrix/sources/esp32-s3-wroom-2_datasheet_en.pdf`, tableau 6-3
- Un 3,3 V attaquant un HC245 alimenté en 5 V est donc **hors garantie** : la marge est négative au pire cas, et
  elle se réduit encore si `USB_5V` monte (une alim PC à 5,2 V fait monter le seuil). En pratique les HC basculent
  vers 2,5–2,7 V à 5 V et la solution est très répandue, mais un 74HCT245 aurait été le bon choix. À tester à la
  fréquence d'horloge visée (20 MHz par défaut). [déduction]
- Nombre de connecteurs HUB75 : **1** (J1). Le chaînage se fait de dalle en dalle avec des nappes 16 broches. [officiel]

## 4. Alimentation

**Vérifié (schéma) :**
- **H1 « Type-c »** (USB-C 16P, données + alim) : CC1/CC2 avec 5,1 kΩ vers GND (puits 5 V), TVS1 LTVS16H5.0ET5G sur
  VBUS. VBUS passe par une **diode idéale** = P-MOSFET **AO4407A** (M1) commandé par 2 × MMBT3906 (Q1/Q2, R5 100 kΩ,
  R6 470 kΩ) vers `USB_5V`. Un 5 V présent sur `USB_5V` ne remonte donc pas vers le PC. [officiel] + interprétation du
  montage [déduction] `docs/hardware/waveshare-esp32-s3-rgb-matrix/sources/derived/schematic-crop-usb-c-ideal-diode.png`
- **H4 « POWER »** (USB-C 16P, alim seule, D+/D− non câblés) : CC avec 5,1 kΩ, TVS2, **VBUS relié directement à
  `USB_5V`** (pas de diode). [officiel] `docs/hardware/waveshare-esp32-s3-rgb-matrix/sources/derived/schematic-crop-power-usb-c-rtc.png`
- **« Screen_Power »** : H2 = écrou CMS M3 relié à `USB_5V`, H3 = écrou CMS M3 relié à GND ; c'est la « 5V power output
  for LED matrix panels » de la page produit (sachet de vis fourni). Le kit du guide d'utilisation liste un
  « VH4 2PIN wire » (≈ 500 mm), probablement de ces bornes vers le connecteur VH4 de la dalle. [officiel] Ces
  écrous sont très probablement les deux trous de fixation du bas (voir « Dimensions et fixation »). [déduction]
  `docs/hardware/waveshare-esp32-s3-rgb-matrix/sources/derived/schematic-crop-buck-screen-power.png`
- **3,3 V** : abaisseur **MP1605GTF-Z** (U4) depuis `USB_5V`, L1 = 1 µH 3,5 A, R16 200 kΩ / R17 44,2 kΩ. Protection
  TVS UDD32C03L01 (D6) sur le 3V3. [officiel]
- **1,8 V** : LDO RT9193-18GB (U3), seulement pour le côté 1,8 V de l'adaptateur I2C. [officiel]
- **Aucun fusible ni polyfusible** au schéma. [officiel]
- Pas de connecteur à vis, XH ou VH sur la carte : les seules entrées d'alimentation sont les deux USB-C (et les
  écrous M3 si on y injecte du 5 V, ce que Waveshare ne documente pas). [officiel] + [déduction]
- Page produit : « Power Voltage 5V », « Maximum Current Rating 10A », « Dual power supply ports design, supporting
  stable operation of up to six 64 × 64 RGB Matrix panels ». Guide d'utilisation : chargeur USB-C 27 W fourni dans le
  kit, et « If the power supply is insufficient, you can use a dual-port USB Type-C charger ». [officiel]

**Ce que signifie « 10A » : non indiqué.** Interprétation [déduction] : courant maximal sur le chemin `USB_5V` →
écrous M3 → dalles quand les deux USB-C alimentent en parallèle. Un USB-C en 5 V fournit en pratique 3 A au maximum,
soit environ 6 A pour les deux ports ; le « 10A » correspond plutôt à la tenue en courant des pistes et des bornes
qu'à ce que les ports peuvent fournir.

**Pour le projet (déduction) :** 6 dalles 64x32 P2.5 peuvent demander bien plus de 10 A en blanc plein (≈ 2 à 4 A
par dalle selon le modèle) : **ne pas faire passer le courant des dalles par la carte**. Alimenter les dalles
directement depuis le rail 5 V Molex, alimenter la carte par l'USB-C H1, et relier les masses (borne GND H3 ou GND de
la nappe). Si l'on veut alimenter la carte par le rail de l'alim PC, la seule entrée sans diode est `USB_5V` (écrou H2
ou USB-C H4) : dans ce cas ne rien brancher sur H4, sinon le rail PC renverrait du courant dans le chargeur ; H1 reste
protégé par la diode idéale.

## 5. GPIO libres, boutons, USB

- **Connecteur d'extension U8** (4 broches) : 1 = IO45, 2 = IO46, 3 = 3V3, 4 = GND. Type non marqué au schéma ; la page
  produit livre une « SH1.0 4pin cable ». [officiel]
  `docs/hardware/waveshare-esp32-s3-rgb-matrix/sources/derived/schematic-crop-buttons-gpio-header.png`
- IO45 et IO46 sont des broches de configuration au démarrage, avec un tirage interne faible vers le bas (valeur 0 par
  défaut). IO45 est sans effet ici (VDD_SPI fixé par eFuse). IO46 avec GPIO0 choisit le mode de démarrage :
  GPIO0 = 1 → démarrage normal sur la flash, **quelle que soit IO46** ; GPIO0 = 0 et IO46 = 0 → mode de
  téléchargement. Tableau 4-3 de la datasheet WROOM-2 : la combinaison GPIO0 = 0, IO46 = 1 n'y figure pas. IO46 règle
  aussi l'affichage des messages de la ROM. Conséquence : un tirage vers le haut sur IO46 (résistance de rappel I2C,
  ligne TX d'un module UART au repos) laisse le démarrage normal et l'OTA intacts, mais empêche d'entrer en mode de
  téléchargement par le bouton BOOT. [officiel] `docs/hardware/waveshare-esp32-s3-rgb-matrix/sources/esp32-s3-wroom-2_datasheet_en.pdf` §4.1 + [déduction]
- L'ESP32-S3 route ses périphériques (I2C, UART…) sur n'importe quelle broche par sa matrice GPIO : U8 peut porter
  un bus I2C ou un UART à soi. Ordre des broches inverse de Qwiic / STEMMA QT (1 = GND, 2 = 3V3, 3 = SDA, 4 = SCL) :
  une nappe Qwiic branchée telle quelle mettrait la masse sur IO45. [déduction] U8 ne fournit que du 3,3 V.
- **Boutons** : Key1 = RESET (EN, 10 kΩ + 1 µF), Key2 = BOOT (GPIO0, pull-up 10 kΩ). Le BOOT est utilisable comme
  bouton (« BOOT supports custom functions » ; `BSP_BUTTON_MAIN_IO = GPIO_NUM_0` dans `config.h`). [officiel]
- **USB** : USB natif (GPIO19 = D−, GPIO20 = D+) sur H1 via des résistances 0 Ω ; pas de convertisseur USB-UART.
  [officiel]
- **UART0 non disponible** : GPIO43 (TXD0) = I2S_SCLK et GPIO44 (RXD0) = SD_MOSI/CMD. Les logs passent donc par
  l'USB-Serial-JTAG (ESPHome : `logger: hardware_uart: USB_SERIAL_JTAG`, à confirmer). [officiel] schéma +
  [déduction]. Le wiki parle d'interfaces « USB, UART, I2C, GPIO » réservées, mais en dehors de U8 aucun connecteur UART
  ou I2C n'apparaît au schéma.
- Autres GPIO occupés (schéma + `config.h`) : I2S MCLK=12, SCLK=43, LRCK=38, DSDIN=21, ASDOUT=39, PA_CTRL=11 ;
  RTC_INT=10 ; IMU_INT=13 ; carte TF CLK=1, CMD/MOSI=44, D0/MISO=17, CS/D3=14 ; I2C SDA=47, SCL=48 (1,8 V).
  **Rien d'autre de libre.** [officiel]

## 6. Dalles prises en charge et pilote HUB75 des exemples

- Page produit : résolutions 64×64, 64×32, 80×40, 96×48 ; « Maximum Resolution (Cascaded) 6 × 64 × 64 ». Types de
  scan non indiqués. [officiel]
- Wiki WLED : exemple de réglage pour une dalle **P2.5 64×32** (« HUB75 (Half Scan) », 64×32). [officiel]
- **Exemples ESP-IDF** (IDF v5.5.2) : le BSP utilise le composant **`esphome/esp-hub75` ^0.3.5** (`idf_component.yml`),
  le même pilote que la plateforme ESPHome `hub75`. Réglages documentés (guide d'utilisation + `sdkconfig.defaults`) :
  dalle 64×64, `LAYOUT_ROWS=2`, `LAYOUT_COLS=1`, `TOP_LEFT_DOWN_ZIGZAG`, scan « Standard », pilote « Generic »,
  8 bits, **20 MHz**, rafraîchissement mini 60 Hz, luminosité 128. Tampons LVGL : allocation en RAM interne puis
  repli en PSRAM. Aucun réglage PSRAM explicite dans `sdkconfig.defaults`. [officiel]
- **Exemples Arduino** (arduino-esp32 v3.3.7) : bibliothèque **ESP32-HUB75-MatrixPanel-I2S-DMA** (copie locale),
  exemple 01 pour une dalle 64×32, chaîne de 1, `driver = FM6126A`, `clkphase = false`. [officiel]
- WLED : build `ESP32-S3_Waveshare_HUB75`, `memory_type: opi_opi`, bibliothèque ESP32-HUB75-MatrixPanel-DMA 3.0.14,
  `S3_LCD_DIV_NUM=20`. **WLED limite la chaîne à 4 dalles** (`min(chainLength, 4U)`), donc pas de 6 dalles d'un seul
  tenant avec WLED. [tiers]

## Dimensions et fixation

Source : plan 2D officiel `docs/hardware/waveshare-esp32-s3-rgb-matrix/sources/ESP32-S3-RGB-Matrix-2D.pdf` (vues de face, de côté et de dos). Les cotes écrites
sont [officiel] ; les positions mesurées à l'échelle sur le plan (≈ 23,6 px/mm à 600 dpi, ± 0,3 mm) sont
[déduction].

- **Contour** : 50,01 × 42 mm, coins R2. Encoche d'environ 1,4 × 5 mm dans le coin haut droit, à côté de l'antenne du
  module qui va jusqu'au bord haut. [officiel] cotes + [déduction] encoche
- **Épaisseurs** : PCB 1,6 mm ; composants côté face jusqu'à 5,6 mm (USB-C, carte TF, connecteurs) ; côté dos, la
  barrette HUB75 J1 dépasse de **8,5 mm**. [officiel]
- **Fixation** : **2 trous « 2xM2.5 »** dans les deux coins du bas, **entraxe 42,54 mm**, centres à environ 3,7 mm des
  bords latéraux et 3,5 mm du bord bas. Pastilles annulaires d'environ 5,4 mm de diamètre, perçage d'environ 2,8 mm.
  Pas d'autre trou de fixation. [officiel] entraxe et filetage + [déduction] positions et diamètres
- **Ces deux trous sont très probablement les bornes de sortie 5 V des dalles** : le schéma n'a que deux éléments
  mécaniques, H2 et H3, des « 贴片螺母 » (écrous CMS) reliés à `USB_5V` et à GND (bloc « Screen_Power »). Le plan
  n'a pas d'autre borne. Donc **un trou de fixation est au potentiel +5 V** : ne pas visser la carte sur des
  entretoises métalliques reliées entre elles ou à un châssis. [déduction, forte probabilité, à vérifier à
  l'ohmmètre à réception]
- Filetage : le plan écrit M2,5, le schéma décrit les écrous comme « M3*5.5*2.5+M3.6*1.5 », et l'image du sachet de
  vis sur la page produit s'appelle « M3×5 ». À vérifier à réception. [officiel, contradictoire]
- **Photos produit** (2026-11-29, `docs/hardware/waveshare-esp32-s3-rgb-matrix/sources/ESP32-S3-RGB-Matrix-photo-*.jpg`) : les deux trous portent des **écrous CMS
  côté face**, en relief (≈ Ø 5,5 × 2,5 mm), sérigraphiés **5V** et **GND**. Cela rejoint le schéma (« M3*5.5*2.5 »,
  épaulement Ø 3,6 × 1,5 dans le PCB) et le sachet « M3×5 » : filetage **M3** très probable, le « M2.5 » du plan
  serait faux. Le composant le plus haut côté face (5,6 mm) est le connecteur **SPK** (JST PH 2 broches blanc, bord
  bas) ; autres pièces : connecteur **GPIO** SH1.0 4 broches (GND, 3V3, IO46, IO45), connecteur **RTC** SH1.0
  2 broches (haut), boutons **BOOT** et **RESET**, micros **MIC1** / **MIC2**, carte TF, 2 USB-C (**POWER** en haut,
  **USB** en bas). L'antenne du module ESP32-S3-WROOM-2 (noire) dépasse du PCB dans le coin haut droit : le PCB y
  est échancré d'environ 5 mm et c'est l'antenne qui fait la cote de 42 mm. Au dos : J1, deux 74HC245 en TSSOP,
  des puces QFN, rien de plus haut qu'environ 2 mm hors J1. [officiel] photos + [déduction] cotes relevées à
  l'échelle (≈ 8,9 px/mm sur la photo cotée)
- **Modèle Fusion** : `controller_waveshare_ESP32-S3-RGB-Matrix` dans le dossier Fusion
  `megazillo/models/` (2026-11-29), modèle d'encombrement fait d'après le plan 2D et les photos : PCB au contour
  du plan, échancrure sous l'antenne, écrous CMS, enveloppes des composants (hauteurs typiques là où le plan n'en
  donne pas), J1 au dos, zone de 2 mm pour les CMS du dos, origine de liaison `hub75_j1` sur la face d'enfichage
  de J1. À recaler sur la carte reçue.
- **Position des connecteurs** (vue de face, bord haut en haut) :
  - 2 × USB-C sur le **bord gauche**, centres à environ 9,8 mm et 22,5 mm du bord haut. Lequel est H1 (données) et
    lequel est H4 (POWER) : non indiqué sur le plan (voir la sérigraphie ou les photos). [déduction]
  - Grille 2×8 au pas de 2,54 mm de J1 (HUB75) traversante, axes à environ 16,4 et 18,9 mm du bord gauche, de 1,6 à
    19,4 mm du bord haut ; la barrette femelle est soudée **au dos**, la carte s'enfiche directement sur l'entrée
    HUB75 de la dalle (ou via une nappe 16 broches). [déduction]
  - Boutons RESET et BOOT au bord haut, entre J1 et le module. Module ESP32-S3-WROOM-2 en haut à droite, antenne
    vers le bord haut. [déduction]
  - Carte TF au centre du bord bas ; en bas à droite, un connecteur 2 broches au pas de 2,0 mm (haut-parleur, PH2.0
    d'après le schéma) et un petit connecteur 4 broches (U8, SH1.0, GPIO45/46). [déduction]

## 7. ESPHome, WLED, prix et disponibilité

- **ESPHome** : pas de préréglage `board:` pour cette carte (préréglages présents dans
  `esphome/components/hub75/boards/` : adafruit, apollo, huidu, trinity ; branche `dev` au 2026-11-25). Aucune
  configuration communautaire trouvée. Les broches se déclarent à la main. [tiers]
- **WLED** : pris en charge officiellement (installateur web, mode « Advanced », « HUB75 Matrix », disposition
  « Waveshare ESP32-S3-RGB-Matrix »). [officiel] wiki + [tiers] dépôt WLED
- **Prix** : Waveshare 24,99 USD (SKU 34422) ; Electrokit (Suède) 399 SEK TTC, en rupture au moment de la recherche.
  Aucune offre Amazon EU ni AliExpress trouvée lors de la première recherche (AliExpress : voir ci-dessous). [officiel] / [tiers]
- **Achat depuis la France (relevé le 2026-11-29)** : le site Waveshare (21,53 €) ne propose que l'express
  (DHL / FedEx / UPS, environ 38 € de port), bien que sa page de livraison annonce l'E-packet pour la France. Sur
  AliExpress, revendeurs avec les photos officielles Waveshare : « Shenzhen Gintech Electronic Trade »
  (https://fr.aliexpress.com/item/1005012768509036.html, 24,79 € + 5,69 € de port, 97,6 % d'avis positifs, 17 avis
  à 5,0 dont un qui confirme les 16 Mo de PSRAM) et « IClemon » (https://fr.aliexpress.com/item/1005012187346495.html,
  24,99 € + 3,29 €, 95,6 %, 10 avis à 4,9). Aucun clone connu de cette carte ; à réception, vérifier la sérigraphie
  Waveshare et le module `ESP32-S3-WROOM-2-N32R16V`.

Configuration ESPHome du projet : `projects/megazillo/esphome/devices/megazillo-waveshare.yaml` du socle
`zilloscope-sdk` (validée par `esphome config`
et compilée sous ESPHome 2026.11.1 le 2026-11-26, pas encore flashée). Réglages propres à la carte :

- **Flash octale** : `esp32: flash_mode: opi`, qui active `CONFIG_ESPTOOLPY_OCT_FLASH` (vu dans le sdkconfig généré).
  Sans lui, ESPHome laisse le mode flash par défaut de l'IDF (DIO). WLED déclare aussi `memory_type: opi_opi` pour
  cette carte. [tiers] code ESPHome `esp32/__init__.py` + WLED ; conséquence d'un oubli au démarrage non vérifiée
- `flash_size: 16MB` sur les 32 Mo : au-delà, l'OTA exige des fonctions expérimentales de l'IDF. [tiers] ESPHome
- `psram: mode: octal, speed: 80MHz` (l'IDF met 40 MHz par défaut sur S3). [tiers] doc esp-hub75 0.4.0, `MENUCONFIG.md`
- Strapping : seule GPIO3 (C) déclenche l'avertissement d'ESPHome ; GPIO2 (OE) n'est pas une broche de démarrage sur
  l'ESP32-S3. [tiers] ESPHome

## Points non vérifiés / à confirmer

1. **Sens exact de « 10A »** et courant admissible des écrous M3 et des pistes `USB_5V` : non indiqué par Waveshare.
2. **Marge 3,3 V → SN74HC245 à 5 V** : hors spécification au pire cas ; à valider sur banc avec la vraie alim (tension
   réelle de `USB_5V`) et l'horloge choisie. Diminuer `clock_speed` si artefacts.
3. **Broche 8 (E) des dalles 64x32 retenues** : GND, NC ou E ? À vérifier sur la dalle (continuité broche 8 ↔ broche
   4/16) avant la première mise sous tension. Vérifier aussi ce que fait esp-hub75 de `e_pin` sur une dalle 32 lignes.
4. **Mode flash octal sous ESPHome** (comment déclarer la flash OPI d'un WROOM-2) : à valider avec `esphome config` /
   `compile`. WLED utilise `memory_type: opi_opi`.
5. **Type du connecteur U8** (SH1.0 4 broches d'après la nappe livrée, non écrit au schéma).
6. **Compatibilité mécanique de J1** (barrette femelle) avec le connecteur d'entrée des dalles retenues (Waveshare
   prévoit aussi une nappe 16 broches dans son kit).
7. **Température de fonctionnement** : page produit −40 à +85 °C, module −40 à 65 °C (sans ECC PSRAM).
8. Tarif et stock en Europe (Amazon, AliExpress, revendeurs Waveshare UE) : rien trouvé.
9. **Trous de fixation = bornes 5 V / GND des dalles ?** (H2/H3) et filetage réel (M2,5 sur le plan, M3 dans la
   désignation des écrous) : à vérifier à l'ohmmètre et au calibre à réception.
10. Le dossier `hardware/` du dépôt ne contient que le schéma et le plan 2D : pas de nomenclature (BOM), pas de
    modèle 3D ni de DXF publiés. Recherche du 2026-11-29 : rien non plus sur la page « Resources » de Waveshare, ni
    sur GrabCAD, Printables ou MakerWorld ; le projet communautaire NickoScope/waveshare-rgb-matrix-p2-64x64
    représente la carte par une simple boîte (`enclosure/cad/mockups.step.py`). Le modèle Fusion se fera d'après le
    plan 2D (section « Encombrement »).

## Sources

- Schéma officiel : [ESP32-S3-RGB-Matrix-Schematics.pdf](https://github.com/waveshareteam/ESP32-S3-RGB-Matrix/blob/main/hardware/schematics/ESP32-S3-RGB-Matrix-Schematics.pdf)
- Plan 2D : [ESP32-S3-RGB-Matrix-2D.pdf](https://github.com/waveshareteam/ESP32-S3-RGB-Matrix/blob/main/hardware/dimensions/ESP32-S3-RGB-Matrix-2D.pdf)
- Dépôt d'exemples Waveshare : [waveshareteam/ESP32-S3-RGB-Matrix](https://github.com/waveshareteam/ESP32-S3-RGB-Matrix)
  - [sdkconfig.defaults (ESP-IDF)](https://github.com/waveshareteam/ESP32-S3-RGB-Matrix/blob/main/example/idf_v5.5.2/sdkconfig.defaults)
  - [hub75_bridge.cpp](https://github.com/waveshareteam/ESP32-S3-RGB-Matrix/blob/main/example/idf_v5.5.2/components/bsp/esp32_s3_matrix/hub75_bridge.cpp)
  - [config.h (broches du BSP)](https://github.com/waveshareteam/ESP32-S3-RGB-Matrix/blob/main/example/idf_v5.5.2/components/bsp/esp32_s3_matrix/include/bsp/config.h)
  - [idf_component.yml](https://github.com/waveshareteam/ESP32-S3-RGB-Matrix/blob/main/example/idf_v5.5.2/components/bsp/esp32_s3_matrix/idf_component.yml)
  - [esp32s3-default-pins.hpp (Arduino)](https://github.com/waveshareteam/ESP32-S3-RGB-Matrix/blob/main/example/arduino_v3.3.7/01_SimpleTestShapes/platforms/esp32s3/esp32s3-default-pins.hpp)
  - [01_SimpleTestShapes.ino](https://github.com/waveshareteam/ESP32-S3-RGB-Matrix/blob/main/example/arduino_v3.3.7/01_SimpleTestShapes/01_SimpleTestShapes.ino)
- Page produit : [waveshare.com/esp32-s3-rgb-matrix.htm](https://www.waveshare.com/esp32-s3-rgb-matrix.htm)
- Wiki : [docs.waveshare.com/ESP32-S3-RGB-Matrix](https://docs.waveshare.com/ESP32-S3-RGB-Matrix),
  [Instructions-For-Use](https://docs.waveshare.com/ESP32-S3-RGB-Matrix/Instructions-For-Use),
  [WLED](https://docs.waveshare.com/ESP32-S3-RGB-Matrix/WLED),
  [FAQ](https://docs.waveshare.com/ESP32-S3-RGB-Matrix/FAQ),
  [Resources-And-Documents](https://docs.waveshare.com/ESP32-S3-RGB-Matrix/Resources-And-Documents),
  [tutoriel LED Matrix (table des broches)](https://docs.waveshare.com/ESP32-Peripheral-Tutorials/Display/LED-Matrix)
- Datasheet module : [ESP32-S3-WROOM-2 v1.7 (Espressif)](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-2_datasheet_en.pdf)
- Datasheet tampon : [SN74HC245 (TI)](https://www.ti.com/lit/ds/symlink/sn74hc245.pdf)
- WLED (commit 57d6788) : [platformio.ini](https://github.com/wled/WLED/blob/57d6788a8e41a05ce16cb85cac031b97e212631d/platformio.ini),
  [wled00/bus_manager.cpp](https://github.com/wled/WLED/blob/57d6788a8e41a05ce16cb85cac031b97e212631d/wled00/bus_manager.cpp)
- Bibliothèque Arduino amont : [esp32s3-default-pins.hpp (ESP32-HUB75-MatrixPanel-DMA)](https://github.com/mrfaptastic/ESP32-HUB75-MatrixPanel-DMA/blob/master/src/platforms/esp32s3/esp32s3-default-pins.hpp)
- ESPHome : [documentation hub75](https://esphome.io/components/display/hub75/),
  [préréglages de cartes (dev)](https://github.com/esphome/esphome/tree/dev/esphome/components/hub75/boards)
- Revendeur : [Electrokit](https://www.electrokit.com/en/esp32-s3-driver-board-for-64x64px-rgb-led-matrixes)
  (prix relevé dans un résultat de recherche, page non ouverte)

## Carte reçue, enfichée sur un panneau MuenLed (2026-12-09)

Photo : `docs/hardware/panel-p2.5-64x32/sources/muenled-received-back-controller.png`. Enfichée sur l'entrée HUB75,
la carte couvre le quart gauche du dos du panneau (vu de dos) jusqu'à la rangée d'inserts du bas : son écrou GND (H3)
tombe presque sur l'insert du milieu du bas du panneau (x ≈ 67), qui ne peut plus recevoir de vis. Les deux USB-C
regardent le petit côté du panneau (vers le flanc droit de l'afficheur vu de face). **Inutilisables carte enfichée** (constaté
par l'utilisateur le 2026-12-09) : pas la place d'y brancher une fiche USB-C entre la prise et le rebord du cadre
du panneau. Premier flash et dépannage USB : carte retirée du panneau ; ensuite OTA. Alimentation de la carte dans
le boîtier : par ses écrous H2 / H3, comme prévu. Saillie au dos du panneau : **3 à
4 mm** au-delà du dos plat (règle, 2026-12-09) ; la carte repose sur le dos du panneau, **un peu soulevée par le rebord** du cadre plastique,
sans gêne pour le connecteur (gros plan : `docs/hardware/panel-p2.5-64x32/sources/muenled-received-back-controller-closeup.png` ;
son bord bas est au niveau de la rangée d'inserts du bas, l'écrou GND couvre une partie de l'insert du milieu).
La fiche d'alimentation du panneau, une fois branchée, dépasse davantage (voir la fiche du panneau).
