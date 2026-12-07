# G09 — Allocation de fréquences radio

Projet B1 du cours MSMIN5IN43, réalisé en solo par @yougi97. L’attribution officielle du sujet se vérifie dans l’onglet « Groupes P1 » de la feuille d’inscription du TD sur Moodle.

## Problématique

Chaque émetteur est un sommet, chaque interférence potentielle est une arête et chaque fréquence est une couleur. Deux sommets adjacents doivent recevoir des couleurs différentes. Le but est de minimiser le nombre de fréquences utilisées sous ces hypothèses.

Le démonstrateur construit le graphe à partir d’un modèle de propagation simplifié et compare une coloration gloutonne, DSATUR et une résolution exacte par CP-SAT. Le benchmark compare CP-SAT avec et sans coupes de symétrie.

## Architecture

| Composant | Rôle |
|---|---|
| `src/instances.py` | Construire les graphes d’interférence avec NetworkX à partir de positions synthétiques et d’un seuil documenté |
| `src/heuristiques.py` | Comparer le glouton à DSATUR, qui fournit la borne supérieure |
| `src/solveur.py` | Modéliser la décision à palette fixée, chercher par dichotomie et conserver les statuts du solveur |
| `src/verification.py` | Contrôler les affectations et recompter les conflits sans dépendre de CP-SAT |
| `src/__main__.py` | Lancer un exemple synthétique et produire une image facultative avec Matplotlib |
| `src/benchmark.py`, `src/graphiques.py` | Comparer les quatre configurations, exporter les mesures et tracer les graphiques |
| `notebooks/01_demonstration_b1.ipynb` | Présenter le modèle, les preuves sur deux petits graphes et le benchmark |
| `tests/` | Exécuter les tests avec pytest |

## Installation, exécution et tests

Depuis la racine du dépôt, sous PowerShell avec Python 3.12 sur le PATH.

```powershell
cd groupe-g09
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m src --nombre 3 --graine 9 --cote 10 --seuil 15 --secondes 5 --image outputs/triangle.png
```

Le projet a été vérifié avec Python 3.12.4. Si `python` désigne une autre version, utiliser le chemin complet de l’exécutable Python 3.12 pour créer l’environnement. Sous Linux ou macOS, les commandes suivantes utilisent `./.venv/bin/python`. L’exemple précédent produit un triangle car la diagonale du carré est inférieure à 15. Utiliser `--sans-symetrie` pour désactiver les coupes, ou `--secondes 0` pour observer le résultat sans recherche CP-SAT.

