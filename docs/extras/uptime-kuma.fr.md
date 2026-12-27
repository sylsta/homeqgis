# Uptime Kuma sur le Raspberry Pi

Facultatif : un tableau de bord sur le Pi qui surveille le robot, son SSH, Mosquitto,
Home Assistant, le NUC, Cockpit et Kodi, avec un historique et des notifications.

Installez-le sans Docker (Docker réécrit le pare-feu et bloquerait le routage du Pi
entre son port Ethernet et son point d'accès Wi-Fi). Il faut Node.js 20.4 ou plus
récent (celui de Debian trixie suffit) :

```sh
cd ~ && git clone https://github.com/louislam/uptime-kuma.git
cd uptime-kuma && npm run setup
sudo npm install -g pm2 && pm2 install pm2-logrotate
pm2 start server/server.js --name uptime-kuma
pm2 save && pm2 startup     # puis lancez la ligne "sudo env PATH=…" qu'il affiche
```

`pi/uptime_kuma_monitors.js` (dans le dépôt) ajoute ensuite les sondes : au premier
lancement il choisit la base SQLite et crée le compte administrateur (ou se
connecte), demande les adresses, et ajoute les sondes pas encore présentes. Lancez-le
sur le Pi avec `node uptime_kuma_monitors.js` ; il peut être relancé.

Dans le plugin, mettez l'*Adresse web* du Pi à `http://<Pi>:3001` : le bouton web du
Pi l'ouvre. Vous pouvez aussi l'ajouter comme *Service web* pour voir dans la barre
d'état s'il répond.
