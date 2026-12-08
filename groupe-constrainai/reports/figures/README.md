# Figures de soutenance ConstrainAI

15 figures, chacune en PNG (180 dpi) et SVG vectoriel éditable, produites par le
notebook exécuté depuis `src.analysis`. M1 bleu, M2 orange, M3 vert, M4 violet.
Les unités et dénominateurs sont inscrits sur les figures. Aucun score sémantique
n'est moyenné entre tâches. Les figures sont dérivées et régénérables ; les
archives sources, elles, sont immuables.

| Base du nom PNG/SVG | Contenu et périmètre |
|---|---|
| t1_validity | Syntaxe, schéma, réponse entière ; Full V3, n=30/méthode |
| t1_semantics | Historique n=30, score renseigné n=29 ; Full V3 |
| t1_hallucinations | Hallucinations sur objets conformes ; couverture null explicitée |
| t2_validity | Syntaxe, champs autorisés, réussite stricte ; Full V3, n=28 |
| t2_semantics | F1 conditionnel (M2 n=21), équivalence/synthèse n=28 |
| t3_validity | Syntaxe, structure, contraintes/refus correct ; Full V1, n=28 |
| t3_feasibility | Configurations valides sur 18, refus justifiés sur 10 |
| cost_tokens | Moyenne des tokens cumulés, tous cas n=30/tâche/méthode |
| cost_latency_mean | Moyenne de la durée autour du moteur, ms, tous cas n=30 |
| cost_latency_median | Médiane de cette durée, ms, tous cas n=30 |
| nouvelles tentatives_json | Cas retentés, récupérations opérationnelles et strictes ; n=30 |
| nouvelles tentatives_dsl | Même lecture pour les 28 recherches DSL |
| nouvelles tentatives_config | Même lecture pour les 28 configurations évaluables |
| prompt_evolution_smoke | V1/V2/V3, six cas par tâche/méthode, développement |
| prompt_evolution_full | Full existants seulement, n=30 JSON, n=28 DSL/Z3 |

Quand plusieurs méthodes ont les mêmes valeurs, leurs courbes se superposent.
Les tableaux du notebook conservent les valeurs individuelles. Les valeurs d'une
version sans Full sont absentes, pas interpolées. Les latences restent descriptives
(cache, ordre et charge non contrôlés), et les versions ne sont pas indépendantes.

Sources finales explicitement retenues : json_full_20261206T133044Z,
t2_full_20261204T171906Z, t3_full_20261205T235341Z. L'historique des prompts utilise
les quinze séries validées, séparées par tâche et suite.
