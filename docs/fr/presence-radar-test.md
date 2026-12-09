# Banc d'essai du radar de présence HLK-LD6004

[English](../presence-radar-test.md) | **Français**

But : tester le radar 60 GHz Hi-Link HLK-LD6004 **seul**, avant de le concevoir dans quoi que ce soit, pour savoir
s'il voit de façon fiable l'utilisateur et/ou sa femme assis au bureau, chacun à sa place, y compris immobiles.

Cadre décidé :

- Le radar vivra dans **son propre boîtier**, avec **sa propre alimentation** et son propre ESP32 (« sidecar »), hors
  du boîtier de l'afficheur, fixé au mur **au centre du bureau**, au-dessus des écrans : les deux places sont
  symétriques, à gauche et à droite de l'axe du radar, à 1–2 m de lui, à 60–80 cm l'une de l'autre. Une intégration
  dans le boîtier de l'afficheur reste possible plus tard, hors du périmètre de ce test.
- Deux zones de détection : **place gauche = `detection_area_0`**, **place droite = `detection_area_1`** (gauche et
  droite vues par les personnes assises, face au mur). Zones d'interférence pour ventilateurs, rideaux, PC ;
  `hold_delay` pour le départ ; sensibilité `medium` ou `high` (`low` ne voit que le mouvement).
- Les positions X/Y serviront plus tard aux animations de l'afficheur : ici on ne fait que vérifier leur cadence et
  leur stabilité.

Fiche du radar et sources : `hardware/hlk-ld6004/specs.md`. Configuration ESPHome :
`../../firmware/devices/radar-test.yaml` (autonome : il ne dépend pas du socle zilloscope). **ESPHome ≥ 2026.11 obligatoire** (composant `ld6004` apparu en 2026.11.0 ; le
YAML porte `min_version: 2026.11.0`). L'ESPHome local est en 2026.11.1 depuis le 2026-11-26 : `esphome config`
passe (faux secrets) ; le module ESPHome de Home Assistant convient aussi s'il est en 2026.11.

## 1. Matériel à acheter

| Pièce | Qté | Remarque |
|---|---|---|
| Radar **Hi-Link HLK-LD6004** | 1 | Le kit avec câble et adaptateur USB-série (CH340), s'il est proposé, permet aussi l'outil PC Hi-Link ; pas indispensable |
| Carte **ESP32-S3-DevKitC-1** (v1.1, N8 ou N16R8, peu importe) | 1 | voir § 2.1 |
| LDO **MCP1826S-3302E/AB** (Microchip, 3,3 V 1 A, boîtier TO-220-3) | 1 | voir § 2.2 ; trouvable chez Mouser, Farnell, LCSC, AliExpress |
| Condensateur céramique 4,7 µF (≥ 10 V) | 1 | entrée du LDO |
| Condensateur céramique 10 µF (≥ 6,3 V) | 1 | sortie du LDO |
| Condensateur électrolytique 100 µF (≥ 6,3 V) + céramique 100 nF | 1 + 1 | au plus près des broches 3V3/GND du radar |
| Barrettes mâles **au pas de 1,27 mm**, 1 × 5 | 2 | ou soudure directe de fils, voir § 3 |
| Câble plat au pas de 1,27 mm (10 conducteurs) ou fil fin AWG 28–30 | 30 cm | liaison radar ↔ plaque |
| Plaque à pastilles (pas 2,54 mm), petite | 1 | porte le LDO, les condensateurs et l'arrivée du câble |
| Chargeur USB **5 V ≥ 2 A** + câble USB-C données | 1 | alimentation propre du banc ; le câble sert aussi au premier flash |
| Fils Dupont femelle-femelle | ~8 | plaque ↔ DevKitC |
| Multimètre ; oscilloscope si disponible | — | contrôle du 3,3 V et de l'ondulation |

## 2. Choix et justification

### 2.1 Carte : ESP32-S3-DevKitC-1

