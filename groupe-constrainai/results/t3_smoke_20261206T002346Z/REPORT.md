# T3 — Rapport de la série `smoke`

Début (UTC) : 2026-12-06T00:23:46.995003+00:00. Modèle annoncé : `qwen2.5-1.5b-instruct`. Détails : `manifest.json`.

## Cas évaluables (6 par méthode)

| Métrique | baseline | structured | grammar | post_validation |
|---|---:|---:|---:|---:|
| runs | 6 | 6 | 6 | 6 |
| syntax_valid | 6 | 6 | 6 | 6 |
| syntax_rate | 1.000 | 1.000 | 1.000 | 1.000 |
| structure_valid | 6 | 6 | 6 | 6 |
| structure_rate | 1.000 | 1.000 | 1.000 | 1.000 |
| constraints_satisfied | 1 | 1 | 1 | 1 |
| constraint_rate | 0.167 | 0.167 | 0.167 | 0.167 |
| valid_configurations | 1 | 1 | 1 | 1 |
| invalid_configurations | 5 | 5 | 5 | 5 |
| correct_refusals | 0 | 0 | 0 | 0 |
| wrong_refusals | 0 | 0 | 0 | 0 |
| solver_unknown | 0 | 0 | 0 | 0 |
| evaluation_errors | 0 | 0 | 0 | 0 |
| generation_errors | 0 | 0 | 0 | 0 |
| mean_semantic_score | 0.250 | 0.250 | 0.250 | 0.250 |
| scored_runs | 6 | 6 | 6 | 6 |
| mean_engine_latency_ms | 646.435 | 555.223 | 533.934 | 1555.851 |
| mean_wall_ms | 706.770 | 610.514 | 583.745 | 1555.866 |
| prompt_tokens | 3737 | 3737 | 3737 | 10467 |
| completion_tokens | 186 | 186 | 186 | 496 |
| total_tokens | 3923 | 3923 | 3923 | 10963 |
| attempts | 6 | 6 | 6 | 16 |
| llm_calls | 6 | 6 | 6 | 16 |
| retried_runs | 0 | 0 | 0 | 5 |
| recovered_by_retry | 0 | 0 | 0 | 0 |
| failed_after_retry | 0 | 0 | 0 | 5 |
| measurement_audit_passed | True | True | True | True |

## Contraintes violées (nombre d'exécutions)

- `baseline` : C3_BUDGET : 3, C4_STOCK : 2, C5_RAM : 1
- `structured` : C3_BUDGET : 3, C4_STOCK : 2, C5_RAM : 1
- `grammar` : C3_BUDGET : 3, C4_STOCK : 2, C5_RAM : 1
- `post_validation` : C3_BUDGET : 3, C4_STOCK : 2, C5_RAM : 1

## Groupe `feasible`

| Méthode | exécutions | satisfaites | refus justifiés | refus injustifiés | erreurs d'évaluation | appels LLM |
|---|---:|---:|---:|---:|---:|---:|
| baseline | 4 | 1 | 0 | 0 | 0 | 4 |
| structured | 4 | 1 | 0 | 0 | 0 | 4 |
| grammar | 4 | 1 | 0 | 0 | 0 | 4 |
| post_validation | 4 | 1 | 0 | 0 | 0 | 10 |

## Groupe `infeasible`

| Méthode | exécutions | satisfaites | refus justifiés | refus injustifiés | erreurs d'évaluation | appels LLM |
|---|---:|---:|---:|---:|---:|---:|
| baseline | 2 | 0 | 0 | 0 | 0 | 2 |
| structured | 2 | 0 | 0 | 0 | 0 | 2 |
| grammar | 2 | 0 | 0 | 0 | 0 | 2 |
| post_validation | 2 | 0 | 0 | 0 | 0 | 6 |

## Exemples réels

### Configuration correcte

CFG-002, méthode `structured` : Un poste complet avec au moins 16 Go de RAM et un écran d'au moins 24 pouces, 900 euros maximum.

```json
{"laptop":"L002","monitor":"M002","keyboard":"K001","mouse":"S002"}
```

Erreurs : aucune

### JSON correct mais configuration invalide

CFG-001, méthode `baseline` : Je veux un poste de travail complet pas trop cher, budget maximum 700 euros.

```json
{"laptop":"L002","monitor":"M002","keyboard":"K001","mouse":"S002"}
```

Erreurs : C3_BUDGET: total price 845 EUR exceeds the budget of 700 EUR.

### Refus justifié

Aucun exemple observé dans cette série.

### Refus injustifié

Aucun exemple observé dans cette série.

## Tentatives de M4

- CFG-001 : invalid_configuration → invalid_configuration → invalid_configuration
- CFG-003 : invalid_configuration → invalid_configuration → invalid_configuration
- CFG-004 : invalid_configuration → invalid_configuration → invalid_configuration
- CFG-005 : invalid_configuration → invalid_configuration → invalid_configuration
- CFG-006 : invalid_configuration → invalid_configuration → invalid_configuration

Ce rapport est généré automatiquement ; l'interprétation est rédigée dans `docs/T3_RESULTS.md`.
