# G09 — Allocation de fréquences radio

Projet B1 du cours MSMIN5IN43, réalisé en solo par @yougi97. L’attribution officielle du sujet se vérifie dans l’onglet « Groupes P1 » de la feuille d’inscription du TD sur Moodle.

## Problématique

Chaque émetteur est un sommet, chaque interférence potentielle est une arête et chaque fréquence est une couleur. Deux sommets adjacents doivent recevoir des couleurs différentes. Le but est de minimiser le nombre de fréquences utilisées sous ces hypothèses.

Le démonstrateur doit construire le graphe à partir d’un modèle de propagation simplifié, comparer DSATUR à une résolution exacte par CP-SAT et justifier l’optimalité par une coloration valide à `k` couleurs et une conclusion d’infaisabilité à `k − 1`. Une étude mesurera l’effet des coupes de symétrie.

## Architecture prévue

| Composant | Rôle |
|---|---|
| `src/instances.py` | Construire les graphes d’interférence avec NetworkX à partir de positions synthétiques et d’un seuil documenté |
| `src/dsatur.py` | Produire la coloration de référence et une borne supérieure |
| `src/solveur.py` | Modéliser la décision à palette fixée, chercher par dichotomie et conserver les statuts du solveur |
| `src/verification.py` | Contrôler les affectations et recompter les conflits sans dépendre de CP-SAT |
| `src/experiences.py` | Exécuter le protocole et exporter les mesures |
| `tests/` | Exécuter les tests avec pytest |
| `notebooks/` | Présenter les graphes, les mesures et leurs limites avec Matplotlib |
| `slides/` | Rassembler le support de soutenance |

## Installation, exécution et tests

Les commandes seront documentées après l’implémentation et vérifiées depuis un environnement propre. Les dépendances et leurs versions seront consignées à cette étape. Le notebook servira de démonstration reproductible.

## Résultats et limites

Phase d’initialisation. Aucune expérience ni exécution de tests applicatifs à ce stade. Le seuil de distance représente un modèle simplifié. Sa sensibilité sera discutée lors de l’analyse. Une petite instance synthétique reproductible servira de démonstration de secours.

## Contributions

@yougi97 est l’unique membre du groupe. Codex a contribué à la lecture des consignes et à la rédaction des documents d’initialisation.

## Données, licences et références

Voir le [plan des données](data/README.md) et la [licence du dépôt](../LICENSE). Les versions et licences des dépendances seront consignées avec leur ajout.

- [Fiche B1 du catalogue](../docs/CATALOGUE.md#b1--allocation-de-fréquences-radio--coloration-avec-preuve-doptimalité)
- W. K. Hale, *Frequency assignment: theory and applications*, 1980.
- D. Brélaz, *New methods to color the vertices of a graph*, 1979.

La [feuille de route](FEUILLE-DE-ROUTE.md) précise les étapes et leurs critères de validation.