Depuis `groupe-g09/`, installer les outils Jupyter et ouvrir le notebook.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-notebook.txt
.\.venv\Scripts\python.exe -m notebook notebooks/01_demonstration_b1.ipynb
```

Le notebook utilise par défaut le profil rapide. Il génère ses données et ses figures localement, sans API. Le [guide de démonstration](DEMONSTRATION.md) décrit le parcours de soutenance et la génération d’une copie HTML de secours.

## Soutenance et remise

- [Diapositives PowerPoint](slides/soutenance_g09.pptx) et [version PDF](slides/soutenance_g09.pdf)
- [Discours, démonstration et questions possibles](SOUTENANCE.md)
- [Matrice de conformité du projet](AUDIT-FINAL.md)

## Méthodes

- **Instances.** Les positions sont uniformes dans un carré de côté paramétrable, en unités de distance arbitraires. Une arête existe exactement lorsque la distance euclidienne entre deux émetteurs distincts est inférieure ou égale au seuil. Le modèle suppose une interférence binaire, symétrique et identique dans toutes les directions. Il ignore relief, puissance, obstacles et émissions réelles. La construction examine toutes les paires et coûte un temps quadratique.
- **Glouton et DSATUR.** Le glouton suit l’ordre d’insertion. DSATUR choisit le sommet non coloré qui voit le plus de couleurs distinctes chez ses voisins déjà colorés. À égalité, il choisit le plus grand degré total, puis le premier sommet dans l’ordre d’insertion. Les deux méthodes attribuent le plus petit entier non interdit et mesurent leur temps écoulé.
- **Décision CP-SAT.** Pour une palette de taille `k`, chaque sommet reçoit une variable entière `c(v) ∈ {0, …, k − 1}`. Pour chaque arête `{u,v}`, le modèle impose `c(u) ≠ c(v)`. La palette interne peut être bornée par le nombre de sommets. Les coupes imposent `c(v₀) = 0` et `c(vᵢ) ≤ 1 + max(c(v₀), …, c(vᵢ₋₁))`. Toute coloration peut être renommée dans l’ordre de première apparition, ce qui conserve les inégalités des arêtes.
- **Dichotomie et preuve.** La borne supérieure provient de la coloration DSATUR contrôlée. La borne inférieure vaut 0 pour le graphe vide, 1 pour un graphe non vide sans arêtes et 2 dès qu’une arête existe. Une solution permet d’abaisser la borne supérieure au nombre de couleurs effectivement utilisées. Une infaisabilité à `k` élève la borne inférieure à `k + 1`. Le résultat est déclaré optimal seulement si une coloration vérifiée à `k` s’accompagne d’une conclusion explicite d’infaisabilité à `k − 1`. Pour le graphe vide, la palette négative est impossible par définition. Pour un graphe non vide, la palette vide est impossible en présence d’un sommet.
- **Budget et statuts.** Le budget est partagé entre les tentatives et son décompte démarre avant DSATUR. L’initialisation et la vérification s’exécutent jusqu’à leur terme pour conserver une coloration contrôlée. Une décision indéterminée interrompt la dichotomie et le résultat conserve la meilleure coloration et ses bornes. Le statut CP-SAT `OPTIMAL` sur un modèle de décision indique qu’une palette fixée est faisable. Le statut `MODEL_INVALID` signale une erreur.
- **Vérification.** Le contrôle indépendant inspecte la couverture des sommets, les entiers de couleur non négatifs et chaque arête. La limite facultative porte sur le nombre de couleurs distinctes. La trace d’infaisabilité repose sur CP-SAT pour les cas non triviaux.

## Résultats et limites

Les 53 tests exécutés sous Windows avec Python 3.12.4 ont réussi. Ils couvrent le moteur, la reproductibilité du protocole, le traitement des preuves manquantes et l’export des résultats. Le triangle de la commande ci-dessus sert de démonstration de secours.

Depuis `groupe-g09/`, lancer `.\.venv\Scripts\python.exe -m src.benchmark --mode rapide` pour 8 graphes ou remplacer `rapide` par `complet` pour 36 graphes. Les résultats, le protocole et les commandes détaillées sont présentés dans [l’analyse expérimentale](ANALYSE.md). Sur le profil complet, au moins une configuration a prouvé l’optimum sur 31 graphes. DSATUR dépasse l’optimum d’une couleur sur deux de ces graphes. Les 144 colorations ont été vérifiées sans conflit.

## Contributions

@yougi97 est l’unique membre du groupe et a validé le rapport de phase 4. Codex a contribué à l’analyse des consignes, au moteur, au vérificateur, au benchmark, aux figures, aux tests, au notebook et au guide de démonstration. Les mesures proviennent des exécutions du protocole. La relecture du code, la prise en main du notebook et la préparation de la soutenance restent à valider par l’étudiant.

## Données, licences et références

Voir le [plan des données](data/README.md) et la [licence du dépôt](../LICENSE). Dépendances directes et licences déclarées par leurs projets respectifs : NetworkX (BSD-3-Clause), OR-Tools (Apache-2.0), pytest (MIT) et Matplotlib (licence Matplotlib fondée sur celle de la PSF).

- [Fiche B1 du catalogue](../docs/CATALOGUE.md#b1--allocation-de-fréquences-radio--coloration-avec-preuve-doptimalité)
- W. K. Hale, *Frequency assignment: theory and applications*, 1980.
- D. Brélaz, *New methods to color the vertices of a graph*, 1979.

La [feuille de route](FEUILLE-DE-ROUTE.md) précise les étapes et leurs critères de validation.
