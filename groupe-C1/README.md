# Paysages d'optimisation : caractériser, visualiser, prédire

## Groupe et sujet

| Membre | Contribution principale |
|---|---|
| Clément Martinez | Benchmarks et métaheuristiques |
| Arnaud Manigand | Indicateurs et pipeline expérimental |

**Catalogue :** C1 — Paysages d'optimisation.

Le projet mesure des propriétés de paysages de fitness puis compare cinq stratégies sous le même budget d'évaluations. L'objectif est d'examiner si les indicateurs sont associés aux rangs observés, et de documenter les cas où ils ne prédisent pas bien.

## Contenu

Python 3.10 ou plus récent est nécessaire.

- `src/benchmarks.py` : Sphere, Rosenbrock, Rastrigin, Ackley, Schwefel, TSP à 15 villes et QAP à 15 éléments. Les instances combinatoires sont générées avec une graine fixe.
- `src/landscape.py` : autocorrélation au pas 1 (`r1`), dispersion (`DM`), contenu en information, neutralité et corrélation fitness-distance (`FDC`). Le FDC n'est pas défini pour les instances combinatoires, car leur optimum global n'est pas fourni.
- `src/algorithms.py` : recherche aléatoire, hill climbing, recuit simulé, algorithme génétique, et spécialiste DE (continu) / recherche tabou (permutations).
- `src/run_project.py` : indicateurs, répétitions, rangs, corrélations, tableaux CSV et figures PNG.
- `src/verifier.py` : vérification indépendante des contraintes et recalcul des fitness, sans appeler les fonctions objectif des solveurs.
- `src/create_slides.py` : génération du diaporama PowerPoint à partir des résultats.
- `tests/` : vérifications du budget, du déterminisme, des permutations et d'un paysage plat.
- `notebooks/exploration_fla.ipynb` : lecture et exploration visuelle des résultats.
- `rapport.md`, `slides.md` et `slides.pptx` : rapport et supports de soutenance.

Le budget d'évaluations s'applique aux appels faits par les algorithmes. Les sondages servant aux indicateurs sont comptés séparément et leur taille est fixée dans `landscape.py`.

## Installation et lancement

Depuis la racine du dépôt :

```bash
python -m venv .venv
# Windows : .venv\Scripts\Activate.ps1
# macOS/Linux : source .venv/bin/activate
python -m pip install -r groupe-C1/requirements.txt
cd groupe-C1
python src/run_project.py
python src/create_slides.py
```

Par défaut, le pipeline effectue 10 répétitions de chaque couple algorithme-problème, avec un budget de 5 000 évaluations par exécution. Pour un lancement court :

```bash
python src/run_project.py --runs 2 --budget 500 --out results-demo
```

Pour lancer les tests depuis `groupe-C1` :

```bash
python -m pytest tests -q
```

## Sorties

Le pipeline crée `results/` (ou le dossier donné par `--out`) avec :

- `results_runs.csv` : une ligne par exécution, avec graine, solution, fitness et nombre d'évaluations ;
- `results_medians.csv` et `results_ranks.csv` : médianes et rangs par problème ;
- `results_landscapes.csv` : indicateurs calculés par problème ;
- `results_correlations.csv` et `results_correlations_pvalues.csv` : corrélations de Spearman et p-values ;
- quatre figures PNG : surfaces 3D, carte des rangs, dispersion versus rang du GA et coupes 1D.


## Résultats du protocole par défaut

Résultats calculés avec 10 répétitions et 5 000 évaluations par exécution. Le tableau donne les rangs par problème (1 = meilleur, égalités en rang moyen) ; les fitness médianes et résultats par répétition figurent dans les CSV.

