# Serveurs

La section **🖥 Serveurs** affiche un cadre par serveur des paramètres, dans leur
ordre, celui du robot là où se trouve le robot utilisé. **Tout actualiser**, à droite
du titre, relit tous les serveurs ; chacun s'actualise aussi tout seul tant que le
panneau est visible. Un clic sur la barre d'état ouvre cette section.

![La section Serveurs](images/servers.png)

## Ce que montre chaque cadre {#what-each-frame-shows}

| Type | Ce que vous voyez | Lecture |
|---|---|---|
| **Robot Valetudo** | connexion, modèle, version de Valetudo, Wi-Fi, adresse, son horloge, temps de fonctionnement, état et batterie | toutes les 5 s / 30 s |
| **Raspberry Pi**, **Ordinateur Linux** | nom et système, adresse, horloge, temps de fonctionnement ; charge, mémoire, disque et température | par SSH, toutes les 30 s |
| **Home Assistant** | version, nom et fuseau horaire de la maison, adresse, son horloge, temps de fonctionnement (de l'intégration *Uptime*, si installée) | toutes les minutes |
| **Kodi** | version et système, adresse, temps de fonctionnement, température du processeur ; ce qui est lu, avec **⏸ / ▶** et **⏹** | toutes les 5 s |
| **Ordinateur Windows** | si son port SSH (quand son serveur OpenSSH est coché), sinon RDP ou VNC, répond | toutes les 30 s |
| **Service web** | si son adresse répond (n'importe quel statut HTTP) | toutes les minutes |

Une horloge décalée de plus de 2 minutes est affichée en orange, avec l'écart, et
listée par le ⚠.

## Boutons {#buttons}

Chaque cadre a jusqu'à quatre boutons, affichés seulement quand il y a quelque chose
à ouvrir (survolez-les pour voir l'adresse ou la commande). Un serveur qui ne répond
pas n'affiche que **⏻ Wake-on-LAN** ; un serveur qui répond affiche les autres, sans
lui (avant la première vérification, tous) :

- **⏻ Wake-on-LAN** réveille la machine en veille ou éteinte, quand son adresse MAC
  est renseignée (voir [Paramètres › Wake-on-LAN](settings.md#wake-on-lan)). Le
  paquet est diffusé sur le réseau local ; le cadre revérifie le serveur 30 s et
  1 min plus tard.
- **🌐 Interface web**, dans votre navigateur : Valetudo pour le robot, Home
  Assistant (sa flèche ouvre aussi le **Supervisor**, port 4327), l'interface web de
  Kodi, un service web, ou l'*Adresse web* indiquée pour un ordinateur (Cockpit,
  Uptime Kuma, Glances…).
- **🖥 Bureau à distance** (VNC ou RDP ; sa flèche permet de choisir quand les deux
  sont renseignés), voir plus bas.
- **>_ SSH** dans le terminal de votre système. Sa flèche propose aussi **Console dans
  QGIS** et **Journal dans QGIS** (outils avancés).

Kodi et les services web utilisent l'ordinateur sur lequel ils *tournent* (voir
[Paramètres › Serveurs](settings.md#runs-on)).

### SSH {#ssh}

Le terminal est celui nommé par la variable d'environnement `TERMINAL`, sinon
`x-terminal-emulator` (Debian, MX Linux…), sinon le premier terminal connu trouvé ;
Terminal sur macOS ; Windows Terminal (ou une console) sur Windows. La fenêtre reste
ouverte à la fin de la session, pour lire une éventuelle erreur. Avec une connexion
par mot de passe, tapez-le là.

### Bureau à distance {#remote-desktop}

Le programme est celui indiqué dans les paramètres (*Programmes de bureau à
distance*), sinon le premier trouvé : Remmina, `vncviewer` de TigerVNC/TightVNC,
`xfreerdp` ou KRDC sous Linux ; `mstsc` ou un client VNC sous Windows ; Partage
d'écran ou Microsoft Remote Desktop sous macOS.

Avec **Par SSH** (actif par défaut pour les ordinateurs Linux et les Pi), le plugin
ouvre d'abord un tunnel SSH chiffré vers le serveur, et le programme s'y connecte :
le serveur VNC ou RDP peut rester fermé au réseau. Le tunnel se ferme tout seul quand
vous fermez le bureau à distance.

## Terminal {#terminal}

*Console dans QGIS* ou *Journal dans QGIS* ouvre le **Terminal** dans cette section,
sur ce serveur, avec un sélecteur **Console | Journal** ; son **✕** le ferme. Les
consoles et les journaux ne tournent que tant qu'ils sont affichés.

![Le Terminal](images/terminal.png)

### Console {#console}

Tapez une commande, appuyez sur Entrée : elle s'exécute sur le serveur par SSH ; sa
sortie apparaît en dessous, les erreurs en rouge, avec le code de sortie quand il
n'est pas 0. `cd` est conservé d'une commande à l'autre (affiché dans l'invite) ; ↑
et ↓ rappellent les commandes précédentes.

Ce n'est pas un vrai terminal : une commande à la fois, rien ne peut être tapé dans
une commande en cours, et les programmes interactifs (`vi`, `top`, `less`) ne
marchent pas — utilisez par ex. `top -b -n 1`. Les variables définies avec `export`
ne sont pas conservées. **Arrêter** met fin à une commande qui ne se termine pas
(par ex. `tail -f`).

### Journal {#log}

Suit un journal, les 200 dernières lignes puis les nouvelles (erreurs en rouge,
avertissements en orange) ; il se reconnecte tout seul 10 s après une coupure.

| Serveur | Journal |
|---|---|
| Robot | le journal de Valetudo, `/tmp/valetudo.log` |
| Raspberry Pi | `~/valetudo/collect.log`, le journal du [collecteur Wi-Fi](extras/pi-wifi-maps.md) |
| Ordinateur Linux | le journal système : `journalctl` là où tourne systemd, sinon `/var/log/syslog` (peut demander `root` ou le groupe `adm`) ; ou votre propre *Commande du journal* |
| Home Assistant | `ha core logs -n 200 -f` par défaut (Home Assistant OS) ; par ex. `docker logs -f -n 200 homeassistant` pour une autre installation |

*Défiler jusqu'aux nouvelles lignes* garde la ligne la plus récente visible ;
décochez-le pour lire les anciennes lignes tranquillement. *Effacer* vide l'affichage
(pas le fichier).
