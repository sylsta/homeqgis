# Programmation

Les minuteries propres à Valetudo : le robot les exécute lui-même, même QGIS fermé.

![L'onglet Programmation](../images/schedule.png)

## Vue semaine {#week-view}

Du lundi au dimanche, de 6 h à minuit, chaque nettoyage programmé en un bloc (gris
quand il est désactivé) :

- **cliquez** sur un bloc pour le sélectionner, **double-cliquez** pour le modifier ;
- **double-cliquez sur un créneau vide** pour y créer un nettoyage ;
- **faites glisser un groupe de pièces** (ou une pièce) depuis l'onglet Nettoyer et
  déposez-le sur un jour et une heure pour le programmer.

## Liste {#list}

Une ligne par nettoyage : nom, jours, heure, quoi. Cochez-la pour l'activer ou la
désactiver ; double-clic ou **Modifier…** pour la changer ; **Lancer maintenant** la
démarre aussitôt.

## L'éditeur {#the-editor}

- Nom, jours et heure.
- **Tout le logement** ou **Pièces choisies** (le même arbre que dans l'onglet
  Nettoyer, avec vos groupes ; éventuellement dans l'ordre coché, et le nombre de
  passages).
- Aspiration, débit d'eau et mode à appliquer d'abord (*Inchangé* les laisse tels
  quels).

Les modifications sont enregistrées aussitôt sur le robot, et apparaissent aussi
dans l'interface de Valetudo.

## Ce soir… {#tonight}

Nettoie une fois les pièces cochées (ou tout le logement), à l'heure choisie
aujourd'hui, ou demain si cette heure est passée. C'est une minuterie nommée « Une
fois jj/MM HH:mm » que le plugin supprime une heure après son début, à sa connexion
suivante.

!!! warning "Fuseaux horaires et horloge du robot"
    Les heures sont affichées en heure locale ; Valetudo les stocke en UTC. Après un
    passage à l'heure d'été ou d'hiver, un nettoyage démarre avec une heure d'écart
    jusqu'à ce qu'il soit enregistré de nouveau. L'horloge du robot doit être juste :
    voir les réglages NTP de Valetudo.
