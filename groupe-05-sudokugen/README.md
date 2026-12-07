# SudokuGen - G05 / B3
Générateur de Sudoku 9×9 à solution unique, difficulté cible et symétrie rotationnelle optionnelle. Module Search & Symbolic.

## Installation (Linux)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
python benchmark.py --n 100
streamlit run app.py
```
Python-SAT/MiniSat22 est le moteur principal. Si absent, le programme utilise la bibliothèque système libz3 (Linux) pour résoudre exactement la même CNF. Aucune clé API ni donnée externe. Le benchmark joint utilise MiniSat22. L’interface permet de comparer les méthodes, afficher la solution témoin, exporter une grille JSON et consulter les résultats CSV.

## Méthode
729 variables booléennes x(i,d), 324 groupes exactement-un. Chaque groupe de 9 variables produit une clause positive et 36 clauses binaires négatives, soit 11 988 clauses. Une grille pleine valide S est construite par permutations d'un motif Sudoku. Elle fournit un témoin d'existence. La clause de blocage contient les 81 littéraux négatifs correspondant à S. Pour chaque retrait, les indices restants deviennent des hypothèses: SAT signifie une autre solution, UNSAT signifie unicité puisque S reste compatible. On restaure les indices si SAT. La symétrie concerne les positions des indices, non les chiffres. Aucun certificat DRAT externe n'est exporté; le verdict est contrôlé indépendamment par recherche MRV jusqu'à deux solutions.

## Calibration
Easy : naked singles seuls; medium : hidden singles nécessaires; hard : recherche MRV après épuisement des singles. Cibles initiales de 40/32/25 indices; jusqu'à huit essais, conservation du candidat le plus proche. La difficulté cible n'est pas garantie. La baseline retire au hasard sans contrôle intermédiaire, avec les mêmes cibles et graines; elle vérifie l'unicité après génération. Le budget de recherche diffère (un essai baseline, huit maximum SAT), les temps incluent le coût de calibration et la vérification SAT finale, mais pas le contrôle MRV externe.

## Résultats réels
100 graines (0–99), trois niveaux alternés, symétrie pour graines paires, 100 grilles par méthode. Moteur MiniSat22. SAT : 100/100 uniques, 99/100 de difficulté cible, 10,01 ms moyen. Baseline : 13/100 uniques, 45/100 de difficulté cible, 3,30 ms moyen. Les deux critères (unicité indépendante et niveau demandé) sont satisfaits pour 99/100 grilles SAT contre 12/100 grilles aléatoires. La graine 8 donne une grille SAT unique de niveau intermédiaire au lieu de difficile. Le score de difficulté baseline inclut les grilles ambiguës et ne constitue donc pas une mesure de qualité comparable à lui seul. Quatre tests réussis. Voir results/benchmark.csv et results/difficulty.png. Les temps dépendent du moteur et de la machine.

Le JSON est un fichier de résultats de petite taille, pas un dataset téléchargé. Pour contrôler uniquement les grilles certifiées :
```bash
python -c 'import json; x=json.load(open("results/grids.json")); json.dump([g for g in x if g["method"]=="sat"],open("/tmp/sudokugen-certified.json","w"))'
python verify.py /tmp/sudokugen-certified.json
```

## Limites
Permutations d'une seule famille de grilles complètes (distribution non uniforme), calibration heuristique et non universelle, retrait glouton sans garantie de minimalité, pas de preuve UNSAT exportée, comparaison baseline à budget différent. L'étude porte sur 100 graines et non toutes les grilles possibles.

## Liens avec le cours
Z3-18-Sudoku-Modes-Python : domaine, rangées, colonnes, blocs, indices, deux représentations SMT sur 4×4. Ici extension à 9×9 avec CNF propositionnelle et clause de blocage.
