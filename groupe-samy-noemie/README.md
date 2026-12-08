# Mini-solveur CSP – Solveur générique de satisfaction de contraintes

## Groupe

| Membre | Contribution principale |
|---|---|
| Samy Ben Arbia | Conception et développement |
| Noémie Rialland | Évaluation et validation |

## Sujet

- **Identifiant du catalogue :** B4
- **Problématique :** Concevoir un solveur générique de problèmes de satisfaction de contraintes (CSP – Constraint Satisfaction Problem), capable de résoudre différentes instances à domaines finis. L'objectif est d'implémenter les principaux mécanismes de résolution (backtracking, propagation de contraintes, heuristiques et apprentissage de conflits), puis de comparer leurs performances à celles d'un solveur spécialisé, OR-Tools CP-SAT.
- **MVP :** Développer une bibliothèque Python permettant de modéliser et résoudre des CSP avec des variables, des domaines finis et différents types de contraintes. Le solveur doit proposer trois statuts de résultat (`SAT`, `UNSAT`, `TIMEOUT`), fournir des statistiques d'exécution et être testé sur plusieurs instances de référence : N-reines, Sudoku, coloration de graphes et problèmes de somme. Une comparaison avec OR-Tools permet d'évaluer les performances de l'implémentation.

## Architecture

Le projet est développé en Python pur (Python ≥ 3.11), sans dépendance externe pour le fonctionnement du solveur. Son architecture est organisée autour de plusieurs modules :

- **`csp/model.py` :** définit la structure `Problem`, qui contient les variables, leurs domaines finis et les contraintes associées.
- **`csp/constraints.py` :** implémente les différents types de contraintes :
  - `BinaryConstraint` : contraintes entre deux variables.
  - `AllDifferent` : impose des valeurs distinctes dans un ensemble de variables.
  - `SumEquals` : impose une somme égale à une valeur cible.
- **`csp/solver.py` :** contient le moteur de résolution par backtracking sur pile explicite, les options de configuration (`SolverOptions`) et les résultats (`SolveResult`).
- **`csp/propagation.py` :** implémente l'algorithme AC-3 pour les contraintes binaires, ainsi que des filtrages adaptés aux contraintes globales.
- **`csp/heuristics.py` :** implémente les heuristiques MRV (choix de la variable ayant le plus petit domaine) et LCV (choix des valeurs les moins contraignantes).
- **`csp/learning.py` :** gère une mémoire FIFO de nogoods, permettant de mémoriser des combinaisons de valeurs déjà identifiées comme incompatibles.
- **`instances/` :** regroupe les générateurs des différentes instances de problèmes.
- **`benchmarks/` :** contient le lanceur de benchmarks, l'export des résultats CSV et l'adaptateur permettant de comparer le solveur à OR-Tools CP-SAT.

Le fonctionnement général repose sur les étapes suivantes :

1. Modélisation du problème sous forme de variables, domaines et contraintes.
2. Sélection d'une variable et d'une valeur à explorer.
3. Affectation de la valeur et propagation éventuelle des contraintes.
4. Détection des conflits et retour arrière si nécessaire.
5. Mémorisation éventuelle des conflits dans les nogoods.
6. Retour d'une solution vérifiée, d'une preuve d'insatisfiabilité ou d'un dépassement du temps imparti.

Les domaines sont immuables au sein de chaque branche de recherche : chaque branche dispose de sa propre copie des domaines, ce qui simplifie la restauration lors du backtracking.

## Installation

**Prérequis :**
- Python ≥ 3.11.
- pip pour installer les dépendances facultatives.

Cloner le dépôt puis se placer à sa racine :

```bash
git clone <URL_DU_DEPOT>
cd <NOM_DU_DEPOT>
```

Le solveur utilise uniquement la bibliothèque standard Python. Pour l'utiliser sans comparaison avec OR-Tools, aucune installation supplémentaire n'est nécessaire.

Pour installer les dépendances nécessaires aux benchmarks :

```bash
python -m pip install -r benchmarks/requirements.txt
```

Les dépendances de comparaison sont isolées dans `benchmarks/requirements.txt`, afin de conserver un solveur autonome.

## Utilisation

### Lancement du solveur

