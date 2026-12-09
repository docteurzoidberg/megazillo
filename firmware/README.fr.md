# Firmware de Megazillo

[English](README.md) | **Français**

Le firmware de Megazillo **n'est pas dans ce dépôt**. Il est dans le socle zilloscope,
[**zilloscope-sdk**](https://github.com/docteurzoidberg/zilloscope-sdk), projet [`projects/megazillo/`](https://github.com/docteurzoidberg/zilloscope-sdk/tree/main/projects/megazillo) :
configuration ESPHome de l'appareil, écrans et effets, simulateur, carte et tableau Home Assistant, add-on
« Zilloscope Cast ».

Documentation du socle : [**documentation Zilloscope**](https://docteurzoidberg.github.io/zilloscope-docs/fr/), en particulier
[flasher le firmware](https://docteurzoidberg.github.io/zilloscope-docs/fr/user/firmware/flash) et [Home Assistant](https://docteurzoidberg.github.io/zilloscope-docs/fr/user/home-assistant/overview).

## Dans ce dossier

| Fichier | Contenu |
|---|---|
| `devices/radar-test.yaml` | banc d'essai autonome du radar de présence HLK-LD6004 sur un ESP32-S3-DevKitC-1, hors du firmware de l'afficheur ; protocole dans [`docs/fr/presence-radar-test.md`](../docs/fr/presence-radar-test.md) |
