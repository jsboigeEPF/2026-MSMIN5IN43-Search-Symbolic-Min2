# Projet D4 : programmation par ensembles de réponses (ASP, Clingo) face à CP-SAT

Cours MSMIN5IN43 (Min2), EPF, 2026-2027.

## Groupe

| Membre | Contribution principale |
|---|---|
| Mame Diarra Ndiaye (@Diarra-blip) | Projet individuel : modélisation, code, vérificateurs, tests, notebook, rapport |

## Sujet

- **Identifiant du catalogue :** D4, Programmation par ensembles de réponses (ASP) avec Clingo.
- **Problématique :** que sait exprimer facilement l'ASP, et que lui coûte l'arithmétique face à un solveur de contraintes ? On compare modélisation et performance avec CP-SAT sur les mêmes instances.
- **MVP :** deux problèmes (sélection de projets sous budget en maximisation, emploi du temps d'examens en minimisation), chacun résolu par un glouton, par ASP et par CP-SAT, avec un vérificateur indépendant.

## Architecture

Tout le code est dans `d4_asp_vs_cpsat.py` :

- **Générateurs d'instances** (`gen_projects`, `gen_exams`) : données synthétiques, reproductibles grâce à une graine fixe (`seed=1`).
- **Baselines gloutonnes** (`greedy_projects`, `greedy_exams`).
- **Modèles ASP** (`ASP_PROJECTS`, `ASP_EXAMS`) exécutés via les liaisons Python de Clingo.
- **Modèles CP-SAT** (`cpsat_projects`, `cpsat_exams`) avec OR-Tools.
- **Vérificateurs indépendants** (`verify_projects`, `verify_exams`) : ils ne dépendent d'aucun solveur et recomptent les contraintes violées (dépassement de budget, conflits entre projets retenus, cours non placés, conflits de créneau).

Autres fichiers : `test_d4.py` (tests `pytest`), `d4_analyse.ipynb` (notebook d'analyse et de visualisation), `make_notebook.py` (script qui régénère le notebook), `resultats.txt` (sortie brute du script de référence).

### Syntaxe Clingo utilisée

- Règle de choix : `{ select(P) : project(P) }.`
- Exactement un choix : `1 { assign(C,S) : slot(S) } 1 :- course(C).`
- Contraintes d'intégrité : `:- conflict(P,Q), select(P), select(Q).`
- Agrégat : `:- #sum { C,P : select(P), cost(P,C) } > B, budget(B).`
- Règle dérivée : `used(S) :- assign(_,S).`
- Optimisation : `#maximize { V,P : select(P), value(P,V) }.` et `#minimize { 1,S : used(S) }.`

## Installation

Python 3.10 ou plus récent.

```bash
python -m venv venv
# Windows : venv\Scripts\activate      Linux/Mac : source venv/bin/activate
pip install -r requirements.txt
```

Aucun service externe ni clé API n'est utilisé (pas de fichier `.env` nécessaire).

## Utilisation

```bash
python d4_asp_vs_cpsat.py
```

Durée : environ 20 s (limite de 10 s par solveur). Pour le notebook :

```bash
python make_notebook.py
python -m nbconvert --to notebook --execute --inplace d4_analyse.ipynb
```

Puis ouvrir `d4_analyse.ipynb`.

## Tests

```bash
python -m pytest -q
```

Les tests couvrent : les vérificateurs sur des cas construits à la main (solution valide, dépassement de budget, conflit, cours non placé, cumul de violations), la reproductibilité des générateurs, et la cohérence glouton / ASP / CP-SAT sur de petites instances (0 violation, même optimum, glouton jamais meilleur que l'optimum).

## Résultats et évaluation

**Protocole.** Projets : n = 15, 30, 45 (coût entier dans [5, 30], valeur dans [10, 60], budget égal au tiers du coût total, n/2 conflits). Examens : n = 15, 25, 40 (probabilité de conflit 0,2). Limite de 10 s par solveur. Le résultat du glouton fixe le nombre maximal de créneaux autorisé aux solveurs. Violations : 0 pour toutes les méthodes sur toutes les instances.

**Problème 1 : projets (valeur à maximiser)**

| n | Budget | Glouton | ASP (optimal, temps) | CP-SAT (optimal, temps) |
|---|---|---|---|---|
| 15 | 97 | 317 | 317 (oui, 0,015 s) | 317 (oui, 0,023 s) |
| 30 | 183 | 527 | 538 (oui, 0,171 s) | 538 (oui, 0,034 s) |
| 45 | 285 | 893 | 893 (non, 10,015 s) | 893 (oui, 0,025 s) |

**Problème 2 : examens (créneaux à minimiser)**

| n | Conflits | Glouton | ASP (optimal, temps) | CP-SAT (optimal, temps) |
|---|---|---|---|---|
| 15 | 18 | 3 | 3 (oui, 0,005 s) | 3 (oui, 0,027 s) |
| 25 | 60 | 4 | 4 (oui, 0,005 s) | 4 (oui, 0,034 s) |
| 40 | 149 | 5 | 4 (oui, 0,015 s) | 4 (oui, 0,068 s) |

**Interprétation.** Quand les deux solveurs prouvent l'optimalité, ils trouvent la même valeur. Le glouton est sous-optimal sur les projets (n = 30) et sur les examens (n = 40). Sur 45 projets, ASP renvoie la valeur optimale mais ne parvient pas à la prouver en 10 s, alors que CP-SAT la prouve en 0,025 s. Sur les examens, ASP est plus rapide que CP-SAT sur toutes les instances testées.

### Comparaison ASP / CP-SAT

**Modélisation.** Le modèle ASP est plus court et proche de l'énoncé : quatre lignes pour les projets et cinq pour les examens, contre une dizaine de lignes Python pour chaque modèle CP-SAT. ASP exprime naturellement les relations, les règles dérivées, les choix et les contraintes d'intégrité, et se prête au raisonnement par défaut. CP-SAT impose de déclarer variables, domaines et contraintes, mais offre une arithmétique entière native et des contraintes globales.

**Performance.** Sur les projets, qui mêlent somme pondérée et optimisation, CP-SAT est nettement plus rapide et passe mieux à l'échelle : Clingo doit instancier l'agrégat `#sum` puis prouver l'optimalité sans relaxation linéaire. Sur la coloration (examens), purement combinatoire, ASP est plus rapide sur nos instances, sans doute en partie parce que CP-SAT supporte un coût fixe de construction du modèle à cette taille.

**En résumé.** ASP convient à la modélisation symbolique rapide et aux problèmes de nature logique ; CP-SAT convient à l'optimisation numérique et aux instances plus grandes.

## Limites et plan B

- Instances synthétiques de petite taille, une seule graine : conclusions non généralisables statistiquement.
- Chaque temps est une mesure unique, sensible à la machine ; les écarts de quelques millisecondes ne sont pas significatifs.
- « Non optimal » signifie « optimalité non prouvée en 10 s », pas « mauvaise solution ».
- Le temps ASP inclut le grounding, le temps CP-SAT la construction du modèle.
- Le raisonnement par défaut (exceptions), point fort de l'ASP, n'est pas traité.
- La valeur renvoyée par ASP sur 45 projets est celle d'une recherche interrompue à 10 s : elle peut varier d'une exécution à l'autre (par exemple 889 ou 893), sans preuve d'optimalité. CP-SAT prouve l'optimum (893) en quelques centièmes de seconde.
- Plan B de démonstration : `resultats.txt` contient la sortie de référence, et le notebook contient les résultats déjà exécutés. Aucune dépendance externe.

## Répartition du travail

Projet individuel

## Licence et références

- Code du projet : licence MIT (celle du dépôt). Clingo (Potassco) : licence MIT. OR-Tools : licence Apache 2.0. Données : synthétiques, générées par le script.
- Gelfond & Kahl, *Knowledge Representation, Reasoning, and the Design of Intelligent Agents*, Cambridge University Press, 2014.
- Potassco (Clingo) : https://potassco.org
- Documentation OR-Tools CP-SAT : https://developers.google.com/optimization

## Usage d'un assistant d'IA

Un assistant d'IA générative (Claude) a été utilisé comme aide à la rédaction du code, des tests, du notebook et du README.