Résoudre une instance du problème des N-reines :

```bash
python -m instances.nqueens 8
```

Vérifier les neuf instances du catalogue :

```bash
python -m instances.catalog
```

### Utilisation comme bibliothèque

```python
from csp.model import Problem
from csp.constraints import BinaryConstraint
from csp.solver import SolverOptions, solve

problem = Problem(
    variables=("x", "y"),
    domains={"x": (1, 2), "y": (1, 2)},
    constraints=(
        BinaryConstraint("x", "y", lambda x, y: x != y),
    ),
)

result = solve(
    problem,
    SolverOptions(
        propagation=True,
        heuristics=True,
        time_limit_s=5.0
    )
)

print(result.status, result.assignment, result.stats.nodes)
```

Résultat attendu :

```text
SAT {'x': 1, 'y': 2} 1
```

### Scénario de démonstration

Trois démonstrations permettent de présenter les fonctionnalités principales :

1. **Résolution simple :** résoudre le problème des 4-reines et afficher une solution.
2. **Impact de la propagation :** comparer la résolution d'un Sudoku avec et sans propagation des contraintes.
3. **Évaluation des performances :** exécuter la campagne complète de benchmarks et générer un fichier CSV.

```bash
python -m instances.nqueens 4
```

## Tests

Exécuter l'ensemble des tests automatisés :

```bash
python -m unittest discover -s tests -v
```

Les tests couvrent les principales fonctionnalités du solveur :
- Modélisation des variables, domaines et contraintes.
- Vérification des contraintes binaires et globales.
- Résolution de problèmes satisfaisables (`SAT`).
- Détection de problèmes insatisfaisables (`UNSAT`).
- Gestion des limites de temps (`TIMEOUT`).
- Propagation des contraintes et réduction des domaines.
- Sélection des variables et ordonnancement des valeurs par heuristiques.
- Apprentissage et réutilisation des nogoods.
- Vérification des affectations retournées.

Le projet dispose également de neuf instances de référence permettant de tester différents comportements : solutions simples, problèmes plus complexes et instances volontairement insatisfaisables.

## Résultats et évaluation

### Protocole expérimental

Une campagne de benchmarks a été réalisée sur Python 3.13, macOS arm64, avec cinq répétitions par instance et une limite de résolution de 1 seconde.

Neuf instances ont été évaluées en comparant cinq configurations :
- **Référence :** backtracking seul.
- **Propagation :** backtracking avec propagation des contraintes.
- **Heuristiques :** backtracking avec MRV et LCV.
- **Complet :** propagation, heuristiques et apprentissage de nogoods.
- **CP-SAT :** solveur OR-Tools utilisé comme référence externe.

Les temps indiqués correspondent aux temps d'exécution moyens en millisecondes.

### Résultats

| Instance | Référence | Propagation | Heuristiques | Complet | CP-SAT |
|---|---:|---:|---:|---:|---:|
| queens-3 (UNSAT) | 0,020 | 0,023 | 0,040 | 0,016 | 0,014 |
| queens-4 | 0,024 | 0,133 | 0,084 | 0,155 | 0,315 |
| queens-6 | 0,145 | 0,741 | 0,876 | 1,011 | 2,165 |
| queens-8 | 0,864 | 2,695 | 5,856 | 2,113 | 4,661 |
| sudoku-classic | TIMEOUT | 18,8 | TIMEOUT | 23,3 | **0,661** |
| sudoku-conflict (UNSAT) | 0,032 | 0,042 | 1,392 | 0,182 | 0,038 |
| triangle-2 (UNSAT) | 0,011 | 0,031 | 0,032 | 0,035 | 0,018 |
| triangle-3 | 0,008 | 0,052 | 0,021 | 0,062 | 0,308 |
| sum-negative | 0,005 | 0,016 | 0,011 | 0,018 | 0,064 |

### Interprétation

Plusieurs enseignements ressortent de cette expérimentation :

