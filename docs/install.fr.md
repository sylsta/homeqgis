# Installation

## Prérequis {#requirements}

- **QGIS 3.38 ou plus récent** (Qt 5 ou Qt 6).
- Un robot aspirateur sous **[Valetudo](https://valetudo.cloud)**, joignable sur
  votre réseau.
- En option, selon ce que vous utilisez :

| Pour | Il faut |
|---|---|
| Caméra, enregistrement vidéo | **ffmpeg** (5.1 ou plus récent, avec libx264 pour l'enregistrement) |
| Redémarrage, consoles, journaux, état des serveurs | un **client SSH** et une connexion par clé aux machines |
| Section Maison, capteurs sur la carte | un jeton d'accès longue durée **Home Assistant** |
| Bureau à distance | un programme VNC ou RDP (Remmina, TigerVNC, xfreerdp, mstsc…) |

## Depuis une version publiée (recommandé) {#from-a-release-recommended}

1. Dans les [versions du dépôt](https://github.com/sylsta/homeqgis/releases),
   téléchargez `homeQGIS-<version>.zip` (traduction française et ce manuel inclus).
2. Dans QGIS : *Extensions › Installer/Gérer les extensions › Installer depuis un
   ZIP*, choisissez ce fichier, puis **Installer l'extension**.

Une fois HomeQGIS publié sur plugins.qgis.org, il est aussi dans *Extensions ›
Installer/Gérer les extensions* (cherchez « HomeQGIS »), et QGIS propose ses mises à
jour.

## Pour le développement {#for-development}

1. Dans QGIS : *Préférences › Profils utilisateurs › Ouvrir le dossier du profil
   actif*.
2. Allez dans `python/plugins/` (créez-le si besoin).
3. Copiez-y le dossier `homeQGIS` du dépôt, ou mieux, faites-y un lien symbolique,
   pour que chaque `git pull` soit pris en compte.
4. Redémarrez QGIS et activez **HomeQGIS** dans *Extensions › Installer/Gérer les
   extensions › Installées*.

!!! tip
    L'extension **Plugin Reloader** recharge le code après une modification sans
    redémarrer QGIS.

## Construire le zip vous-même {#building-the-zip-yourself}

Depuis le dépôt, avec `python3`, `zip` et mkdocs (avec mkdocs-material et
mkdocs-static-i18n). Sous Debian ou Ubuntu :

```sh
sudo apt install zip python3-pyqt5 pipx
pipx install mkdocs && pipx inject mkdocs mkdocs-material mkdocs-static-i18n
```

(ou mkdocs dans un environnement virtuel, donné par
`make zip MKDOCS=<venv>/bin/mkdocs`). Le `lrelease` de Qt (`qttools5-dev-tools`)
ne sert qu'à compiler une traduction modifiée (`make translations`).

| Commande | Ce qu'elle fait |
|---|---|
| `make` | liste les commandes, avec la version |
| `make check` | les mêmes vérifications que GitHub (syntaxe, noms, traductions, formulaires, changelog, tests) |
| `make zip` | `dist/homeQGIS-<version>.zip` : vérifications, traduction française, manuel inclus |
| `make install` | copie le plugin dans un profil QGIS (`PROFILE=default`) |
| `make release` | pose l'étiquette `v<version>` sur un `main` validé et poussé (version `X.Y.Z`) |
| `make clean` | supprime ce que la construction a produit |

Pousser l'étiquette fait construire par GitHub le zip, la version publiée et l'envoi
sur plugins.qgis.org : voir `PUBLISHING.md` dans le dépôt.

## Mettre à jour {#updating}

Installez le nouveau zip de la même façon : QGIS remplace le plugin. Vos paramètres,
groupes de pièces et historique sont conservés. Avant une grosse mise à jour, une
[sauvegarde de la configuration](settings.md#backup) ne fait pas de mal.

!!! note "Depuis DomotiQGIS"
    Le plugin s'appelait **DomotiQGIS** (dossier `valetudo_qgis`). HomeQGIS (dossier
    `homeQGIS`) s'installe à côté, pas par-dessus : désinstallez DomotiQGIS dans
    *Extensions › Installer/Gérer les extensions › Installées* (HomeQGIS vous le
    rappelle tant que les deux sont là). Vos paramètres, jetons, projets, historique
    et sauvegardes sont conservés. De même pour une copie installée un temps dans un
    dossier `homeqgis` (en minuscules) : désinstallez-la, ou supprimez ce dossier. Si
    vous utilisiez le [lanceur d'application](app.md), recréez-le : il utilise
    désormais un profil *HomeQGIS*.
