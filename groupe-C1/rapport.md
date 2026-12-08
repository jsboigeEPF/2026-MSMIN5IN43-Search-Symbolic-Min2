# Rapport expérimental — C1

## Question et méthode

Nous examinons si les indicateurs de structure du paysage sont associés aux rangs relatifs de métaheuristiques. Le banc comprend Sphere, Rosenbrock, Rastrigin, Ackley, Schwefel, TSP-15 et QAP-15. Les indicateurs sont `r1`, dispersion, contenu en information, neutralité et FDC. Cinq stratégies sont comparées : recherche aléatoire (RS), hill climbing (HC), recuit simulé (SA), algorithme génétique (GA) et spécialiste DE/Tabou. Le protocole utilise 10 répétitions et 5 000 évaluations par exécution ; les graines sont dans `results/results_runs.csv`.

Chaque meilleure solution est vérifiée indépendamment : faisabilité (bornes ou permutation) et recalcul de la fonction objectif sans appeler la fonction du solveur. Solution, fitness et nombre d'évaluations sont enregistrés pour chaque répétition.

## Résultats

Rangs calculés à partir des médianes de fitness (1 = meilleur, égalités en rang moyen) :

| Problème | RS | HC | SA | GA | DE/Tabou |
|---|---:|---:|---:|---:|---:|
| Sphere | 5 | 3 | 4 | 2 | 1 |
| Rosenbrock | 5 | 3 | 4 | 1 | 2 |
| Rastrigin | 5 | 3 | 1 | 2 | 4 |
| Ackley | 5 | 4 | 2 | 1 | 3 |
| Schwefel | 5 | 3 | 1 | 2 | 4 |
| TSP-15 | 5 | 2.5 | 2.5 | 2.5 | 2.5 |
| QAP-15 | 5 | 1 | 3 | 4 | 2 |

Le rang gagnant change : DE sur Sphere, GA sur Rosenbrock et Ackley, SA sur Rastrigin et Schwefel, HC sur QAP. Pour TSP, HC, SA, GA et DE/Tabou ont des médianes pratiquement identiques (environ 312,999) et partagent le rang moyen 2,5 après application de la tolérance de classement (rtol = 1e-12, atol = 1e-12).

Les corrélations de Spearman marquantes sont FDC–rang SA : rho = 0,949 (p = 0,0138) et FDC–rang DE/Tabou : rho = -0,975 (p = 0,0048), calculées sur les cinq fonctions continues. RS a un rang constant (dernier sur les sept problèmes), donc sa corrélation est indéfinie. Les autres associations ne sont pas nettes dans ce petit échantillon.

## Interprétation et limites

Les résultats confirment que le meilleur algorithme dépend de l'instance, mais ne permettent pas d'apprendre une règle générale de sélection. Sept problèmes sont trop peu nombreux pour une conclusion prédictive ; les indicateurs sont mesurés une fois par problème, les p-values ne corrigent pas les comparaisons multiples, et le FDC suppose un optimum connu. Le TSP présente plusieurs égalités de médiane au budget choisi. De plus, `DE_or_Tabu` désigne deux méthodes distinctes selon le domaine, ce qui complique l'interprétation de sa corrélation. Enfin, le coût des sondages FLA est séparé du budget des solveurs.

## Fichiers et reproductibilité

`results/` contient les solutions vérifiées par répétition, médianes, rangs, indicateurs, corrélations et figures. `slides.pptx` est généré par `python src/create_slides.py`. Pour reproduire depuis `groupe-C1/` : `python src/run_project.py`. Les tests sont disponibles avec `python -m pytest tests -q`.