- **La propagation est déterminante pour les problèmes complexes :** sur le Sudoku classique, le backtracking seul et les heuristiques seules dépassent la limite de temps. La propagation permet de trouver une solution en 18,8 ms.
- **Les mécanismes avancés ne sont pas toujours avantageux :** sur les petites instances des N-reines, le backtracking seul est souvent plus rapide. Le coût de propagation et d'évaluation des heuristiques dépasse parfois le gain obtenu grâce à la réduction de l'espace de recherche.
- **OR-Tools est particulièrement performant sur les problèmes complexes :** CP-SAT résout le Sudoku classique en 0,661 ms, contre 18,8 ms pour notre configuration avec propagation. Son présolve et ses propagateurs compilés lui donnent un avantage important.
- **L'apprentissage des conflits apporte un gain limité :** les nogoods sont peu réutilisés sur les petites instances. Un effet positif est néanmoins observé sur Sudoku avec conflits, où l'apprentissage améliore le temps de résolution de 21 % par rapport à la propagation seule.
- **Le choix des heuristiques dépend de l'instance :** MRV et LCV peuvent dégrader les performances lorsque le problème est déjà facile à résoudre.

### Conclusion

Le projet aboutit à un solveur CSP générique et autonome, capable de traiter plusieurs familles de problèmes. Les expérimentations montrent que les performances dépendent fortement de la structure des instances et des mécanismes activés.

Le principal enseignement est qu'il n'existe pas de configuration universellement optimale : le backtracking simple est efficace sur les petites instances, tandis que la propagation devient essentielle sur les problèmes plus complexes. OR-Tools reste nettement supérieur sur certaines instances difficiles, ce qui illustre l'intérêt des solveurs spécialisés et optimisés.

## Limites et plan B

### Limites connues

- Le solveur est développé en Python, ce qui implique un coût d'exécution supérieur à celui de solveurs compilés sur certaines instances.
- La propagation AC-3 concerne uniquement les contraintes binaires.
- Le filtrage des contraintes globales (`AllDifferent` et `SumEquals`) repose sur des règles simples : retrait des singletons et vérification par bornes. Il ne garantit donc pas la propagation la plus forte possible.
- L'apprentissage des nogoods est limité à une mémoire FIFO de capacité configurable (1 024 par défaut).
- Les performances varient fortement selon la structure des problèmes et les options activées.
- OR-Tools est une dépendance externe nécessaire uniquement pour les comparaisons.

### Coût et dépendances

Le solveur lui-même ne nécessite aucune dépendance externe et fonctionne avec la bibliothèque standard Python. OR-Tools est facultatif et utilisé uniquement pour les benchmarks comparatifs.

### Plan B pour la démonstration

Si l'environnement de démonstration ne permet pas d'installer OR-Tools ou si une résolution prend trop de temps, plusieurs solutions sont prévues :

- Utiliser les instances simples, notamment les 4-reines et les problèmes de somme.
- Présenter les résultats de la campagne complète déjà réalisés.
- Utiliser les commandes de démonstration avec une limite de temps de 1 seconde.
- S'appuyer sur les fichiers CSV générés pour présenter les comparaisons sans devoir relancer tous les calculs.

## Répartition du travail

Le projet est développé en équipe. La répartition des responsabilités couvre les différents aspects du projet :

- **Modélisation :** définition de la représentation des problèmes, des variables, des domaines et des contraintes.
- **Développement du solveur :** implémentation du backtracking, de la propagation et des mécanismes de recherche.
- **Optimisation :** développement des heuristiques MRV/LCV et de l'apprentissage des nogoods.
- **Évaluation :** création des instances de référence, intégration d'OR-Tools et réalisation des benchmarks.
- **Validation :** écriture des tests automatisés, vérification des résultats et documentation.

Les contributions individuelles et les responsabilités précises de chaque membre sont à compléter.

## Licence et références

### Licences

- **Code source :** licence du dépôt à préciser.
- **Données :** instances de référence générées par le projet ; aucune base de données externe n'est nécessaire.
- **OR-Tools :** bibliothèque open source distribuée sous licence Apache 2.0.

### Références techniques

- **OR-Tools :** https://developers.google.com/optimization
- **Documentation Python :** https://docs.python.org/3/
- **Algorithme AC-3 :** Mackworth, A. K. (1977), *Consistency in Networks of Relations*.
- **MRV et LCV :** heuristiques classiques de résolution des problèmes de satisfaction de contraintes.
- **Backtracking :** méthode classique de recherche arborescente avec retour arrière.