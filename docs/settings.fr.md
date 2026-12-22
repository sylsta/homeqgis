# Paramètres

*Préférences › Options › HomeQGIS*, ou **⚙** dans le panneau. Comme sur chaque page
des Options, **OK** applique et **Annuler** n'enregistre rien.

## Chercher dans les paramètres {#searching-the-settings}

La zone au-dessus des onglets trouve un paramètre par un mot de son nom ou de son
explication : `volume`, `ffmpeg`, `jeton`, `intervalle`… (deux lettres au moins,
dans n'importe quel ordre, accents ignorés). Elle ouvre l'onglet où se trouve le
premier, déplie sa section, y fait défiler et le marque en orange ; les autres
correspondances sont marquées en jaune, et chaque onglet dit combien il en contient,
par ex. *Robot (3)*.

**Entrée** ou **▼** va à la correspondance suivante, **Maj+Entrée** ou **▲** à la
précédente (*2 / 7* dit où vous en êtes) ; **Échap** efface la recherche. La zone de
recherche propre à QGIS, en haut à gauche de la fenêtre Options, les trouve aussi
mais n'ouvre pas les onglets de cette page.

## Serveurs {#servers}

Les serveurs avec lesquels travaille le plugin, dans l'ordre du panneau. Il n'y en a
aucun au départ.

![L'onglet Serveurs des paramètres](images/settings-servers.png)

- **Ajouter** un serveur d'un type : *Robot Valetudo*, *Raspberry Pi*, *Home
  Assistant*, *Kodi*, *Ordinateur Linux*, *Ordinateur Windows*, *Service web*.
- **⧉** duplique le serveur sélectionné (ses jetons et mots de passe aussi), **－**
  le supprime, **▲ ▼** le déplacent.
- À droite : son **Nom**, **Afficher dans la barre d'état**, les champs de son type,
  et **Tester la connexion**.
- Avec plusieurs robots, **Robot utilisé** choisit celui avec lequel travaillent le
  panneau et la carte.

### Champs par type {#fields-by-type}

| Type | Champs |
|---|---|
| Robot Valetudo | adresse ; authentification (facultative, si la connexion HTTP de Valetudo est activée) ; utilisateur et port SSH (pour le redémarrage, la console et le journal ; `root`, 22) |
| Raspberry Pi | adresse ; adresse MAC ; utilisateur SSH (`pi`) et port ; dossier des cartes Wi-Fi ; adresse web ; bureau à distance |
| Ordinateur Linux | adresse ; adresse MAC ; utilisateur SSH (`root`) et port ; commande du journal (vide : automatique) ; adresse web ; bureau à distance |
| Ordinateur Windows | adresse ; adresse MAC ; serveur OpenSSH (à cocher s'il en a un), utilisateur et port SSH ; adresse web ; bureau à distance (RDP par défaut) |
| Home Assistant | adresse ; tourne sur ; adresse MAC ; jeton d'accès ; adresse, utilisateur (`root`), mot de passe et port SSH ; commande du journal |
| Kodi | adresse ; tourne sur ; adresse MAC ; nom d'utilisateur et mot de passe |
| Service web | adresse ; tourne sur |

Une adresse SSH peut être saisie avec un utilisateur ou un port
(`root@ha.lan:2222`) : ils en sont tirés.

### Tourne sur {#runs-on}

Home Assistant, Kodi et les services web peuvent **tourner sur** un ordinateur Linux,
un Pi ou un ordinateur Windows de la liste. Leur adresse prend alors l'hôte de cet
ordinateur, avec leur propre port, et leur SSH et leur bureau à distance vont vers
cet ordinateur.

### Wake-on-LAN {#wake-on-lan}

L'**adresse MAC** d'une machine (`aa:bb:cc:dd:ee:ff` ; `-` ou aucun séparateur
conviennent aussi, affichée en rouge tant qu'elle n'est pas valide) ajoute un bouton
**Wake-on-LAN** à son cadre. Un serveur qui *tourne sur* un ordinateur de la liste
utilise l'adresse MAC de cet ordinateur quand la sienne est vide. La machine doit
l'autoriser : Wake-on-LAN activé dans son BIOS/UEFI et sur sa carte réseau (sous
Linux, `ethtool -s <carte> wol g`), en général sur une connexion filaire.

### Bureau à distance {#remote-desktop}

Pour les Pi, ordinateurs Linux et Windows : **VNC**, **RDP** ou les deux, leurs
ports (5900, 3389), l'utilisateur, et **Par SSH** (un tunnel chiffré ; actif par
défaut sauf pour Windows). **Programmes de bureau à distance**, sous le formulaire :
la commande à utiliser pour VNC et pour RDP, avec `{host}`, `{port}`, `{user}` et
`{userat}` (l'utilisateur et @, ou rien) ; vide, c'est le programme trouvé qui sert
(affiché en gris).

### Home Assistant {#home-assistant}

Le jeton est un **jeton d'accès longue durée**, créé dans Home Assistant sur votre
page de profil (*Sécurité › Jetons d'accès longue durée*). Sans lui, le plugin peut
seulement vérifier que Home Assistant répond (*Sans jeton*) ; la section Maison et
les capteurs en ont besoin.

Pour la console et le journal sous Home Assistant OS, installez le module
**Terminal & SSH**, réglez son port dans les paramètres *Réseau* du module, puis
collez votre clé publique (`~/.ssh/id_ed25519.pub`) dans son option
`authorized_keys`, ou définissez-y un mot de passe, à saisir aussi dans le champ
*Mot de passe SSH* du plugin (OpenSSH 8.4 ou plus récent). Sans adresse SSH, c'est
l'hôte de Home Assistant lui-même qui sert, en `root`.

### Kodi {#kodi}

Dans Kodi : *Paramètres › Services › Contrôle*, activez **Autoriser le contrôle à
distance via HTTP** et définissez un nom d'utilisateur et un mot de passe (port 8080
par défaut).

!!! note "Jetons et mots de passe"
    Ils sont stockés chiffrés dans la base d'authentification de QGIS, qui peut
    demander son mot de passe principal. Ils n'apparaissent jamais sur une ligne de
    commande ni dans un fichier.

## Robot {#robot}

- **Général** : rafraîchissement du suivi ; le **projet du robot** (le projet QGIS à
  côté duquel sont gardés la carte, l'historique et les cartes Wi-Fi du robot) ; au
  démarrage de QGIS sans projet, ouvrir le projet du robot et afficher le robot sur
  la carte (désactivé par défaut) ; **outils avancés** ; *Modifier les groupes de
  pièces…*.
- **Caméra** : URL du flux (vide : `tcp://<robot>:8555`), chemin de ffmpeg, largeur
  de la vidéo ; *Enregistrer la caméra dès que le robot roule* (actif par défaut,
  voir [Caméra](robot/camera.md)).
- **Notifications** : prévenir quand un réservoir de la station est vide, plein ou
  absent.
- **Historique** : enregistrer les sorties du robot.

## Relevé Wi-Fi {#wi-fi-survey}

Intervalle de lecture, distance minimale entre les points, âge maximal de la position
du robot, taille de cellule de la carte, coefficient IDW, les trois seuils (mauvais,
moyen, bon), opacité de la carte, découpage aux pièces. Voir [Wi-Fi](robot/wifi.md).

## Configuration de l'interface {#ui-configuration}

Deux listes côte à côte, appliquées avec **OK** :

- **Onglets du robot** : les onglets latéraux de la section Robot du panneau, et leur
  ordre. Cochez ceux à afficher (au moins un) ; faites-les glisser, ou déplacez celui
  sélectionné avec ▲ ▼ (de haut en bas). *Ordre par défaut* (Nettoyer, Programmation,
  Historique, Caméra, Wi-Fi, Réglages du robot, Maintenance) garde les coches. Un
  onglet masqué fait toujours son travail (la caméra enregistre toujours les tâches
  du robot, l'historique est toujours écrit), et ce qui y mène (le bouton caméra de
  la barre d'état, un avertissement) le réaffiche jusqu'au redémarrage de QGIS.
- **Barre d'outils** : les commandes qu'affiche la barre d'outils HomeQGIS, et leur
  ordre. Cochez celles à afficher ; faites-les glisser, ou déplacez celle
  sélectionnée avec ▲ ▼ : la barre d'outils suit la liste de gauche à droite
  (*Ordre par défaut* la remet, coches gardées). Commandes : le panneau, *Afficher sur
  la carte*, *Tout nettoyer*, *Retour à la base*, *Nettoyer une zone…*, *Aller à…*,
  *Piloter à la main…*, *Paramètres…*, *Rester hors ligne*, et les outils de carte,
  dont *Vue de la carte* (marqués *avec Afficher sur la carte* : affichés seulement quand il est actif, mis à
  part des autres commandes ; les avancés seulement avec *Outils avancés*).
- **Barre d'état** : serveurs en pastille colorée au lieu d'une étiquette *À
  l'antenne* / *Hors antenne*.
- **Carte** : *Garder le robot en vue quand Afficher sur la carte est actif* recentre
  la carte quand le robot approche du bord. Désactivé par défaut : la carte reste là
  où vous l'avez mise.
- **Rester hors ligne** : *Démarrer hors ligne* (activé par défaut : QGIS démarre
  avec [Rester hors ligne](panel.md#stay-offline) actif) ; ce qui est encore joint
  quand il est actif : *Le robot*, *Home Assistant*, *Les autres serveurs* (aucun
  par défaut).

## Sauvegarde {#backup}

- **Enregistrer maintenant** écrit toute la configuration dans un nouveau fichier,
  `homeqgis_config_AAAAMMJJ_HHMMSS.json` (tous les paramètres, les serveurs, les
  groupes de pièces, les choix du panneau), dans un dossier de votre choix (par
  défaut `valetudo_backups` dans le dossier du profil QGIS). Il applique d'abord les
  valeurs à l'écran, comme OK.
- **Charger la sélection…** (ou un double-clic) et **Charger un fichier…** remplacent
  aussitôt la configuration, après confirmation.
- Les jetons et mots de passe restent hors des fichiers sauf si vous cochez
  **Inclure les jetons et mots de passe** : ils sont alors écrits en clair (le fichier
  n'est lisible que par vous).
- **Réinitialiser** revient aux valeurs par défaut (aucun serveur, aucun jeton, aucun
  groupe de pièces) après avoir enregistré une sauvegarde, pour pouvoir annuler.

## À propos {#about}

Ce que fait le plugin, son auteur et sa licence, des liens, et le système sur lequel
il tourne (QGIS, Qt, Python, si `ffmpeg` et `ssh` sont trouvés), avec **Copier les
informations système** pour un rapport de bug. Aussi dans **⋮ › À propos…** du
panneau.
