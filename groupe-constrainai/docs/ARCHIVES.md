# Lire les archives expérimentales

Les quinze rapports historiques sous `results/<expérience>/REPORT.md` sont **conservés octet pour octet**. Leurs empreintes font partie des preuves de reproductibilité. Ils comprennent parfois des titres anglais, des clés techniques et de nombreux prompts ou sorties originaux ; ceux-ci ne sont pas traduits dans les archives.

Les synthèses  complètes sont [T1_RESULTS.md](T1_RESULTS.md), [T2_RESULTS.md](T2_RESULTS.md), [T3_RESULTS.md](T3_RESULTS.md), ainsi que le notebook et [BENCHMARK.md](BENCHMARK.md). Ce guide constitue une version française séparée de lecture des rubriques, et non une prétendue traduction intégrale des preuves brutes. Aucune valeur ni annotation n’est substituée dans les originaux.

## Correspondance des rubriques

| Rubrique ou clé originale | Lecture |
|---|---|
| Summary / Results / runs | Synthèse / résultats / évaluations |
| syntax_valid | Validité syntaxique |
| operational_valid | Validité opérationnelle, propre à la tâche |
| semantic_score | Score sémantique propre à la tâche, non moyennable entre tâches |
| exact_match / fully_correct / semantic_valid | Accord exact ou réussite stricte, selon la définition de la tâche |
| prompt / completion tokens | Tokens en entrée / en sortie |
| engine_wall_ms | Durée autour du moteur en millisecondes |
| attempts / retries | Tentatives / nouvelles tentatives |
| recovered_by_retry | Récupération opérationnelle, pas nécessairement sémantique |
| correct_refusal / wrong_refusal | Refus justifié / injustifié |
| feasible / infeasible | Faisable / infaisable |
| UNKNOWN | Solveur indéterminé, jamais accepté comme preuve |
| Generation reached the token limit. | Génération arrêtée à la limite des tokens ; message original conservé |

## Suites et versions

**Smoke** désigne la suite réduite de six cas ; **Full** la suite complète. Ces termes restent dans les identifiants historiques et commandes. V1/V2/V3 sont des versions de développement après observation, pas des expériences indépendantes.
La sélection principale reste T1 Full V3, T2 Full V3 et T3 Full V1, sans sélection chronologique automatique.
Le chargement des quinze séries, leurs dénominateurs et l’inventaire des rapports sont décrits dans [INVENTAIRE.md](INVENTAIRE.md). Les contenus d’exemples en anglais dans les fiches de tâches sont des citations originales, pas des prompts nouvellement traduits ou exécutés.