| Problème | RS | HC | SA | GA | DE/Tabou |
|---|---:|---:|---:|---:|---:|
| Sphere | 5 | 3 | 4 | 2 | 1 |
| Rosenbrock | 5 | 3 | 4 | 1 | 2 |
| Rastrigin | 5 | 3 | 1 | 2 | 4 |
| Ackley | 5 | 4 | 2 | 1 | 3 |
| Schwefel | 5 | 3 | 1 | 2 | 4 |
| TSP-15 | 5 | 2.5 | 2.5 | 2.5 | 2.5 |
| QAP-15 | 5 | 1 | 3 | 4 | 2 |

Le gagnant varie selon le problème : DE domine Sphere, le GA Rosenbrock et Ackley, SA Rastrigin et Schwefel, et Hill Climbing QAP. Sur TSP, HC, SA, GA et DE/Tabou ont des médianes pratiquement identiques (environ 312,999) ; la règle de tolérance leur attribue le rang moyen 2,5. Cela montre une limite de discrimination de cette instance et de ce budget. La recherche aléatoire est dernière partout ; sa corrélation de rang est donc indéfinie (rang constant).

Parmi les corrélations définies, Spearman associe FDC au rang de SA (rho = 0,949, p = 0,0138) et de DE/Tabou (rho = -0,975, p = 0,0048), sur cinq problèmes continus seulement. Cela ne suffit pas à établir une règle de prédiction : l'échantillon est minuscule, les indicateurs sont calculés une seule fois par instance, et les p-values ne corrigent pas les comparaisons multiples. Voir les CSV et figures dans `results/`.

## Protocole et interprétation

Les fonctions continues sont en dimension 10. Les algorithmes reçoivent le même nombre maximal d'appels à la fonction objectif, et chaque répétition utilise une graine enregistrée dans `results_runs.csv`. Les rangs sont calculés à partir des médianes par problème (rang 1 = meilleure fitness, objectif de minimisation). Les quasi-égalités sont détectées avec np.isclose (rtol = 1e-12, atol = 1e-12) et reçoivent un rang moyen.

Les corrélations sont calculées entre l'indicateur d'un problème et le rang de chaque méthode sur les problèmes disponibles. Il n'y a que sept problèmes (et cinq valeurs définies pour FDC) : ces corrélations sont exploratoires, sensibles à chaque instance et ne suffisent pas à établir une règle générale de sélection d'algorithme. Les p-values sont fournies comme repères, sans prétendre corriger les comparaisons multiples ni remplacer une validation sur davantage d'instances.

Le spécialiste `DE_or_Tabu` change de méthode selon le type de domaine ; ses résultats ne doivent donc pas être interprétés comme ceux d'un algorithme unique. L'échantillonnage des indicateurs n'est pas soustrait au budget du solveur. Cette différence doit être gardée à l'esprit dans l'interprétation.

Le rapport final doit présenter les résultats mesurés, les paramètres, les tendances observées, ainsi que les contre-exemples. Il faut éviter d'affirmer qu'un indicateur prédit la performance si les données ne le montrent pas clairement.

Contribution de l’assistant de code : aide à compléter le pipeline, les tests et la documentation. Les membres du groupe doivent relire et valider ces changements avant livraison.

## Références

- Pitzer, E., & Affenzeller, M. (2012). “A Comprehensive Survey on Fitness Landscape Analysis.” *Recent Advances in Intelligent Engineering Systems*.
- Muñoz, M. A., Kirley, M., & Halgamuge, S. K. (2015). “A meta-learning prediction model of algorithm performance.” *Information Sciences*.
- Weinberger, E. (1990). “Correlated and uncorrelated fitness landscapes and how to tell the difference.” *Biological Cybernetics*, 63(5), 325–336.
- Vassilev, V. K., Fogarty, T. C., & Miller, J. F. (2000). “Information characteristics and the structure of landscapes.” *Evolutionary Computation*, 8(1), 31–60.
- Lunacek, M., & Whitley, D. (2006). “The dispersion metric and the CMA evolution strategy.” *GECCO*, 477–484.
- Jones, T., & Forrest, S. (1995). “Fitness distance correlation as a measure of problem difficulty for genetic algorithms.” *ICGA*, 184–192.
