# Caméra

Pour les robots qui fournissent un flux H.264 brut en TCP (par défaut
`tcp://<robot>:8555`). **La caméra** dans la barre d'état ouvre cet onglet de partout.

![L'onglet Caméra](../images/camera.png)

- Il faut **ffmpeg**, trouvé dans le `PATH` ou indiqué dans les paramètres (onglet
  *Robot*, *Caméra*).
- L'image démarre à la prochaine image complète du robot (image clé) : la première
  peut prendre quelques secondes ; l'état indique depuis combien de temps.
- Après avoir quitté l'onglet, le flux continue une minute, pour que le retour soit
  instantané. Il se reconnecte tout seul s'il est coupé.
- **Éclairage de la caméra** : la lumière du robot, quand il en a une.
- **Enregistrer une capture** (ou **Ctrl+Maj+S** dans l'onglet) enregistre l'image en
  PNG, par défaut dans `photos/` à côté du projet (sinon le dossier de la dernière).
- **Plein écran** affiche la vidéo dans sa propre fenêtre (Échap ou un double-clic la
  ferme).
- **Enregistrer** enregistre la vidéo dans un fichier MP4 (H.264) jusqu'à **Arrêter
  l'enregistrement** ; l'état affiche le temps écoulé. Il enregistre les images déjà
  décodées pour la vue en direct, à leur taille (*Largeur de la vidéo* dans les
  paramètres) et à vitesse réelle, si bien que le robot ne reçoit pas de seconde
  connexion. L'enregistrement continue après avoir quitté l'onglet. Le fichier est un
  MP4 fragmenté : si QGIS est tué, il reste lisible jusqu'à ses dernières secondes.
  Il faut ffmpeg 5.1 ou plus récent, avec libx264.
- **Le robot est filmé dès qu'il roule** : nettoyage, déplacement, retour à la base
  ou pilotage à la main — une tâche programmée, envoyée depuis le plugin, Valetudo ou
  l'application, ou déjà en cours au démarrage de QGIS. La caméra démarre si besoin et
  enregistre dans `videos/` à côté du projet (`valetudo_job_<date>_<heure>.mp4` ; tant
  que le projet n'a jamais été enregistré : le dossier du dernier enregistrement,
  sinon votre dossier Vidéos).
- L'enregistrement **s'arrête quand le robot est de retour sur sa base à la fin de sa
  tâche**. Un retour au milieu de la tâche (lavage des serpillières, eau propre… ;
  Valetudo dit *Docked (Resumable)*, reprise possible) ne l'arrête pas. En pause ou à
  l'arrêt hors de la base pendant 10 minutes, il s'arrête aussi, et un nouveau
  démarre quand le robot repart.
- Un enregistrement arrêté à la main ne redémarre pas avant que le robot soit rentré
  sur sa base ; un enregistrement lancé vous-même robot sur sa base s'arrête une fois
  qu'il est parti puis revenu pour de bon.
- Décochez *Enregistrer la caméra dès que le robot roule* dans les paramètres (onglet
  *Robot*, caméra) pour arrêter tout cela. QGIS doit tourner avec le plugin, et ffmpeg
  être installé.

## Enregistrements {#recordings}

Le groupe **Enregistrements** sous la vidéo (replié par défaut) montre ce qui a été
enregistré, du plus récent au plus ancien, en vignettes avec leur date et leur
taille :

- **Vidéos** : `videos/` à côté du projet et le dossier de votre dernier
  enregistrement fait à la main. La vignette d'une vidéo est une image prise par
  ffmpeg à une seconde, gardée dans un cache du profil QGIS.
- **Captures** : `photos/` à côté du projet et le dossier de la dernière.
- **Vues de la caméra** : les images prises en chemin (`views/<date>/`).
- **Photos d'obstacles** : les photos du journal des obstacles (`map/obstacles/`).

Un double-clic en ouvre une dans le lecteur ou la visionneuse de votre système. Son
menu contextuel ouvre son dossier ou la supprime (après confirmation). **Dossier**
ouvre le dossier de la plus récente ; la liste se rafraîchit seule quand une vidéo ou
une capture est enregistrée et quand vous revenez sur l'onglet, ou avec
**Actualiser**. Seules les 300 plus récentes de chaque sorte sont affichées.
