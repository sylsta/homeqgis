# Premiers pas

## L'assistant de configuration {#the-setup-assistant}

Quand QGIS démarre sans robot configuré, un message propose **Configurer…**.
L'assistant (aussi dans *Extensions › HomeQGIS › Assistant de configuration…*)
demande :

1. **L'adresse de votre robot**, par ex. `http://192.168.1.23`, avec un test.
2. **Les autres serveurs que vous avez** : Raspberry Pi, NUC (ordinateur Linux),
   Home Assistant, Kodi. Cochez ceux que vous avez et donnez leur adresse.

**Terminer** les enregistre et ouvre le panneau. Tout se change ensuite dans les
paramètres.

![L'assistant de configuration](images/setup-assistant.png)

## Ajouter le robot à la main {#adding-the-robot-by-hand}

1. *Préférences › Options › HomeQGIS* (ou *Extensions › HomeQGIS › Paramètres…*).
2. Onglet **Serveurs** : **Ajouter › Robot Valetudo**.
3. Saisissez son **Adresse** (par ex. `http://192.168.1.23`), puis **Tester la
   connexion** : il répond avec le modèle du robot.
4. **OK**. Comme sur toute page des Options, *Annuler* n'enregistre rien.

Voir [Paramètres › Serveurs](settings.md#servers) pour les autres types de serveurs.

## Ouvrir le panneau {#opening-the-panel}

Cliquez sur le bouton HomeQGIS de la barre d'outils (ou *Extensions › HomeQGIS ›
Panneau HomeQGIS*). Le panneau s'ancre sur le côté de QGIS comme tout panneau :
faites glisser son titre pour le déplacer, ou le détacher dans sa propre fenêtre.

Cliquez ensuite sur **🗺 Afficher sur la carte** dans la barre d'état du panneau :
la carte du robot apparaît dans le projet en cours, avec le robot dessus.

![La barre d'état, avec Afficher sur la carte](images/strip.png)

## Simple d'abord, avancé ensuite {#simple-first-advanced-later}

Une nouvelle installation masque les **outils avancés** (consoles et journaux dans
QGIS, l'enregistreur Wi-Fi sur le robot, le suivi du démarrage, la modification des
zones interdites), pour que la première prise en main reste simple. Activez-les dans
**⋮ › Outils avancés** du panneau, ou dans l'onglet *Robot* des paramètres.

## Le projet du robot {#the-robot-project}

La [carte](map.md#saved-with-the-project), l'[historique](robot/history.md) et le
[relevé Wi-Fi](robot/wifi.md) du robot sont gardés dans des
[dossiers à côté du projet](files.md) : le plugin ne les charge donc jamais dans un
projet qui n'a jamais été enregistré.

La première fois que vous cliquez sur **🗺 Afficher sur la carte** dans un tel projet,
il propose de l'enregistrer comme **projet du robot** (dans un dossier à lui,
`~/HomeQGIS/robot.qgz` par défaut). Une fois un projet du robot défini, il propose de
l'ouvrir à la place. Le projet du robot est affiché, et se change, dans l'onglet
*Robot* des paramètres, *Général*.

Afficher sur la carte fonctionne aussi dans tout autre projet enregistré : les
couches du robot vont alors dans des dossiers à côté de celui-ci.
