# Le panneau

Le panneau contient tout ; le menu et la barre d'outils de QGIS restent minimaux.

```
┌───────────────────────────────────────────────────────────────────────────┐
│ (Wi-Fi)(logo) [Nettoyage] 82 % 12 min ⚠ [cam][map] │ (Pi)● (HA)● … [⚙][⋮] │  barre d'état
├───────────────┬───────────────┬───────────────────────────────────────────┤
│ Robot         │ Maison        │ Serveurs                                  │  sections
├──┬────────────┴───────────────┴───────────────────────────────────────────┤
│  │ Nettoyer      pièces, groupes, profil de nettoyage                     │  onglets latéraux
│  │ Programmation vue semaine et liste                                     │  du robot
│  │ Historique    sorties par jour, semaine, mois ou année                 │
│  │ Caméra                                                                 │
│  │ Wi-Fi         signal, relevés, cartes                                  │
│  │ Maintenance   robot, consommables, base, statistiques, événements      │
├──┴────────────────────────────────────────────────────────────────────────┤
│ [ Nettoyer toutes les pièces ]  [Retour à la base]                        │  grand bouton
└───────────────────────────────────────────────────────────────────────────┘
```

![Le panneau](images/panel.png)

Le panneau peut être rendu étroit (300 pixels environ) : la barre d'état et les rangées
de boutons passent alors à la ligne.

## La barre d'état {#the-status-strip}

Toujours visible, en haut :

- **En ligne ou hors ligne**, en premier : des ondes Wi-Fi vertes en ligne, barrées
  de rouge [hors ligne](#stay-offline). Cliquez dessus pour basculer.
- **Le robot** : son logo, son état en étiquette colorée (*Nettoyage*, *À la base*,
  *Retour à la base*…), la batterie (en charge ou non : dans son
  infobulle), et pendant qu'il travaille la durée et la
  surface du nettoyage. Sur sa base, l'étiquette dit ce qui s'y passe : d'abord une
  tâche de la base (*À la base · Lavage des serpillières*, *Séchage*, *Vidage*),
  sinon la charge (*À la base · En charge*, *Chargée*). La fiche d'état sur la carte
  dit la même chose.
- **Une tâche longue en cours** : son nom et une petite barre, avec un pourcentage
  quand la tâche dit où elle en est (le suivi du démarrage, par étape), sinon une
  barre d'activité (une mise à jour de Valetudo, la carte Wi-Fi du Pi, l'enregistreur
  Wi-Fi sur le robot, la lecture de l'enregistreur du robot pour l'historique) ;
  *+1* quand il y en a d'autres, toutes dans l'infobulle. Cliquez dessus pour
  l'onglet de la tâche.