- Même puce que le contrôleur de l'afficheur (ESP32-S3) : même chaîne ESP-IDF, déjà en cache, et même savoir-faire ;
  carte de référence Espressif, documentée (guide et schéma dans `hardware/hlk-ld6004/sources/`), vendue partout.
  Convient aussi au futur sidecar (un ESP32-C3 ou C6 ferait l'affaire aussi : seul un UART libre est nécessaire).
- Deux prises USB : « USB » (USB natif de l'ESP32-S3, où sortent les journaux avec
  `logger: hardware_uart: USB_SERIAL_JTAG`) et « UART » (pont USB-série, UART0). L'UART0 (GPIO43/44) reste libre.
- Broches utilisées (connecteur J1 du guide v1.1) :

| Signal | GPIO | Broche J1 | Pourquoi |
|---|---|---|---|
| TX ESP32 → RX0 radar | **GPIO17** | J1-10 | broche U1TXD par défaut de l'UART1 [guide Espressif] ; ni strapping, ni USB, ni PSRAM |
| RX ESP32 ← TX0 radar | **GPIO18** | J1-11 | broche U1RXD par défaut de l'UART1 |
| OUT / P20 radar → ESP32 (option) | **GPIO16** | J1-9 | voisine des deux autres, libre (XTAL_32K_N, pas de quartz 32 kHz sur la carte) |
| 5 V vers le LDO | 5V | J1-21 | |
| Masse | G | J1-22 | |

  Broches évitées sur l'ESP32-S3 : strapping GPIO0, 3, 45, 46 ; USB GPIO19/20 ; GPIO26–32 (flash) ; GPIO33–37
  (PSRAM octale des versions R8) ; GPIO38 (LED RGB de la v1.1).

### 2.2 Alimentation 3,3 V du radar : LDO MCP1826S dédié

Exigences Hi-Link : 3,1–3,5 V, source **≥ 1 A**, ondulation **≤ 50 mV**, découpage ≥ 2 MHz si convertisseur DC-DC.

- **Pas le 3V3 de la DevKitC** : son régulateur SGM2212 donne 800 mA et alimente déjà l'ESP32-S3 (pointes de 355 mA en
  émission Wi-Fi) ; le radar peut prendre 600 mA. Voir `hardware/hlk-ld6004/specs.md` § 4.
- **LDO plutôt que DC-DC** : pas de découpage, donc pas d'ondulation à haute fréquence ajoutée ni de contrainte
  « ≥ 2 MHz », et l'ondulation du chargeur est atténuée par le PSRR du LDO (60 dB à 100 Hz, moins en haute fréquence,
  d'où les condensateurs de sortie). Au courant typique, la dissipation reste faible : (4,6 − 3,3) V × 0,135 A ≈ 0,18 W ;
  même 0,6 A en continu (≈ 0,8 W) passe en TO-220 sans radiateur, avec un échauffement de quelques dizaines de degrés
  (estimation).
- **MCP1826S plutôt qu'AMS1117** : le 5V de la DevKitC passe par une diode Schottky 1N5819HW (0,32 V à 0,1 A, 0,45 V à
  1 A). Avec un 5 V USB bas (4,75 V), il reste ≈ 4,3 V à l'entrée du régulateur. La chute de 0,4 V max. du MCP1826S
  laisse 3,3 V régulés ; celle de 1,3 V de l'AMS1117 descendrait à ≈ 3,0 V, sous le minimum du radar.
- **Budget courant sur le 5 V** : ESP32-S3 ≈ 0,1 A en moyenne, pointes 0,36 A ; radar 0,135 A typ., 0,6 A max. Moyenne
  ≈ 0,25–0,5 A, dans les 1 A de la diode 1N5819HW (pointe répétitive admise 1,5 A) et dans un chargeur 2 A. Sur un port
  USB 2.0 de PC (0,5 A) ça passe en moyenne pour le premier flash et la mise au point, mais les essais longs se font
  sur le chargeur, comme le futur sidecar sur sa propre alimentation. [déduction des datasheets citées dans la fiche]
