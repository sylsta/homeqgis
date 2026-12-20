# Fichiers

## À côté du projet {#next-to-the-project}

Une fois le projet enregistré, le plugin écrit dans des dossiers à côté de lui :

```
ma_maison.qgz
history/
    robot_2026-11-20.gpkg        les sorties du robot de la journée (sorties, segments, points)
    home_2026-11-20.gpkg         l'historique Home Assistant que vous avez exporté
map/
    robot_map.gpkg               la carte actuelle du robot (pièces, zones)
    robot_map_a3f9c2e1.gpkg      une par version de la carte
    obstacle_diary.gpkg          chaque obstacle signalé
    obstacles/<id>.jpg           leurs photos
    versions/
        robot_map_2026-11-23.gpkg   la première carte de chaque jour (changements de la carte)
views/
    2026-11-23/093512_431.jpg    ce qu'a vu la caméra, tous les mètres (vues de la caméra)
    camera_views.gpkg
videos/
    valetudo_job_20261122_093012.mp4   la caméra, pendant chaque tâche
wifi/
    robot_wifi.gpkg              les points du relevé Wi-Fi
    robot_wifi_signal.tif        la dernière carte Wi-Fi construite
```

Copiez ou déplacez tout le dossier avec le projet, et tout suit.

## Dans le dossier du profil QGIS {#in-the-qgis-profile-folder}

*Préférences › Profils utilisateurs › Ouvrir le dossier du profil actif* :

| Fichier ou dossier | Quoi |
|---|---|
| `valetudo_room_groups.ini` | vos [groupes de pièces](robot/clean.md#rooms-and-room-groups) |
| `valetudo_backups/` | les [sauvegardes de la configuration](settings.md#backup) (un autre dossier peut être choisi) |
| `valetudo_wifi_maps/` | les cartes Wi-Fi récupérées du Raspberry Pi |

Les paramètres eux-mêmes sont dans les paramètres de QGIS (sous `valetudo/`), et les
jetons et mots de passe dans la base d'authentification de QGIS.