- **⚠** quand quelque chose vous attend : un réservoir de la base vide ou plein, un
  consommable usé, une erreur du robot, un serveur à l'horloge fausse, des appareils
  Home Assistant indisponibles ou dont la pile est à changer ; ou un avertissement
  ou une erreur pas encore vus. Survolez-le pour les problèmes ; cliquez dessus pour
  les [problèmes et messages récents](#recent-messages).
- **La caméra** ouvre l'onglet Caméra ; **Afficher sur la carte** montre le robot sur la
  carte (voir [Sur la carte](map.md)).
- **Les serveurs** pour lesquels vous avez coché *Afficher dans la barre d'état*,
  dans l'ordre des paramètres : leur logo et *À l'antenne* (vert), *Hors antenne*
  (rouge), *Connexion…* (gris), *Sans jeton* (orange, Home Assistant sans jeton
  d'accès) ou *Hors ligne* (gris, [Rester hors ligne](#stay-offline)). Les
  paramètres peuvent afficher une pastille de couleur à la place. Survolez-en un pour
  les détails.
- **⚙** ouvre les paramètres ; **⋮** contient les commandes occasionnelles :
  *Localiser*, *Suivre le démarrage du robot*, *Redémarrer le robot (SSH)…*,
  *Rester hors ligne*, *Paramètres…*, *Messages récents…*, *Actualiser maintenant*,
  *Mode compact*, *Outils avancés*, *Manuel d'utilisation*, *À propos…*.

Le signal Wi-Fi du robot est dans l'infobulle de la barre. **Cliquez sur la barre**
pour ouvrir l'onglet État (section Serveurs).

## Les sections {#the-sections}

En haut du panneau, trois sections :

| Section | Ce qu'elle contient |
|---|---|
| **Robot** | Les onglets latéraux du robot : [Nettoyer](robot/clean.md), [Programmation](robot/schedule.md), [Historique](robot/history.md), [Caméra](robot/camera.md), [Wi-Fi](robot/wifi.md), [Réglages du robot](robot/robot-settings.md), [Maintenance](robot/maintenance.md). |
| **Maison** | [Les appareils de Home Assistant](home.md), leurs graphiques. |
| **Serveurs** | [Un cadre par serveur](servers.md), et le Terminal quand une console ou un journal est ouvert. |

Une section, comme un onglet latéral, reçoit une **pastille orange** quand l'un des
problèmes du ⚠ la concerne. Une section ou un onglet qui n'a encore rien à afficher
dit pourquoi, avec un bouton pour y remédier : *Pas encore de robot*
(**Assistant de configuration…**), *Pas encore de serveur*, pas de serveur ou de
jeton d'accès Home Assistant (**Paramètres…**), aucun nettoyage programmé
(**Nouveau…**), un projet jamais enregistré pour l'historique (**Enregistrer le
projet…**), les sorties ou les vidéos des tâches non enregistrées (**Paramètres…**). La page de chaque onglet commence par son titre, qui
reste en place pendant que la page défile. L'ordre des onglets latéraux du robot se
règle dans les paramètres
([Configuration de l'interface](settings.md#ui-configuration)).

## Le grand bouton {#the-big-button}

En bas, après l'état du robot : **Nettoyer toutes les pièces** quand il est à la base
ou à l'arrêt, **Pause** pendant qu'il travaille, **Reprendre** quand il est en pause,
et **Retour à la base** à côté tant que le robot est hors de sa base (après un
*Aller à*, par exemple). Il est aussi dans la ligne d'état (⌂, à côté de la caméra,
tant que le robot est sorti) et peut être ajouté à la barre d'outils (paramètres,
*Configuration de l'interface*). Le retour à la base est toujours filmé : la caméra
enregistre jusqu'à ce que le robot soit sur sa base, même avec l'enregistrement
automatique désactivé.

## Mode compact {#compact-mode}

*⋮ › Mode compact* ne garde que la barre et le grand bouton. Cliquez sur la barre
pour déplier ou replier le reste. Le panneau ne se replie jamais tout seul.

## Outils avancés {#advanced-tools}

*⋮ › Outils avancés* affiche les outils dont une première prise en main se passe :
les consoles et journaux dans QGIS, l'enregistreur Wi-Fi sur le robot, le suivi du
démarrage et la modification des zones interdites. Désactivés sur une nouvelle
installation.

## Messages récents {#recent-messages}

Cliquez sur le **⚠** (ou *Messages récents…* dans le menu ⋮) pour une seule liste :

- **Maintenant** : les problèmes du moment ;
- **Messages récents** : les 20 derniers de la session, du plus récent au plus
  ancien, avec leur heure : ce que HomeQGIS a affiché dans la barre de messages de
  QGIS (commandes envoyées, erreurs, avertissements) et les problèmes à mesure
  qu'ils sont venus. Un même message répété n'apparaît qu'une fois, avec son nombre.

Cliquez sur une ligne pour ouvrir l'onglet où son sujet se voit (Maintenance pour la
base, État pour un serveur…). *Vider la liste* la vide. Ouvrir la liste marque les
avertissements et erreurs comme vus : le ⚠ ne reste alors que tant qu'un problème
demeure.

## Depuis la barre de recherche de QGIS {#from-qgiss-search-bar}

Sans ouvrir le panneau : cliquez dans la barre de recherche de QGIS (en bas à
gauche, ou **Ctrl+K**) et tapez quelques lettres de ce que vous voulez, puis
**Entrée** :

- une commande : `base`, `laver`, `tout nettoyer`, `hors ligne`, `localiser`…
  (seulement celles disponibles maintenant ; un interrupteur dit s'il est activé) ;
- une pièce ou un [groupe de pièces](robot/clean.md) à nettoyer : `cuisine`,
  `salon`… (avec le nombre de passages choisi dans l'onglet Nettoyer), ou un
  [nettoyage favori](robot/clean.md#favourite-cleanings) par son nom ;
- un onglet du panneau à ouvrir : `caméra`, `historique`, `maintenance`…

Les mots peuvent être dans n'importe quel ordre, partiels, sans accents ; les noms
sont ceux de la langue de QGIS, et les commandes se trouvent aussi par leurs mots
anglais (`dock`, `clean`…). Commencez par **`hqg `** (et une espace) pour ne voir
que les réponses de HomeQGIS.

## Rester hors ligne {#stay-offline}

Hors de chez vous, le robot, Home Assistant et les serveurs sont injoignables : sans
ceci, HomeQGIS continue d'essayer (et dit *Robot injoignable*). **Rester hors ligne**
(dans la barre d'outils, le menu du plugin et *⋮*) coupe toute connexion :

- le robot : pas de carte en direct, de caméra, d'enregistrement de l'historique, de
  vérification de l'enregistreur Wi-Fi ni de SSH ; ses commandes sont grisées, et la
  barre dit **Hors ligne** ;
- Home Assistant : la section Maison garde les appareils lus en dernier (et dit
  quand), les capteurs sur la carte gardent leurs dernières valeurs ;
- les serveurs : leurs cadres disent *Hors ligne* ; pas de bouton web, SSH, bureau à
  distance ni Wake-on-LAN, pas de console ni de journal ; pas de carte Wi-Fi du Pi.

Ce qui est gardé dans le projet fonctionne toujours : les couches de la carte,
l'onglet Historique, les jours depuis le dernier nettoyage et les zones à problèmes,
le journal des obstacles, les enregistrements, les instantanés de carte, les
paramètres et ce manuel.

QGIS démarre hors ligne : décochez-le pour vous connecter. Pour démarrer en ligne,
décochez *Démarrer hors ligne* dans les [paramètres](settings.md#ui-configuration) ;
QGIS démarre alors comme la dernière session s'est terminée. L'assistant de
configuration se connecte quand il se termine. Les parties encore jointes hors ligne (par exemple
Home Assistant, si vous le joignez de l'extérieur) se choisissent dans les
[paramètres](settings.md#ui-configuration).

## Fréquence de rafraîchissement {#how-often-it-refreshes}

Tant que le panneau est visible : le robot toutes les 5 s pendant qu'il travaille et
toutes les 30 s sinon ; les ordinateurs Linux et les Pi toutes les 30 s ; Home
Assistant toutes les minutes ; Kodi toutes les 5 s ; la section Maison toutes les
15 s tant qu'elle est affichée. *⋮ › Actualiser maintenant* et le bouton
**Tout actualiser** de l'onglet État relisent tout d'un coup.

Certaines choses tournent même panneau fermé : l'[historique](robot/history.md) du
robot et les [notifications de la base](robot/maintenance.md#dock-station-notifications).
