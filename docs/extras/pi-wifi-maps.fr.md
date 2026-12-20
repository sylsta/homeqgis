# Cartes Wi-Fi sur un Raspberry Pi

Avec l'[enregistreur sur le robot](robot-recorder.md), un Raspberry Pi (ou toute
machine Linux toujours allumée) peut récupérer chaque passage une fois le robot
revenu sur sa base et construire sa carte, sans QGIS. Le script est
`pi/valetudo_wifi_collect.py` dans le dépôt (pas dans le zip du plugin).

## Ce qu'il écrit {#what-it-writes}

Toutes les quelques minutes (cron), il demande à Valetudo si le robot est à sa base.
Si les mesures du robot contiennent un passage pas encore traité, il les récupère par
SSH et écrit, nommés d'après le début du passage (heure locale du Pi) :

- `wifi_AAAA-MM-JJ_HH-MM.csv` — les mesures ;
- `wifi_AAAA-MM-JJ_HH-MM.png` — murs, sol, le signal interpolé (rouge ≤ −80 dBm,
  jaune −67, vert ≥ −50) et un point par mesure ;
- `wifi_AAAA-MM-JJ_HH-MM.tif` — la carte du signal en GeoTIFF dans le repère du
  plugin : elle se superpose aux couches de carte du plugin ;
- `latest.png`, `latest.tif` — la plus récente ;
- `wifi_full.csv` / `.png` / `.tif` — la **carte complète** de tous les passages,
  mesures moyennées par cellule. `--days N` ne garde que les N derniers jours ;
  `--reset` repart de maintenant.

## L'installer, une fois {#setting-it-up-once}

```sh
sudo apt install python3-numpy python3-gdal      # GDAL seulement pour le GeoTIFF
ssh-keygen -t ed25519                            # si cet utilisateur n'a pas encore de clé
ssh-copy-id root@192.168.50.20                   # connexion par clé au robot
mkdir -p ~/valetudo && cp valetudo_wifi_collect.py ~/valetudo/
python3 ~/valetudo/valetudo_wifi_collect.py --robot 192.168.50.20 -v   # essai
crontab -e    # puis ajoutez :
# */5 * * * * python3 $HOME/valetudo/valetudo_wifi_collect.py --robot 192.168.50.20 -v >> $HOME/valetudo/collect.log 2>&1
```

Les fichiers vont dans `~/valetudo_wifi` (`--out` pour changer ; indiquez alors le
même *Dossier des cartes Wi-Fi* dans les paramètres du Pi). Seuils, taille de cellule
et coefficient IDW ont leurs options (`--help`) ; `--all` reconstruit tous les
passages.

!!! warning "Horloges"
    Les noms des passages viennent de l'horloge du robot, affichée dans le fuseau
    horaire du Pi : gardez le robot synchronisé (réglages NTP de Valetudo) et réglez
    le fuseau horaire du Pi (`sudo timedatectl set-timezone Europe/Paris`).

## Dans QGIS {#in-qgis}

**Charger la carte Wi-Fi du Pi** (onglet Wi-Fi) récupère le passage le plus récent,
ou la carte complète quand **Carte complète** est choisi, et l'ajoute à un groupe
*Cartes Wi-Fi (Pi)* (dans *HomeQGIS › Wi-Fi*) : la carte, stylée avec les seuils du plugin, et ses mesures en
points. Les fichiers sont gardés dans le dossier du profil QGIS
(`valetudo_wifi_maps/`), donc un projet enregistré les retrouve. Il faut une
connexion par clé de votre ordinateur vers le Pi. Le **Journal** du Pi dans le
Terminal suit le `collect.log` du script.
