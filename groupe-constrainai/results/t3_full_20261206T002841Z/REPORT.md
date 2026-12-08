# T3 — Rapport de la série `full`

Début (UTC) : 2026-12-06T00:28:41.551904+00:00. Modèle annoncé : `qwen2.5-1.5b-instruct`. Détails : `manifest.json`.

## Cas évaluables (28 par méthode)

| Métrique | baseline | structured | grammar | post_validation |
|---|---:|---:|---:|---:|
| runs | 28 | 28 | 28 | 28 |
| syntax_valid | 28 | 28 | 28 | 28 |
| syntax_rate | 1.000 | 1.000 | 1.000 | 1.000 |
| structure_valid | 28 | 28 | 28 | 28 |
| structure_rate | 1.000 | 1.000 | 1.000 | 1.000 |
| constraints_satisfied | 6 | 6 | 6 | 6 |
| constraint_rate | 0.214 | 0.214 | 0.214 | 0.214 |
| valid_configurations | 6 | 6 | 6 | 6 |
| invalid_configurations | 22 | 22 | 22 | 22 |
| correct_refusals | 0 | 0 | 0 | 0 |
| wrong_refusals | 0 | 0 | 0 | 0 |
| solver_unknown | 0 | 0 | 0 | 0 |
| evaluation_errors | 0 | 0 | 0 | 0 |
| generation_errors | 0 | 0 | 0 | 0 |
| mean_semantic_score | 0.396 | 0.396 | 0.396 | 0.414 |
| scored_runs | 28 | 28 | 28 | 28 |
| mean_engine_latency_ms | 550.946 | 549.676 | 544.944 | 1540.481 |
| mean_wall_ms | 605.296 | 602.794 | 597.472 | 1540.497 |
| prompt_tokens | 17619 | 17619 | 17619 | 47673 |
| completion_tokens | 868 | 868 | 868 | 2232 |
| total_tokens | 18487 | 18487 | 18487 | 49905 |
| attempts | 28 | 28 | 28 | 72 |
| llm_calls | 28 | 28 | 28 | 72 |
| retried_runs | 0 | 0 | 0 | 22 |
| recovered_by_retry | 0 | 0 | 0 | 0 |
| failed_after_retry | 0 | 0 | 0 | 22 |
| measurement_audit_passed | True | True | True | True |

## Contraintes violées (nombre d'exécutions)

- `baseline` : C3_BUDGET : 12, C4_STOCK : 8, C5_RAM : 6, C6_STORAGE : 5, C8_CONNECTION : 2, C7_SCREEN : 1
- `structured` : C3_BUDGET : 12, C4_STOCK : 8, C5_RAM : 6, C6_STORAGE : 5, C8_CONNECTION : 2, C7_SCREEN : 1
- `grammar` : C3_BUDGET : 12, C4_STOCK : 8, C5_RAM : 6, C6_STORAGE : 5, C8_CONNECTION : 2, C7_SCREEN : 1
- `post_validation` : C3_BUDGET : 12, C4_STOCK : 6, C5_RAM : 6, C8_CONNECTION : 4, C6_STORAGE : 3, C7_SCREEN : 1

## Groupe `feasible`

| Méthode | exécutions | satisfaites | refus justifiés | refus injustifiés | erreurs d'évaluation | appels LLM |
|---|---:|---:|---:|---:|---:|---:|
| baseline | 18 | 6 | 0 | 0 | 0 | 18 |
| structured | 18 | 6 | 0 | 0 | 0 | 18 |
| grammar | 18 | 6 | 0 | 0 | 0 | 18 |
| post_validation | 18 | 6 | 0 | 0 | 0 | 42 |

## Groupe `infeasible`

| Méthode | exécutions | satisfaites | refus justifiés | refus injustifiés | erreurs d'évaluation | appels LLM |
|---|---:|---:|---:|---:|---:|---:|
| baseline | 10 | 0 | 0 | 0 | 0 | 10 |
| structured | 10 | 0 | 0 | 0 | 0 | 10 |
| grammar | 10 | 0 | 0 | 0 | 0 | 10 |
| post_validation | 10 | 0 | 0 | 0 | 0 | 30 |

## Groupe `invalid_requirements`

| Méthode | exécutions | satisfaites | refus justifiés | refus injustifiés | erreurs d'évaluation | appels LLM |
|---|---:|---:|---:|---:|---:|---:|
| baseline | 2 | 0 | 0 | 0 | 2 | 2 |
| structured | 2 | 0 | 0 | 0 | 2 | 2 |
| grammar | 2 | 0 | 0 | 0 | 2 | 2 |
| post_validation | 2 | 0 | 0 | 0 | 2 | 6 |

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
- CFG-009 : invalid_configuration → invalid_configuration → invalid_configuration
- CFG-010 : invalid_configuration → invalid_configuration → invalid_configuration
- CFG-012 : invalid_configuration → invalid_configuration → invalid_configuration
- CFG-013 : invalid_configuration → invalid_configuration → invalid_configuration
- CFG-014 : invalid_configuration → invalid_configuration → invalid_configuration
- CFG-015 : invalid_configuration → invalid_configuration → invalid_configuration
- CFG-016 : invalid_configuration → invalid_configuration → invalid_configuration
- CFG-017 : invalid_configuration → invalid_configuration → invalid_configuration
- CFG-018 : invalid_configuration → invalid_configuration → invalid_configuration
- CFG-019 : invalid_configuration → invalid_configuration → invalid_configuration
- CFG-020 : invalid_configuration → invalid_configuration → invalid_configuration
- CFG-021 : invalid_configuration → invalid_configuration → invalid_configuration
- CFG-022 : invalid_configuration → invalid_configuration → invalid_configuration
- CFG-023 : invalid_configuration → invalid_configuration → invalid_configuration
- CFG-024 : invalid_configuration → invalid_configuration → invalid_configuration
- CFG-025 : invalid_configuration → invalid_configuration → invalid_configuration
- CFG-028 : invalid_configuration → invalid_configuration → invalid_configuration

Ce rapport est généré automatiquement ; l'interprétation est rédigée dans `docs/T3_RESULTS.md`.
