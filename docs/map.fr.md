# Sur la carte

La carte du robot est affichée en vraies couches QGIS, dans le repère propre au robot
(en centimètres), dans le groupe *HomeQGIS* (voir
[Les groupes de couches](#the-layer-groups)) :

| Couche | Quoi |
|---|---|
| *Valetudo - carte* | pièces, murs, sol (une couleur par pièce, avec son nom) |
| *Valetudo - zones* | les zones interdites et sans serpillière du robot, telles que Valetudo les montre |
| *Valetudo - lignes* | le trajet du robot, son trajet prévu, les murs virtuels |
| *Valetudo - robot* | le robot et sa base |
| *Valetudo - obstacles* | ce que le robot a évité : type, confiance, photo (voir plus bas) |
| *Valetudo - capteurs* | les capteurs Home Assistant que vous avez placés |

![La carte du robot dans QGIS](images/map.png)

## Afficher sur la carte {#show-on-map}

**🗺 Afficher sur la carte** (dans la barre d'état) charge la carte et suit le robot en
direct : Valetudo envoie la carte et l'état du robot à chaque changement, si bien que
la position, l'état et la base suivent en moins d'une seconde (quand ce flux en
direct ne peut pas s'ouvrir, le plugin interroge toutes les quelques secondes à la
place, comme avant). La carte reste là où vous l'avez mise ; pour garder le robot en
vue (en recentrant seulement quand il approche du bord), cochez *Garder le robot en
vue* dans les paramètres, *Configuration de l'interface*. Cliquez de nouveau pour
arrêter.

Dans un projet jamais enregistré, il propose d'abord d'ouvrir le
[projet du robot](first-steps.md#the-robot-project), ou d'enregistrer celui-ci comme
projet du robot : la carte est gardée à côté.

Quand QGIS démarre sans projet, il peut ouvrir le projet du robot et activer
Afficher sur la carte dès que le robot répond (dans la minute) : cochez *Au démarrage
de QGIS sans projet, ouvrir le projet du robot…* dans les paramètres, onglet *Robot*,
*Général* (désactivé par défaut). Un projet que vous ouvrez vous-même n'est pas
touché.

Tant que c'est actif :

- les **outils de carte** apparaissent dans la barre d'outils HomeQGIS (ceux cochés
  dans la [Configuration de l'interface](settings.md#ui-configuration) des
  paramètres) ;
- une petite **fiche d'état** (état, batterie, tâche) se place dans le coin supérieur
  droit de la carte, pour suivre le robot panneau fermé.

## Mesurer {#measuring}

Le repère du robot est un système de coordonnées à part, en centimètres (un Mercator
transverse centré sur 0,0, exact bien en dessous du millimètre à l'échelle d'une
maison), et le projet mesure sur le plan (*Projet › Propriétés › Général*,
ellipsoïde *Aucun*). L'outil de mesure de QGIS, la barre d'échelle, `$length` et
`$area` donnent donc des distances et surfaces réelles : choisissez les mètres dans
l'outil de mesure. Le plugin règle cela quand il affiche la carte ; les couches faites
avant n'avaient pas de système de coordonnées et reçoivent celui-ci.

Ne mettez pas de fond de carte en ligne (OpenStreetMap…) dessous : la maison
apparaîtrait au large de l'Afrique, là où est 0,0. La carte du robot n'est pas
géoréférencée.

## Outils de carte {#map-tools}

| Outil | Ce qu'il fait |
|---|---|
| ![](images/icon-map-views.png){ width=20 } **Vue de la carte** | Une vue toute prête : les couches d'un usage affichées, les autres masquées (voir plus bas). |
| ![](images/icon-pick-rooms.png){ width=20 } **Choisir les pièces sur la carte** | Cliquez une pièce pour la cocher ou la décocher dans l'onglet Nettoyer, que le panneau affiche alors ; clic droit pour son menu (renommer, fusionner, diviser). |
| ![](images/icon-place-sensor.png){ width=20 } **Placer un capteur sur la carte** | Cliquez un point, choisissez un capteur Home Assistant : il s'y affiche avec sa valeur en direct. Clic droit sur un capteur pour le retirer. |
| ![](images/icon-edit-restrictions.png){ width=20 } **Modifier les zones interdites et les murs** | Outil avancé, voir plus bas. |
| ![](images/icon-send-restrictions.png){ width=20 } **Envoyer les zones interdites et les murs au robot…** | Outil avancé, voir plus bas. |

Les outils Zone et Aller à (de l'onglet Nettoyer) reviennent à l'outil Se déplacer
après chaque usage.

## Vues de la carte {#map-views}

**Vue de la carte** (barre d'outils, ou *Extensions › HomeQGIS*) affiche les couches
d'un usage et masque les autres, parmi les couches du plugin :

| Vue | Affiché |
|---|---|
| **Direct** | le robot, son trajet, les obstacles, les zones et les pièces ; les capteurs |
| **Nettoyage** | pièces, zones, zones interdites et murs modifiables, le robot et sa base, changements de la carte, murs en lignes, jours depuis le nettoyage et difficultés |
| **Historique** | les pièces sous les sorties du robot, le journal des obstacles et les vues de la caméra |
| **Wi-Fi** | les pièces sous le relevé et les cartes Wi-Fi |
| **Maison** | les pièces sous les capteurs Home Assistant et la relecture maison |

Vos propres couches, hors du groupe *HomeQGIS*, ne sont pas touchées. Dans un groupe
qu'une vue affiche en entier, les choix faits par les onglets restent (la couche des
points d'un jour reste masquée). Chaque vue est aussi gardée comme thème de carte
QGIS, *HomeQGIS · Direct*… : choisissez-la de nouveau depuis le bouton des thèmes du
panneau Couches, ou pour une carte d'une mise en page. Elle est réenregistrée chaque
fois que vous choisissez la vue (avec les couches ajoutées depuis) : les
modifications faites à ces thèmes dans QGIS ne durent pas.

## Les groupes de couches {#the-layer-groups}

Toutes les couches du plugin sont dans un groupe *HomeQGIS*, un groupe par partie :

| Groupe | Couches |
|---|---|
| *Maison* | les capteurs Home Assistant, la relecture maison |
| *Wi-Fi* | le relevé Wi-Fi, les réseaux vus, la carte Wi-Fi, les cartes du Pi |
| *Historique* | les sorties du robot (un groupe par semaine, puis par jour), jours depuis le nettoyage, difficultés, journal des obstacles, vues de la caméra |
| *Robot* | le robot, son trajet, les obstacles, les zones et les pièces ; les zones interdites et murs modifiables ; changements de la carte, murs en lignes, copies |

Le groupe *Robot* est en bas, parce que les pièces sont remplies : ce qui est dessiné
sur le sol vient au-dessus. Les groupes peuvent être renommés ou repliés : le plugin
les retrouve. Un projet fait par une version précédente est rangé à son ouverture :
ses groupes *Valetudo* et *Historique du robot* et ses couches Wi-Fi vont dans ces
groupes, les copies en trop d'une carte Wi-Fi sont retirées, et un ancien groupe
resté vide disparaît. Une couche à vous n'est jamais déplacée.

## Capteurs sur la carte {#sensors-on-the-map}

**Placer un capteur sur la carte** a besoin du jeton d'accès du serveur Home
Assistant. Il liste les entités `sensor` et `binary_sensor` de Home Assistant
(température, humidité, porte, mouvement, fuite…) ; la valeur est rafraîchie toutes
les 15 s tant que *Afficher sur la carte* est actif. Pour en déplacer un, retirez-le
et placez-le de nouveau. Les positions sont gardées dans les paramètres du plugin,
elles vous suivent donc d'un projet à l'autre.

## Zones interdites et murs virtuels {#no-go-zones-and-virtual-walls}

*Modifier les zones interdites et les murs* charge les restrictions du robot dans
deux couches modifiables : *zones interdites* (polygones, *Interdite* ou *Sans
serpillière*) et *murs virtuels* (lignes). Modifiez-les avec les outils habituels de
QGIS (ajout, déplacement de sommets, accrochage, annulation). Une barre en haut de la
carte propose **Envoyer au robot…** (après confirmation, elles remplacent les
restrictions du robot) et **Annuler les modifications**.

Valetudo veut 4 coins par zone et 2 points par mur : les autres formes sont converties
(rectangle englobant, extrémités de la ligne), et la confirmation le dit.

## Obstacles {#obstacles}

Quand le robot reconnaît des obstacles (chaussures, câbles, déjections d'animaux… ;
robots à caméra IA), Valetudo les met sur sa carte et le plugin les montre dans
*Valetudo - obstacles* : des triangles orange étiquetés de leur type, cerclés de
blanc quand le robot a pris une photo. La table attributaire donne `kind`,
`confidence` (%) et `photo`. **Voir la photo** (une action de la couche : clic droit
sur l'obstacle avec l'outil Identifier, ou dans la table attributaire) la demande au
robot.

Le robot ne voit pas tout ce que voit son lidar comme des obstacles : seulement ce
qu'il a reconnu. Ses balayages lidar bruts ne sont pas disponibles (Valetudo ne les a
pas).

## Journal des obstacles {#obstacle-diary}

La carte ne montre que les obstacles du moment. Le plugin garde chacun de ceux que le
robot signale dans *Journal des obstacles* (`map/obstacle_diary.gpkg`, une fois le
projet enregistré) : type, confiance, première et dernière fois vu, et sa photo,
téléchargée une fois dans `map/obstacles/`. Les points sont semi-transparents : là où
des choses traînent souvent par terre, ils s'empilent et foncent. Survolez-en un
(infobulles activées, *Vue › Afficher les infobulles*) pour voir la photo, ou
utilisez son action *Ouvrir la photo*. Filtrez la table sur `kind` (« Sock »,
« Cable »…) ou sur une date pour retrouver quelque chose.

## Vues de la caméra {#camera-views}

Tant que la caméra tourne et que le robot est sorti — chaque tâche enregistrée le
fait —, le plugin garde une image tous les mètres, dans *Vues de la caméra*
(`views/` à côté du projet) : un petit triangle là où était le robot, pointé là où il
regardait. Survolez-le (infobulles activées) pour voir l'image ; son action *Ouvrir
l'image* l'ouvre. Un street view de votre maison, à hauteur de robot. Décochez
*Placer ce que voit la caméra sur la carte* dans les paramètres (onglet *Robot*,
caméra) pour l'arrêter ; une tâche de quelques centaines de mètres garde quelques
centaines de petites images.

## Ce que dit l'historique {#what-the-history-tells}

Depuis *Extensions › HomeQGIS*, sur les derniers jours que vous choisissez (30 par
défaut) :

- **Jours depuis le dernier nettoyage de chaque endroit…** — le sol coloré selon le
  temps écoulé depuis le dernier passage du robot : vert aujourd'hui, puis jaune,
  orange, rouge, et rouge sombre hachuré là où il n'a pas nettoyé du tout sur ces
  jours. Ses trajets sont élargis à la bande qu'il nettoie (environ 32 cm). Les coins
  qu'il n'atteint jamais se voient tout de suite.
- **Où le robot a des difficultés…** — des cercles orange là où il est resté coincé
  (il est resté à moins de 30 cm pendant 45 s ou plus en travaillant) et des croix
  rouges là où il est passé en erreur. Là où les cercles s'empilent, quelque chose
  gêne : un câble, une chaise, le bord d'un tapis.

Les deux ont besoin de l'historique, enregistré par le plugin tant que QGIS tourne
(voir [Historique](robot/history.md)).

## Changements de la carte {#map-changes}

Le plugin garde la première carte de chaque jour dans `map/versions/` (une fois le
projet enregistré). *Extensions › HomeQGIS › **Comparer la carte avec un jour
précédent…*** montre dans une couche *Changements de la carte depuis le …* ce qui
diffère de la carte du jour choisi :

| Couleur | Changement |
|---|---|
| rouge | mur ou meuble qui n'était pas là (une chaise déplacée, une porte fermée) |
| bleu | mur ou meuble qui a disparu |
| vert | sol que le robot atteint désormais |
| orange | sol qu'il n'atteint plus |

La carte est redessinée à chaque passage, donc les petits décalages (environ un
pixel, 7,5 cm) et les morceaux de moins de 100 cm² de mur ou 0,05 m² de sol ne
comptent pas comme des changements. La table donne la surface de chaque changement
en m².

## Les murs en lignes {#the-walls-as-lines}

*Extensions › HomeQGIS › **Tracer les murs en lignes*** trace le contour du sol,
simplifié, dans *Valetudo - murs (lignes)* : les murs vus de l'intérieur des pièces,
avec leur longueur en m, pour des plans et des mesures. Il est gardé dans
`map/robot_map.gpkg` une fois le projet enregistré ; relancez-le après une nouvelle
carte.

## La carte du robot elle-même {#the-robots-map-itself}

Dans *Extensions › HomeQGIS*, affichées seulement pour les robots qui les proposent :

- **Copies de la carte…** — les copies de sa carte que garde le robot (certains
  Roborock) : **Afficher sur la carte** en dessine une par-dessus la carte actuelle,
  dans une couche *Copie de la carte du …*, et **Restaurer…** la remet sur le robot
  (demandé d'abord).
- **Nouveau passage de cartographie…** — le robot explore la maison pour redessiner sa
  carte, sans nettoyer (Eureka J15, certains Midea, Dreame et Roborock).
- **Réinitialiser la carte…** — supprime la carte du robot, avec ses pièces et leurs
  noms, les zones interdites et les programmations qui nettoient des pièces données
  (demandé deux fois).

Quand le robot constate que la maison a changé et dessine une nouvelle carte
(certains Dreame), un message demande s'il faut **Garder la nouvelle carte** ou
**Garder l'ancienne**. *Comparer la carte avec un jour précédent* aide à voir ce qui
a changé.

## Enregistrée avec le projet {#saved-with-the-project}

Une fois le projet enregistré :

- la carte (pièces, murs, sol) et ses zones sont gardées dans `map/robot_map.gpkg` à
  côté du projet, elles s'affichent donc à la réouverture du projet, même robot
  éteint ;
- chaque version de la carte (après une nouvelle cartographie) est aussi gardée en
  `map/robot_map_<id de carte>.gpkg` ; les sorties de l'historique portent le même
  id de carte.

Le robot, son trajet et les capteurs restent des couches temporaires, remplies tant
que le robot répond. Rouvrir un projet réutilise ses couches au lieu d'en ajouter une
deuxième série.
