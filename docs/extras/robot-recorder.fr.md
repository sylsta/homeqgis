# L'enregistreur Wi-Fi sur le robot

*Outils avancés.* Un petit script shell sur le robot enregistre son signal Wi-Fi et
sa position dès qu'il bouge, pour que QGIS n'ait pas à rester ouvert. Ses mesures
donnent aussi à l'[historique](../robot/history.md) les sorties faites pendant que
QGIS était fermé.

Dans l'onglet Wi-Fi, *Enregistreur sur le robot* dit s'il est installé et où :

- **Enregistrer le Wi-Fi sur le robot…** installe le script par SSH (même connexion
  que pour le redémarrage) et le lance. Dès lors, chaque fois que le robot bouge
  (nettoyage, retour, déplacement, pilotage manuel), il enregistre le signal Wi-Fi
  (lu dans `/proc/net/wireless`, donc toujours frais) et sa position d'après la carte
  de Valetudo, à l'intervalle et à la distance minimale des paramètres *Relevé
  Wi-Fi*. À la base ou au repos, il vérifie seulement l'état du robot toutes les
  10 s.
- **Importer le Wi-Fi depuis le robot** amène les mesures dans la couche *Relevé
  Wi-Fi* (les mesures déjà importées sont ignorées) et construit la carte Wi-Fi.
- **Retirer l'enregistreur Wi-Fi du robot…** l'arrête et le supprime avec ses
  mesures.

## Bon à savoir {#good-to-know}

- Le script et ses mesures vont dans le premier dossier accessible en écriture parmi
  `/data`, `/mnt/UDISK`, `/mnt/data`, `/userdata` et `/tmp` (le message
  d'installation dit lequel). Dans `/tmp`, ils sont perdus à chaque redémarrage.
- **Chaque tâche le vérifie** : quand le robot quitte sa base pour une tâche
  (programmée ou lancée à la main), le plugin vérifie par SSH que l'enregistreur
  tourne sur le robot, le lance sinon, et l'installe (sans demander) s'il n'est pas
  sur le robot. Rien n'est dit quand il tournait déjà. QGIS doit être lancé, avec SSH
  vers le robot en place.
- Le robot ne le lance pas tout seul au démarrage : le plugin le relance à chaque
  connexion, et à chaque tâche. Pour qu'il démarre avec le robot, ajoutez cette ligne
  au script de démarrage du robot, celui qui lance Valetudo (avec le dossier indiqué
  à l'installation) :

    ```sh
    sh /data/valetudo_wifi_survey.sh /data/valetudo_wifi_survey.csv 2 20 &
    ```

- Il a besoin de `wget` ou `curl` sur le robot. Il lit Valetudo en local sans mot de
  passe : il ne fonctionne pas si l'authentification HTTP de Valetudo est activée.
- Le fichier garde les 50 000 dernières mesures (environ 2,5 Mo).
