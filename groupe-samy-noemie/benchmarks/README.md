# Protocole de mesure

Depuis la racine du projet, installer la dépendance de comparaison avec
`python -m pip install -r benchmarks/requirements.txt`.

```powershell
python -m benchmarks.run --case queens-4 --case sudoku-classic --case triangle-3 --repeats 1 --out benchmarks/smoke.csv
python -m benchmarks.run --repeats 5 --limit 1 --seed 42 --out benchmarks/results.csv
```

Le lanceur cherche une solution par essai sur les neuf instances du catalogue.
Chaque ligne CSV décrit une instance, sa configuration et une répétition.
Les paramètres de l’instance sont en JSON. Le CSV consigne aussi les versions,
la machine, les options, la durée, le statut et les compteurs disponibles.

Le chronomètre commence après la construction du modèle. Pour le solveur CSP,
`solve_s` couvre l’appel `solve`, y compris ses initialisations. Pour CP-SAT,
il couvre l’appel `solver.solve(model)`, y compris le présolve et le passage
par Python. La conversion CP-SAT est mesurée séparément dans `build_s`, une
fois par instance. Sa durée est répétée dans le CSV à titre informatif. Le
catalogue CSP est construit avant les essais et son coût est hors mesure.
La vérification indépendante des solutions est effectuée après le chronométrage.

Chaque solveur reçoit la même limite. Le délai CSP est coopératif et le délai
CP-SAT s’applique à son solveur, donc le temps observé peut légèrement dépasser
la limite. CP-SAT utilise un seul worker et une graine de 42 par défaut. Les
variantes CSP sont déterministes. Les modèles CP-SAT emploient les mêmes
domaines, des tables autorisées pour les prédicats binaires et les contraintes
natives pour les globales.

La sortie affiche la médiane des essais conclusifs et le nombre d’expirations
par instance et configuration. Une médiane peut donc porter sur un sous-ensemble
des répétitions. Les compteurs de branches et conflits CP-SAT ont leurs propres
définitions. Les comparaisons de nœuds et de retours arrière utilisent uniquement
les variantes CSP. Une affectation invalide ou un désaccord SAT/UNSAT interrompt
le lancement avec l’identifiant du cas.

L’option `--allow-missing-ortools` produit des lignes `BLOCKED` sans durée ni
compteur lorsque le paquet OR-Tools manque. Les CSV enregistrés dans ce dossier
ont été produits avec cette option. Les résultats CP-SAT restent à mesurer
dans un environnement où la dépendance est disponible.
