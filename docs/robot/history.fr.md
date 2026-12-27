# Historique

Chaque sortie du robot, de son départ de la base à son retour, est enregistrée tant
que QGIS tourne — panneau ouvert ou non.

![L'onglet Historique](../images/history.png)

## Ce qui est enregistré {#what-is-recorded}

Un GeoPackage par jour, `<dossier du projet>/history/robot_AAAA-MM-JJ.gpkg` (une
sortie qui passe minuit reste dans le fichier du jour où elle a commencé), avec trois
couches :

| Couche | Une entité par | Attributs principaux |
|---|---|---|
| `outings` | sortie (ligne) | début, fin, durée, distance, activités, `job_type`, `scheduled`, pièces, surface, résultat, `source` |
| `segments` | activité continue au sein d'une sortie (ligne) | `activity`, détail (pièces, zone, point, tout le logement), `job_type`, `scheduled` |
| `points` | relevé, environ toutes les 2 s en mouvement | heure, `activity`, état, batterie, signal Wi-Fi, `source` |

- `activity` : `cleaning`, `go_to`, `returning`, `manual`, `mapping` ou `other`.
- `job_type` : `vacuum`, `mop` ou `both`.
- `scheduled` : la sortie a commencé dans les deux minutes d'une minuterie du robot,
  et pas depuis le plugin.
- `rooms` : les pièces que Valetudo devait nettoyer, ou, pour un nettoyage de tout le
  logement, les pièces où la ligne de la sortie a passé un peu de temps (au moins
  3 m et 5 % de sa longueur).
- Lignes : les relevés arrivent toutes les quelques secondes, donc à eux seuls ils
  coupent droit à travers la pièce. À la fin d'une sortie, la sortie et ses segments
  prennent la ligne précise du trajet de Valetudo pour ce nettoyage, coupée là où
  l'activité a changé. Les points restent les relevés eux-mêmes. Les sorties
  enregistrées avant ce changement gardent leurs lignes droites.
- Le temps passé sur la base n'est pas enregistré.

!!! note "Enregistrez d'abord le projet"
    Le dossier de l'historique est à côté du projet. Tant que le projet n'est pas
    enregistré (voir [le projet du robot](../first-steps.md#the-robot-project)), la
    sortie en cours est gardée en mémoire et un message propose d'enregistrer le
    projet.

Désactivez-le dans les paramètres : onglet *Robot*, *Historique*.

## L'onglet Historique {#the-history-tab}

Les sorties d'un **jour**, d'une **semaine**, d'un **mois** ou d'une **année**
(◀ ▶, *Aujourd'hui*) : début (avec un réveil quand une programmation l'a lancée), durée,
activités, tâche, pièces, issue, et les totaux. Une semaine ou un mois est groupé
par jour ; une année par mois, replié, avec la date devant chaque sortie.

- **Sélectionner** une sortie déjà sur la carte l'y sélectionne et zoome dessus.
- **Charger sur la carte** (ou un double-clic) ajoute le jour, ou toute la semaine,
  le mois ou l'année (seulement le jour de la sortie sélectionnée pour un mois ou une
  année), sous *HomeQGIS › Historique › Semaine NN · AAAA › jour* : les segments
  colorés par activité sur un halo clair de chaque sortie, et les points, masqués au
  départ.
- **Rejouer** joue la sortie sélectionnée (ou le jour) dans le **contrôleur
  temporel** de QGIS : le robot va d'une position enregistrée à la suivante, et son
  parcours se dessine derrière lui, coloré par activité. Les moments sans
  enregistrement sont sautés, et aucune ligne ne traverse un trou de l'enregistrement.
  À côté, la vitesse : *Rapide (30 s)*, *Normal (1 min)* ou *Point par point* (chaque
  position, 10 par seconde). Le robot et son parcours sont des couches temporaires
  (*HomeQGIS › Replay en cours*) ; la position actuelle du robot et les jours sur la carte sont
  masqués pendant ce temps.
- **Avec sa vidéo** : quand la caméra a filmé la sortie, le replay bascule sur l'onglet
  [Caméra](camera.md) et montre l'image du moment (une toutes les 2 secondes de vidéo
  environ), en phase avec la carte : la pause et le curseur agissent sur les deux. Les
  vidéos sont reconnues à la date et l'heure de leur nom, parmi celles du groupe
  [Enregistrements](camera.md#recordings) ; il faut ffmpeg.
- **Arrêter le replay** (affiché pendant un replay, aussi sous sa vidéo) remet la carte comme avant : les
  couches affichées auparavant, plus de filtre temporel, les couches du replay
  retirées.
- **Ouvrir le dossier** ouvre le dossier de l'historique.

Les couches déjà sur la carte sont rafraîchies à mesure que de nouveaux relevés sont
écrits.

## Sorties faites pendant que QGIS était fermé {#outings-made-while-qgis-was-closed}

- **Depuis le robot** : quand l'[enregistreur Wi-Fi](../extras/robot-recorder.md) est
  installé sur le robot, il enregistre la position et l'état du robot chaque fois
  qu'il bouge. À chaque connexion du plugin (ou avec **Depuis le robot**), les
  sorties que QGIS n'a pas vues sont ajoutées (`source` = `robot`). Celles déjà
  enregistrées sont ignorées, et les heures sont corrigées quand l'horloge du robot
  est décalée. Ces sorties n'ont ni type de tâche, ni pièces, ni résultat :
  l'enregistreur ne voit que le robot bouger.
- **Depuis le trajet de Valetudo** : quand QGIS démarre alors que le robot est
  sorti, ou rate une partie d'une sortie, la ligne de la sortie est prise du trajet
  de Valetudo pour ce nettoyage (`source` = `live+path`).
