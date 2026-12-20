# HomeQGIS

*Domotique* + QGIS : un centre de contrôle de la maison dans QGIS.

HomeQGIS est né pour afficher et piloter un robot aspirateur
[Valetudo](https://valetudo.cloud) depuis QGIS, en local et sans aucun cloud. Il
surveille et pilote désormais aussi la maison autour : Home Assistant et ses
appareils, un Raspberry Pi, des ordinateurs Linux et Windows, Kodi et tout service
web.

![Le panneau HomeQGIS à côté de la carte du robot](images/overview.png)

## Ce qu'il fait {#what-it-does}

**Le robot**

- Sa carte en vraies couches SIG : pièces, murs, le robot et son trajet, en direct.
- Le nettoyage par pièce, par vos propres groupes de pièces, par une zone dessinée sur
  la carte, ou *Aller à* un point.
- Les pièces renommées, fusionnées ou divisées, et les zones interdites et murs
  virtuels modifiés avec les outils de QGIS.
- La programmation de Valetudo en vue semaine, la caméra (avec enregistrement), le
  signal Wi-Fi en cartes, les consommables et la station d'accueil.
- Un historique de chaque sortie, un GeoPackage par jour, rejoué avec le contrôleur
  temporel.

**La maison**

- Les appareils de Home Assistant par pièce ou par intégration, avec leurs valeurs,
  leur batterie et la qualité de leur lien Zigbee ; lumières et prises allumées ou
  éteintes.
- Des graphiques tirés de l'historique de Home Assistant, des pièces comparées, et
  les pièces colorées sur la carte au fil de la journée.

**Les serveurs**

- Un cadre par serveur avec son état, son horloge, sa durée de fonctionnement, sa
  charge, sa mémoire, son disque et sa température.
- Son interface web, son bureau à distance (VNC, RDP) et une session SSH en un clic,
  et une console et un journal dans QGIS.

Tout est local : le plugin parle directement au robot, à Home Assistant et à vos
ordinateurs. Les jetons et mots de passe sont gardés chiffrés dans la base
d'authentification de QGIS.

## Par où commencer {#where-to-start}

1. [Installer le plugin](install.md).
2. [Premiers pas](first-steps.md) : ajouter votre robot et ouvrir le panneau.
3. [Le panneau](panel.md) : comment il est organisé.

Le plugin est disponible en anglais et en français : son interface suit la langue
de QGIS. Ce manuel est en anglais et en français (le sélecteur de langue en haut).