- **Contrôles avant de brancher le radar** : sortie du LDO à vide puis chargée (une résistance de 33 Ω ½ W ≈ 100 mA) :
  3,25–3,35 V au multimètre. Avec un oscilloscope (couplage AC, limite de bande 20 MHz, masse courte), radar en marche :
  ondulation crête à crête ≤ 50 mV. Sans oscilloscope, l'ondulation n'est pas vérifiée : le noter dans les résultats.

### 2.3 Liaison avec un module au pas de 1,27 mm

Le module fait 35 × 7 mm avec deux rangées de 5 broches au pas de 1,27 mm aux extrémités (fiche V1.1). Au choix :

1. **Fils soudés** (le plus simple) : câble plat 1,27 mm ou fils AWG 28–30 soudés directement sur les pastilles
   nécessaires, l'autre bout sur la plaque à pastilles. Fils d'alimentation courts (≤ 15 cm) ; 3V3 et GND côte à côte.
2. **Barrettes 1,27 mm** soudées sur le module, puis câble plat 1,27 mm avec connecteur IDC, ou adaptateur
   1,27 → 2,54 mm. Plus propre, démontable, mais plus de pièces.

**Lire la sérigraphie du module reçu avant de souder** : la documentation ESPHome (manuel V1.0) met un RST sur la
broche 5 et pas de BOOT1, la fiche V1.1 met BOOT1 sur la rangée gauche (voir la fiche § 1).

- **BOOT1 → GND** : la fiche impose BOOT1 au niveau bas au démarrage (rappel interne au niveau haut). Relier BOOT1 à
  la broche GND de la même rangée par un petit fil (attention : BOOT1 est voisine de 3V3).
- SWCLK, SWDIO et le 3V3 de la rangée gauche : non câblés (le schéma de référence Hi-Link n'utilise que la rangée
  droite).
- **Masse commune** : GND radar, GND du LDO et G de la DevKitC sur le même point de la plaque.
- **OUT (P20) → GPIO16** : facultatif mais utile, il donne le verdict de présence du module indépendamment de l'UART
  (entité « Radar OUT Pin », niveau haut = présence dans une zone de détection en mode `presence_high`).

### 2.4 Schéma de câblage

```
 Chargeur USB 5 V / 2 A
        |  câble USB-C
        v
 +-------------------------------+
 | ESP32-S3-DevKitC-1 v1.1       |                 plaque à pastilles
 |                               |
 |  5V     (J1-21) --------------+-----+------> 1 VIN  MCP1826S-3302 (TO-220)
 |                               |     = C1 4,7 µF        2 GND (languette)
 |  G      (J1-22) --------------+-----+------> 2 GND     3 VOUT --+-- C2 10 µF
 |                               |     |                           |
 |                               |     |        près du radar :    +-- C3 100 µF + C4 100 nF
 |                               |     |                           |
 |                               |     +---------------------------)--> GND  (rangée droite)
 |                               |                                 +--> 3V3  (rangée droite)
 |  GPIO17 U1TXD (J1-10) --------+-------------------------------------> RX   (rangée droite)
 |  GPIO18 U1RXD (J1-11) <-------+-------------------------------------- TX   (rangée droite)
 |  GPIO16       (J1-9)  <-------+-------------------------------------- OUT  (rangée droite, option)
 +-------------------------------+
                                       HLK-LD6004, rangée gauche :
                                         BOOT1 ---- GND (même rangée)
                                         SWCLK, SWDIO, 3V3 : non câblés
```

Ordre de mise en service : LDO seul (contrôle de la tension), puis radar, puis DevKitC branchée. Ne jamais relier le
3V3 du radar au 3V3 de la DevKitC.

## 3. Montage provisoire

```
 Vue de dessus                                   Vue de côté
                 mur                              mur
 ===============[R]===============               |
       écran(s)       écran(s)                   [R]  radar, 1,5–1,8 m du sol, à plat contre le mur
                                                  |    (≥ 20–30 cm au-dessus du haut des écrans)
 ---------------- bureau ---------------         |#|  écran
                                                  |  ---------- bureau (≈ 0,75 m)
     (G)  <-- 60-80 cm -->  (D)                   |              O  tête ≈ 1,2–1,3 m
   place gauche          place droite             |  <-- 1-2 m --|
   X > 0 (à vérifier)    X < 0                    |             /|  personne assise
             Y : 1 à 2 m du mur
```

