# Maintenance

Les détails du robot, ce qui s'use, la station d'accueil, Valetudo et les
statistiques. (Les réglages propres au robot ont leur onglet :
[Réglages du robot](robot-settings.md).)

![L'onglet Maintenance](../images/maintenance.png)

- **Robot** : état, base (ce qu'elle fait : au repos, lavage des serpillières,
  séchage, vidage, en pause, erreur), accessoires (serpillière, réservoir d'eau…),
  position, et les commandes système (redémarrage, suivi du démarrage…).
- **Consommables** : temps ou pourcentage restant pour les brosses, filtres,
  serpillières… Un consommable usé apparaît dans le ⚠.
- **Station d'accueil** : réservoirs et sac, et ses commandes quand le robot en a
  (vider le bac, laver et sécher les serpillières).
- **Valetudo** (replié au départ) : sa version, depuis combien de temps il tourne (et
  s'il a dû redémarrer tout seul), la synchronisation de l'heure du robot, et ses
  mises à jour : *Vérifier les mises à jour*, puis *Télécharger* et *Installer…*
  (demandé d'abord : Valetudo redémarre, le robot est injoignable une minute).
- **Nettoyage en cours ou dernier** : durée et surface.
- **Totaux** : nombre de nettoyages, durée, surface.
- **Journal de démarrage** (voir plus bas), **Événements récents** (erreurs,
  consommables à changer…) et **Fonctionnalités** (ce que le robot sait faire).

Les sections se replient avec leur flèche ; le panneau retient celles qui sont
ouvertes.

## Notifications de la station d'accueil {#dock-station-notifications}

Une fois un robot configuré, le plugin vérifie la base toutes les minutes en
arrière-plan, panneau ouvert ou non. Il affiche un avertissement durable quand le
réservoir d'eau propre ou le détergent est vide, le réservoir d'eau sale ou le sac à
poussière est plein, ou qu'un réservoir manque, et un message bref quand tout va bien
de nouveau. Désactivez-le dans les paramètres (onglet *Robot*, *Notifications*).

## Redémarrage et suivi du démarrage {#reboot-and-boot-watch}

Valetudo n'a volontairement pas d'API de redémarrage. **⋮ › Redémarrer le robot
(SSH)…** lance `ssh <user>@<robot> reboot` après une confirmation. Il faut une
connexion SSH par clé au robot (`ssh-copy-id root@<robot>`) ; aucun mot de passe
n'est stocké ni demandé. L'utilisateur et le port SSH sont dans les paramètres du
serveur du robot.

Après un redémarrage, ou avec **⋮ › Suivre le démarrage du robot** (par ex. après le
bouton marche), le plugin suit le démarrage et chronomètre chaque étape : hors
ligne, réseau actif, Valetudo répond, micrologiciel prêt, caméra disponible, puis le
total et la fin du journal propre à Valetudo. Les lignes vont dans la section
*Journal de démarrage* et dans l'onglet *HomeQGIS* du panneau *Journal des messages*
de QGIS.
