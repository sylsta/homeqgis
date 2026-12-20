# Nettoyer

![L'onglet Nettoyer](../images/clean.png)

## Pièces et groupes de pièces {#rooms-and-room-groups}

Les pièces forment un arbre à cocher : **Toutes les pièces**, puis vos propres
**groupes de pièces**. Cocher un groupe coche ses pièces (partiellement coché quand
seules certaines le sont). Une pièce présente dans plusieurs groupes est la même
pièce : cochée partout, nettoyée une fois.

Les groupes de pièces sont écrits dans `valetudo_room_groups.ini`, dans le dossier
du profil QGIS. Un clic droit dans l'arbre, ou *Modifier les groupes de pièces…*
dans les paramètres, l'ouvre :

```ini
# un [Groupe] par section, une pièce par ligne (nommée comme sur le robot,
# la casse ne compte pas), ou #<id>
[Eau]
Cuisine
Salle de bain

[Séjour]
Salon
Salle à manger
```

Le panneau le recharge dès qu'il est enregistré. Les noms que le robot ne connaît pas
sont grisés (*introuvable sur le robot*).

## Nettoyages favoris {#favourite-cleanings}

Les nettoyages que vous lancez souvent, en un clic : leurs boutons sont au-dessus des
pièces.

- **En créer un** : cochez les pièces, choisissez les passages et le profil de
  nettoyage (aspiration, eau, mode), puis **Enregistrer en favori…** (l'étoile avec
  un +) et donnez-lui un nom.
- **Le lancer** : cliquez sur son bouton. HomeQGIS règle son profil sur le robot
  (seulement ce qui diffère), puis nettoie ses pièces avec ses passages. Aussi depuis
  la [barre de recherche de QGIS](../panel.md#from-qgiss-search-bar) : tapez son nom.
- **Clic droit** dessus : *Nettoyer maintenant*, *Remplacer par les pièces cochées et
  les réglages actuels*, *Cocher ses pièces*, *Renommer…*, *Supprimer*. Survolez-le
  pour voir ce qu'il fait.

Les favoris appartiennent au robot pour lequel ils ont été faits. Une pièce
renumérotée par le robot (une nouvelle carte) est retrouvée par son nom ; une pièce
qui n'est plus sur la carte est laissée de côté.

## Profil de nettoyage {#cleaning-profile}

Mode (aspiration, serpillière ou les deux), débit d'eau et puissance d'aspiration,
tels que votre robot les propose. Ils s'appliquent aussitôt.

## Commandes {#commands}

- **Tout nettoyer** — toute la maison.
- **Nettoyer la/les pièce(s)** — les pièces cochées.
- **Nettoyer une zone…** — dessinez un rectangle sur la carte.
- **Aller à…** — cliquez un point sur la carte.
- **Piloter à la main…** — une télécommande, pour les robots qui proposent le
  pilotage manuel de Valetudo (la plupart des Dreame et Roborock ; pas les robots
  Eureka/Midea J15, où Valetudo ne le propose pas encore — le bouton n'est alors pas
  affiché) : maintenez les flèches (ou W A S D, Z Q S D) ou les boutons de la
  fenêtre ; le robot s'arrête quand vous relâchez. La vitesse se règle dans la
  fenêtre. L'onglet Caméra s'ouvre pour que vous voyiez où il va. Fermer la fenêtre
  laisse le robot où il est (**Retour à la base** le renvoie chez lui).
- **Passages** (1 à 3) — pour les pièces et les zones.

*Nettoyer une zone…* et *Aller à…* restent enfoncés jusqu'à ce que vous ayez dessiné
la zone ou cliqué le point ; il faut d'abord afficher la carte.

## Aller à, sur les robots qui ne l'ont pas {#go-to-on-robots-without-it}

Certains robots (par ex. Eureka J15 Pro Ultra) n'ont pas d'Aller à dans Valetudo. Le
plugin nettoie alors une zone de 60 cm à cet endroit et met le robot en pause dès
qu'il est à moins de 50 cm.

Avec **Sans nettoyer** coché (sous le bouton, activé par défaut), le plugin passe
d'abord aux réglages les plus silencieux que le robot propose (aspiration seule pour
que les serpillières restent relevées, eau coupée, aspiration coupée ou minimale), et
remet les vôtres à la fin du trajet, quelle qu'en soit l'issue. Si le robot refuse un
changement, le trajet est annulé et rien ne reste modifié. La plupart des robots
n'ont pas d'« aspiration coupée » dans Valetudo : ils aspirent quand même doucement
en chemin.

## Modifier les pièces {#editing-rooms}

Clic droit sur une pièce, dans l'arbre ou sur la carte (avec *Choisir les pièces sur
la carte*) :

- **Renommer…**
- **Fusionner avec ▸** une autre pièce.
- **Diviser avec une ligne sur la carte…** — cliquez les deux extrémités de la ligne
  de coupe, d'un mur à l'autre (clic droit ou Échap annule).

Chaque modification demande une confirmation ; la liste des pièces et la carte sont
ensuite rechargées. Si le robot refuse (par ex. une ligne qui ne traverse pas la
pièce), son message est affiché.