- Radar **au centre du bureau**, sur le mur, au-dessus des écrans ; **grand côté horizontal**, **face antenne vers la
  pièce** (côté de la grosse puce carrée), sérigraphie lisible (rangée SWD/BOOT1 à gauche vue de face). Hauteur
  murale conseillée par Hi-Link : 1,5–2 m.
- **Inclinaison** : à plat contre le mur pour la base (0°). Les personnes sont à ≈ 15–35° sous l'axe et à ≈ 10–25° de
  côté, bien dans l'ouverture de ±60° ; à plat, les axes du radar restent alignés sur la pièce, ce qui simplifie les
  zones. Variante à essayer si la détection immobile est faible : cale de 10–15° vers le bas (les coordonnées Y et Z
  sont alors inclinées d'autant).
- La ligne radar → poitrine doit passer **au-dessus** des écrans : rien de métallique entre les deux.
- Fixation provisoire : petite plaque ou support imprimé collé à la pâte adhésive ou au ruban double face, câble vers la
  DevKitC posée sur une étagère ou au dos d'un écran. Rien devant la face antenne (ni capot, ni boîtier métallique).
- `installation_mode` = **`side`**.

## 4. Mise en service

1. Ajouter la clé `radar_test_api_key` à `firmware/devices/secrets.yaml` (`openssl rand -base64 32`) ; `wifi_ssid` et
   `wifi_password` y sont déjà.
2. Compiler et flasher `firmware/devices/radar-test.yaml` (ESPHome ≥ 2026.11, à la demande de l'utilisateur), premier
   flash par USB, puis ajouter l'appareil dans Home Assistant (intégration ESPHome, clé API ci-dessus).
3. Dans les journaux de démarrage : pas d'erreur UART, `Work Mode` = `normal`, `Radar Firmware Version` renseignée
   (sinon : TX/RX inversés, BOOT1, alimentation).
4. Lire et **noter les valeurs d'usine** : boutons **Get Hold Delay**, **Get Sensitivity**, **Get Trigger Speed**,
   **Get Z Range**, **Get Installation**, **Get Areas** (capteurs Detection 0–3, Interference 0–3, Dwell 0).
5. Régler **Installation Mode** = `side`, puis **Get Installation** pour confirmer. **Sensitivity** = `medium`,
   **Trigger Speed** = `medium`, **Hold Delay** = 10 s pour la suite des essais (plus court = mesures plus rapides).
6. **Repère** : chaque personne s'assoit seule à sa place 1 min ; noter X, Y, Z moyens et leur dispersion (Target 1
   X/Y/Z). Vérifier le signe : la place gauche doit donner X > 0 (sinon le radar est retourné, ou le dessin Hi-Link se
   lit dans l'autre sens : intervertir les zones). Noter aussi la position debout à côté du bureau et à 2–3 m derrière.

## 5. Régler les zones depuis Home Assistant

Les zones sont écrites dans le module et gardées hors tension. Pour chacune :

1. **Area ID** = la zone voulue (`detection_area_0`, `detection_area_1`, `interference_area_N`, `dwell_area_N`).
2. Régler les six nombres **Area X Min / X Max / Y Min / Y Max / Z Min / Z Max** (m, pas de 0,1).
3. Appuyer sur **Apply Area**, puis **Get Areas**, et vérifier les capteurs `Detection N …` / `Interference N …`.

Valeurs de départ (radar à ≈ 1,6 m du sol, à affiner avec les mesures du § 4 étape 6 : frontière X au milieu des deux
places, marge d'au moins 0,3 m autour de chaque personne, la précision étant de ≈ 0,4 m) :

| Zone | X min | X max | Y min | Y max | Z min | Z max |
|---|---|---|---|---|---|---|
| `detection_area_0` (place gauche) | 0.0 | 1.0 | 0.4 | 2.2 | -1.2 | 0.3 |
| `detection_area_1` (place droite) | -1.0 | 0.0 | 0.4 | 2.2 | -1.2 | 0.3 |

- `detection_area_2` et `_3` : vérifier après **Get Areas** qu'elles sont vides ou hors du bureau ; sinon les déplacer
  dans un coin inutile (par exemple X 2.9–3.0, Y 5.9–6.0, Z 0.9–1.0), le comportement d'une zone de taille nulle
  n'étant pas documenté. **Reset Detection Area** rétablit la zone d'usine de 6 × 4 m.
- **Zones d'interférence** : d'abord automatiques (essai T4), à la main seulement pour une source précise (ventilateur
  sur pied, rideau) : un pavé autour de la source.
- **Zones de séjour** (dwell) : levier de secours si une personne immobile décroche (voir § 8).

## 6. Quoi surveiller

**Dans Home Assistant** (carte « Historique » sur ces entités, une ligne par entité) :

- `Left Seat Presence`, `Right Seat Presence` (zones 0 et 1) : le verdict à tester ;
- `Target Count`, `Target 1/2/3 Presence` ;
- `Target N X / Y / Z`, `Target N Cluster` (un changement de cluster = l'emplacement a changé de personne) ;
- `Presence` (toute cible ou toute zone), `Radar OUT Pin` (verdict matériel du module) ;
- `Work Mode`, `WiFi Signal`, `Uptime` (un redémarrage fausse un essai).

**Dans les journaux** (`esphome logs radar-test.yaml --device radar-test.local` avec un ESPHome ≥ 2026.11, toujours
sous `timeout`, à rediriger dans un fichier par essai ; ou la fenêtre « Logs » du module ESPHome de Home Assistant) : lignes `[D][binary_sensor…]` et `[D][sensor…]` horodatées des entités ci-dessus,
avertissements du composant `ld6004` (trames invalides, zone refusée). Cadence des positions : compter les mises à jour
de `Target 1 X` sur 60 s. Le YAML les limite à 4 par seconde (`position_throttle: 250ms`) ; pour mesurer la cadence
brute du module, passer temporairement la substitution à `50ms` (une trame radar = 50 ms) le temps d'un essai.

**À noter pour chaque essai** : date et heure de début / fin, réglages (sensibilité, vitesse, `hold_delay`, zones
d'interférence oui/non), qui est où, ce qui tournait (PC, ventilateurs, fenêtre, rideau), et les décrochages
(heure, durée).

## 7. Protocole

Ordre conseillé : T4a avant toute génération d'interférences, puis T4b, puis le reste. Chaque essai avec une
personne immobile se fait d'abord en `medium`, puis en `high`.

| N° | Essai | Déroulé | Critère proposé (à valider) |
|---|---|---|---|
| T4a | Faux positifs, **sans** interférences | Pièce vide, PC allumé, ventilateurs en marche (PC, bureau, pièce), rideau / fenêtre comme d'habitude, 20 min | aucune zone 0/1 à « on », `Target Count` = 0 |
| — | Génération des interférences | Même situation, pièce vide : **Auto Interference**, puis **Get Areas** et noter Interference 0–3 | — |
| T4b | Faux positifs, **avec** interférences | Comme T4a, 20 min (puis une nuit si possible) | aucune présence |
| T1 | Seul, assis, immobile | Chaque personne seule à sa place, lecture sans bouger (respiration seulement), **5 min** | sa zone reste « on » sans trou ; l'autre zone reste « off » |
| T2 | Côte à côte | Les deux assis, immobiles 5 min, puis tapant au clavier 5 min | les deux zones « on » en même temps ; `Target Count` = 2, pas de fusion, pas de cluster qui saute |
| T3 | Départ | Une personne se lève et sort de la pièce ; chronométrer jusqu'au passage à « off » de sa zone. `hold_delay` = 10 s puis 30 s | « off » en `hold_delay` + quelques secondes ; jamais avant `hold_delay` |
| T5 | Frappe au clavier | Seul, tape 5 min | zone « on » en continu |
| T6 | Debout | Se lever, rester debout devant son siège 30 s, se rasseoir | noter si la zone tient (Z max) |
| T7 | Passage derrière | Une personne assise ; une autre passe et repasse derrière, à 2–3 m, 1 min | la zone de l'autre place ne s'allume pas ; la cible assise garde son emplacement |
| T8 | Sensibilité | T1 en `low`, `medium`, `high` | `low` doit décrocher (mouvement seulement) ; retenir le plus bas réglage qui tient |
| T9 | Vitesse de déclenchement | Arrivée à sa place en `fast`, `medium`, `slow` ; T4 rejoué en `fast` | délai d'arrivée ≈ 0,5 / 1 / 5 s ; pas de faux positif en `fast` |
| T10 | Positions | Assis immobile 2 min puis bouger lentement d'un côté à l'autre | cadence (mises à jour / s), dispersion X/Y immobile (max − min) |
| T11 | Séance réelle | 1–2 h de travail normal à deux | nombre de décrochages dans l'historique |

## 8. Si un essai échoue

Dans l'ordre :

1. Réglages : sensibilité `high`, `hold_delay` plus long (30–60 s), zones agrandies, interférences régénérées pièce
   vide ; `Work Mode Setting` = `high_reflectivity` si le décor est très métallique (écrans, pieds de bureau).
2. **Zones de séjour** sur chaque siège (`dwell_area_0`, `_1`, même emprise que les zones de détection) avec
   `Dwell Lifetime` = 600 à 1200 (30 à 60 s) : Hi-Link les prévoit pour les cibles à signal faible.
3. Montage : incliner de 10–15° vers le bas, monter ou descendre le radar, vérifier qu'aucun écran ne masque les bustes.
4. **Repli** si la présence immobile reste peu fiable (T1 ou T2) : ajouter un radar **HLK-LD2410** (24 GHz, composant
   ESPHome `ld2410`, connu pour la présence immobile) par place ou pour le bureau, qui fait foi pour la présence, et
   garder le LD6004 **pour les positions seulement** (animations). Si c'est la séparation des deux places qui échoue
   (T2, T7) : soit deux LD2410 orientés chacun vers une place, soit présence globale par le LD2410 et attribution
   gauche / droite par le X du LD6004.

## 9. Résultats

Radar : firmware `…` ; hauteur `… m` ; inclinaison `…°` ; distance radar ↔ places : gauche `… m`, droite `… m` ;
ondulation 3,3 V mesurée `… mV` (ou « non mesurée »).

Valeurs d'usine lues : hold delay `…`, sensibilité `…`, vitesse `…`, plage Z `…`, zones `…`.

| N° | Date / heure | Sensib. | Vitesse | Hold (s) | Interf. | Qui / où | Durée | Zone 0 | Zone 1 | Target Count | Décrochages (nb / durée max) | Verdict | Remarques |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T4a | | | | | non | personne | 20 min | | | | | | |
| T4b | | | | | oui | personne | 20 min | | | | | | |
| T1 | | medium | | | | gauche seul | 5 min | | | | | | |
| T1 | | medium | | | | droite seul | 5 min | | | | | | |
| T1 | | high | | | | gauche seul | 5 min | | | | | | |
| T1 | | high | | | | droite seul | 5 min | | | | | | |
| T2 | | | | | | les deux, immobiles | 5 min | | | | | | |
| T2 | | | | | | les deux, clavier | 5 min | | | | | | |
| T3 | | | | 10 | | départ gauche | — | délai : | | | | | |
| T3 | | | | 30 | | départ droite | — | | délai : | | | | |
| T5 | | | | | | | 5 min | | | | | | |
| T6 | | | | | | | 30 s | | | | | | |
| T7 | | | | | | | 1 min | | | | | | |
| T8 | | low | | | | | 5 min | | | | | | |
| T9 | | | fast | | | | | arrivée : | | | | | |
| T9 | | | slow | | | | | arrivée : | | | | | |
| T10 | | | | | | | 2 min | cadence : | dispersion X/Y : | | | | |
| T11 | | | | | | les deux | 1–2 h | | | | | | |

Conclusion : LD6004 seul / LD6004 + LD2410 / autre : `…`
