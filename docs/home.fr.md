# Maison (Home Assistant)

La section **Maison** montre les appareils de Home Assistant. Elle a besoin d'un
serveur Home Assistant dans les paramètres, avec son **jeton d'accès** (voir
[Paramètres › Serveurs](settings.md#home-assistant)).

![La section Maison](images/home.png)

## La liste des appareils {#the-device-list}

Lue en une seule requête toutes les 15 s tant que la section est affichée (**⟳** la
relit tout de suite) ; la ligne sous la liste dit quand elle a été mise à jour. La
sélection et la position de défilement ne bougent pas, et les graphiques du volet de
détail sont relus toutes les minutes.

- **Regroupement** : **Par pièce** (les pièces, ou *areas*, de Home Assistant) ou
  **Par intégration** (Zigbee/ZHA, MQTT/Zigbee2MQTT, Hue, Shelly, ESPHome…).
- **Chaque pièce** montre sa température, son humidité, ses portes ouvertes et ses
  mouvements.
- **Chaque appareil** : ses valeurs principales, un **graphique sur 24 h**, sa
  batterie (avec sa durée de vie restante approximative) et la qualité de sa
  liaison Zigbee (0–255). Estompé quand il est indisponible ; batterie en orange
  sous 20 % ou quand elle sera vide d'ici deux semaines. Dépliez un appareil pour voir
  toutes ses entités. Dans un panneau étroit, la qualité de liaison, le graphique et la
  batterie laissent la place aux noms, dans cet ordre : élargissez-le pour les revoir.
- **Le bouton marche/arrêt** allume ou éteint les lumières, prises et interrupteurs.
- **Filtre** par nom, modèle, pièce ou entité ; **Problèmes seulement** ne garde que
  les appareils indisponibles et les batteries à changer ; **Autres entités** ajoute
  celles propres à Home Assistant (soleil, météo, automatisations, entrées…).

Les appareils indisponibles et les batteries à changer sont aussi listés par le ⚠ de
la barre d'état.

## Le volet de détail {#the-detail-pane}

Sous la liste (faites glisser la barre qui les sépare). Sélectionnez un **appareil**,
une de ses **entités**, ou une **pièce** entière :

![Le volet de détail](images/home-detail.png)

- **Période** : 6 h, 24 h, 7 j ou 10 j (Home Assistant garde 10 jours par défaut).
- **Courbes** pour les nombres (température, humidité, puissance…), avec min, max et
  moyenne ; **chronologies** en dessous pour les portes, mouvements, lumières et
  prises, avec combien de fois et combien de temps.
- **Les nettoyages du robot** dans cette pièce, ombrés sur le graphique, tirés de
  l'[historique](robot/history.md) du robot. La pièce Home Assistant et la pièce du
  robot doivent porter le même nom.
- **Santé** : batterie et durée de vie restante approximative (d'après sa pente sur
  ses 10 derniers jours), qualité de liaison (moyenne et minimum), combien de fois il
  est devenu indisponible.
- **Survolez** le graphique pour les valeurs à cet instant.

## Comparer {#compare}

**Comparer ▾** trace une courbe par pièce pour la **température, l'humidité, le CO₂,
la luminosité, la puissance** ou la **pression** (le premier capteur de ce type de
chaque pièce).

## ▶ Carte {#map}

Après un Comparer, **▶ Carte** colore les pièces du robot nommées comme les pièces
Home Assistant selon cette valeur, heure par heure, et rejoue le tout dans le
**Contrôleur temporel** de QGIS : les pièces se réchauffent et se refroidissent, et le
robot passe, avec un court tracé derrière lui, là où son [historique](robot/history.md) a été
enregistré. La carte du robot doit être affichée. Les couches sont dans le groupe
*Relecture maison* (*HomeQGIS › Maison*) ; **■ Arrêter** les retire et remet la carte
comme avant.

## Exporter {#export}

**Exporter ▾** enregistre ce que montre le volet :

- **Fichier CSV…** : heure, entité, nom, état, unité ;
- **GeoPackage à côté du projet** : une table dans `history/home_<date>.gpkg`, à
  utiliser avec les outils de QGIS.
