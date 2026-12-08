# Données et instances

Aucun jeu de données externe n'est requis. Les fonctions Sphere, Rosenbrock, Rastrigin, Ackley et Schwefel sont définies analytiquement en dimension 10 par défaut. Le TSP à 15 villes utilise des coordonnées synthétiques et le QAP à 15 éléments des matrices synthétiques. Leur génération est déterministe (graine 42 dans `src/benchmarks.py`), donc les instances sont reproductibles sans fichiers binaires.
