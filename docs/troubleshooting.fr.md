# Dépannage

## SSH : connexion par clé {#ssh-key-based-login}

Le redémarrage, les consoles, les journaux, l'état des serveurs et l'enregistreur
utilisent SSH avec votre clé ; aucun mot de passe n'est stocké (sauf celui,
facultatif, de Home Assistant). Pour la mettre en place, une fois par machine :

```sh
ssh-keygen -t ed25519            # si vous n'avez pas encore de clé
ssh-copy-id root@192.168.50.20   # le robot (ou user@hôte pour les autres)
ssh root@192.168.50.20 true      # doit se connecter sans rien demander
```

L'infobulle du bouton SSH montre la commande exacte utilisée.

## QGIS demande un mot de passe principal {#qgis-asks-for-a-master-password}

Les jetons et mots de passe sont stockés chiffrés dans la base d'authentification de
QGIS, protégée par un mot de passe principal. QGIS le demande une fois par session,
la première fois que le plugin a besoin de l'un d'eux.

## Home Assistant indique « Sans jeton » {#home-assistant-says-no-token}

Il répond, mais sans jeton d'accès longue durée le plugin ne peut rien faire d'autre.
Créez-en un dans Home Assistant (votre profil › *Sécurité*) et collez-le dans le
*Jeton d'accès* du serveur (paramètres, onglet Serveurs).

## Une horloge est affichée en orange {#a-clock-is-shown-in-orange}

L'horloge de ce serveur est décalée de plus de 2 minutes par rapport à celle de
l'ordinateur. Des horloges fausses décalent la programmation, l'historique et les
graphiques. Activez NTP dessus (pour le robot : les réglages NTP de Valetudo).

## La caméra reste noire {#the-camera-stays-black}

- **ffmpeg** est-il trouvé ? *À propos › Copier les informations système* le dit.
- La première image attend la prochaine image complète du robot : laissez-lui
  quelques secondes.
- Vérifiez l'URL du flux (paramètres, onglet *Robot*, *Caméra*).

## Une pièce Home Assistant et une pièce du robot ne correspondent pas {#a-home-assistant-room-and-a-robot-room-do-not-match}

Les nettoyages du robot dans les graphiques de la Maison et *▶ Carte* associent les
pièces Home Assistant et les pièces du robot **par leur nom** (sans tenir compte des
majuscules). Renommez l'une des deux pour qu'elles correspondent.

## La carte est chargée deux fois {#the-map-is-loaded-twice}

Rouvrir un projet réutilise ses couches ; les doublons laissés par d'anciennes
versions sont supprimés à l'ouverture du projet. Si vous voyez encore deux séries,
supprimez le groupe *HomeQGIS* et cliquez de nouveau sur *Afficher sur la carte*.

## Signaler un problème {#reporting-a-problem}

*⋮ › À propos… › Copier les informations système*, puis ouvrez une issue sur
[GitHub](https://github.com/sylsta/homeqgis/issues) avec ce texte, et ce que vous
avez fait. L'onglet *HomeQGIS* du panneau *Journal des messages* de QGIS en dit
souvent plus.
