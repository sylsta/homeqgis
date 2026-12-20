# HomeQGIS comme application

HomeQGIS peut démarrer comme une application à part : un raccourci sur le bureau
ouvre QGIS dans un **profil à lui**, avec le
[projet du robot](first-steps.md#the-robot-project), le robot sur la carte et le
panneau HomeQGIS. Les autres barres d'outils et panneaux de QGIS sont masqués. Votre
QGIS habituel, ses extensions et ses paramètres ne sont pas modifiés.

C'est toujours QGIS en dessous : QGIS doit être installé, et il démarre aussi vite
que QGIS.

## Créer le lanceur {#create-the-launcher}

*Extensions › HomeQGIS › Créer le lanceur d'application…* :

- **Projet du robot** : le projet qu'ouvre l'application (le projet du robot des
  paramètres, sinon le projet courant).
- **Profil** : le profil QGIS de l'application, `HomeQGIS` par défaut.
- **Copier les paramètres** : serveurs, options et groupes de pièces, tels qu'ils
  sont maintenant.
- **Partager les jetons et mots de passe** : l'application utilise directement la
  base d'authentification de votre profil habituel (`--authdbdirectory` de QGIS),
  ils restent donc synchronisés, et le mot de passe principal stocké pour elle dans
  votre trousseau sert aussi à l'application.
- **Raccourci sur le bureau** et **Entrée dans le menu des applications**.

![La fenêtre du lanceur d'application](images/app-launcher.png)

Ce qu'il crée :

| | |
|---|---|
| Profil | `…/QGIS3/profiles/HomeQGIS/`, avec le plugin activé |
| Plugin | un lien vers le plugin de votre profil habituel, pour qu'il reste à jour (une copie là où un lien n'est pas possible : relancez alors la commande après chaque mise à jour du plugin) |
| Linux | des lanceurs `HomeQGIS` (`.desktop`) sur le bureau et dans `~/.local/share/applications` |
| Windows | des raccourcis `HomeQGIS` sur le bureau et dans le menu Démarrer |
| macOS | une petite `HomeQGIS.app` sur le bureau et dans `~/Applications` |

Le lanceur exécute :

```
qgis --profile HomeQGIS --profiles-path <dossier QGIS> --nologo
     --authdbdirectory <profil habituel> --project <projet du robot>
```

Les paramètres de l'application sont ensuite les siens. Pour recopier ceux de votre
QGIS habituel, relancez la commande depuis celui-ci.

## Dans l'application {#in-the-app}

- Seuls la carte, le panneau et la barre d'outils HomeQGIS, et la barre de
  navigation cartographique sont affichés. Les menus restent.
- Le projet du robot s'ouvre et **Afficher sur la carte** s'active dès que le robot
  répond.
- QGIS retient le dernier profil utilisé et l'ouvre quand on le lance seul ; il
  l'écrit en quittant. Une fois l'application fermée, une petite tâche en
  arrière-plan rend la main au profil utilisé avant l'application, pour qu'un
  lancement normal de QGIS rouvre celui-ci, et non celui de l'application.
- *Extensions › HomeQGIS › **Mode application*** (seulement dans le profil de
  l'application) : décochez-le pour réafficher les barres d'outils de QGIS et les
  panneaux Couches et Explorateur ; cochez-le pour les masquer.

!!! tip "Sous Linux"
    Certains bureaux (GNOME) n'exécutent un lanceur posé sur le bureau qu'une fois
    autorisé : clic droit, *Autoriser le lancement*. Avec QGIS installé en Flatpak, le
    lanceur exécute `flatpak run org.qgis.qgis`.
