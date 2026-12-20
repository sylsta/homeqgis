# Wi-Fi

Le signal Wi-Fi du robot maintenant, et des cartes de ce signal dans toute la maison.

![L'onglet Wi-Fi](../images/wifi.png)

## Signal et seuils {#signal-and-thresholds}

Le signal maintenant, avec un graphique des 10 dernières minutes, et les trois seuils
de couleur (vert, jaune, rouge à partir de), utilisés par la barre d'état, le
graphique et les cartes.

## Relevé avec QGIS ouvert {#survey-with-qgis-open}

**Relevé Wi-Fi** lit le signal du robot à intervalles réguliers et le stocke comme un
point à la position du robot (couche *Relevé Wi-Fi* : `signal` en dBm, `frequency`,
`ssid`, `time`).

1. Lancez un nettoyage et laissez le robot aller partout.
2. Cliquez de nouveau sur le bouton : les points sont interpolés (IDW) en un raster
   *Signal Wi-Fi (dBm)*, découpé aux pièces, coloré selon les seuils fixes — pour que
   deux relevés puissent être comparés.

Plusieurs enregistrements s'ajoutent à la même couche pour une carte plus lisse.
**Construire la carte Wi-Fi** la reconstruit, à partir des seuls points sélectionnés
s'il y en a (par ex. une bande Wi-Fi). Chaque valeur (intervalle, distance minimale,
taille de cellule, coefficient IDW, seuils, opacité, découpage) est dans les
paramètres, onglet *Relevé Wi-Fi*.

Une fois le projet enregistré, les points sont gardés dans `wifi/robot_wifi.gpkg` et
la carte dans `wifi/robot_wifi_signal.tif`, à côté du projet.

## Les autres réseaux Wi-Fi {#the-other-wi-fi-networks}

Les robots qui savent scanner (le scan Wi-Fi de Valetudo : la plupart des Dreame,
Roborock et Viomi, l'Eureka J15 Max Ultra ; pas le J15 Pro Ultra, où un scan prend
des minutes) listent chaque réseau qu'ils voient, avec son signal. Sur les autres, le
bouton n'est pas affiché. Pendant un relevé, le plugin demande un scan toutes les
15 s une fois que le robot a bougé, et ajoute un point par réseau dans *Réseaux Wi-Fi
vus* (`ssid`, `bssid` — un par point d'accès ou par bande —, `signal`, `time`).
**Scanner les réseaux Wi-Fi ici** (onglet Wi-Fi) fait un scan là où se trouve le
robot.

Filtrez la couche sur un `bssid` pour voir où un point d'accès ou un répéteur est
capté, ou sur un `ssid` pour les réseaux de vos voisins. Valetudo répond à un scan en
2 s environ, avec le scan précédent si un nouveau prend plus de temps : un point peut
alors dater de quelques secondes. Les réseaux vus sont aussi gardés dans
`wifi/robot_wifi.gpkg`.

!!! tip
    Vérifiez d'abord dans le Swagger UI de Valetudo (`http://<robot>/swagger/`) que
    `WifiConfigurationCapability` renvoie un `signal` frais à chaque appel. S'il est
    mis en cache, utilisez un intervalle de lecture plus long.

## Relevé enregistré sur le robot {#survey-recorded-on-the-robot}

Pour que QGIS n'ait pas à rester ouvert : voir
[l'enregistreur Wi-Fi sur le robot](../extras/robot-recorder.md) (outils avancés).

## Cartes construites sur un Raspberry Pi {#maps-built-on-a-raspberry-pi}

Un Pi peut récupérer chaque passage et construire sa carte tout seul ; **Charger la
carte Wi-Fi du Pi** amène la plus récente (ou la carte complète de tous les passages)
dans QGIS ; le bouton de la barre d'outils charge celle choisie en dernier (*Dernier
passage* ou *Carte complète*, onglet Wi-Fi). Tant que le Pi n'a pas encore de carte de
tous les passages, il charge le dernier passage à la place. Voir
[Cartes Wi-Fi sur un Raspberry Pi](../extras/pi-wifi-maps.md).
