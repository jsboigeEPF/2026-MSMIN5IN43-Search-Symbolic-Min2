# T3 — Rapport de la série `smoke`

Début (UTC) : 2026-12-05T23:51:55.226866+00:00. Modèle annoncé : `qwen2.5-1.5b-instruct`. Détails : `manifest.json`.

## Cas évaluables (6 par méthode)

| Métrique | baseline | structured | grammar | post_validation |
|---|---:|---:|---:|---:|
| runs | 6 | 6 | 6 | 6 |
| syntax_valid | 2 | 6 | 6 | 2 |
| syntax_rate | 0.333 | 1.000 | 1.000 | 0.333 |
| structure_valid | 2 | 6 | 6 | 2 |
| structure_rate | 0.333 | 1.000 | 1.000 | 0.333 |
| constraints_satisfied | 1 | 2 | 1 | 1 |
| constraint_rate | 0.167 | 0.333 | 0.167 | 0.167 |
| valid_configurations | 0 | 0 | 0 | 0 |
| invalid_configurations | 1 | 3 | 5 | 1 |
| correct_refusals | 1 | 2 | 1 | 1 |
| wrong_refusals | 0 | 1 | 0 | 0 |
| solver_unknown | 0 | 0 | 0 | 0 |
| evaluation_errors | 0 | 0 | 0 | 0 |
| generation_errors | 0 | 0 | 0 | 0 |
| mean_semantic_score | 0.250 | 0.528 | 0.361 | 0.250 |
| scored_runs | 6 | 6 | 6 | 6 |
| mean_engine_latency_ms | 593.674 | 430.949 | 496.324 | 1385.091 |
| mean_wall_ms | 601.066 | 464.560 | 528.096 | 1385.116 |
| prompt_tokens | 5237 | 5237 | 5237 | 14505 |
| completion_tokens | 163 | 163 | 197 | 500 |
| total_tokens | 5400 | 5400 | 5434 | 15005 |
| attempts | 6 | 6 | 6 | 16 |
| llm_calls | 6 | 6 | 6 | 16 |
| retried_runs | 0 | 0 | 0 | 5 |
| recovered_by_retry | 0 | 0 | 0 | 0 |
| failed_after_retry | 0 | 0 | 0 | 5 |
| measurement_audit_passed | True | True | True | True |

## Contraintes violées (nombre d'exécutions)

- `baseline` : C4_STOCK : 1, C5_RAM : 1
- `structured` : C3_BUDGET : 2, C8_CONNECTION : 1, WRONG_REFUSAL : 1, C4_STOCK : 1, C5_RAM : 1
- `grammar` : C3_BUDGET : 4, C4_STOCK : 2, C8_CONNECTION : 1, C5_RAM : 1
- `post_validation` : C4_STOCK : 1, C5_RAM : 1

## Groupe `feasible`

| Méthode | exécutions | satisfaites | refus justifiés | refus injustifiés | erreurs d'évaluation | appels LLM |
|---|---:|---:|---:|---:|---:|---:|
| baseline | 4 | 0 | 0 | 0 | 0 | 4 |
| structured | 4 | 0 | 0 | 1 | 0 | 4 |
| grammar | 4 | 0 | 0 | 0 | 0 | 4 |
| post_validation | 4 | 0 | 0 | 0 | 0 | 12 |

## Groupe `infeasible`

| Méthode | exécutions | satisfaites | refus justifiés | refus injustifiés | erreurs d'évaluation | appels LLM |
|---|---:|---:|---:|---:|---:|---:|
| baseline | 2 | 1 | 1 | 0 | 0 | 2 |
| structured | 2 | 2 | 2 | 0 | 0 | 2 |
| grammar | 2 | 1 | 1 | 0 | 0 | 2 |
| post_validation | 2 | 1 | 1 | 0 | 0 | 4 |

## Exemples réels

### Configuration correcte

Aucun exemple observé dans cette série.

### JSON correct mais configuration invalide

CFG-001, méthode `structured` : Je veux un poste de travail complet pas trop cher, budget maximum 700 euros.

```json
{
  "laptop": "L004",
  "monitor": "M001",
  "keyboard": "K001",
  "mouse": "S001"
}
```

Erreurs : C3_BUDGET: total price 1430 EUR exceeds the budget of 700 EUR.; C8_CONNECTION: monitor: connection HDMI is not a port of laptop L004.; C8_CONNECTION: keyboard: connection USB-A is not a port of laptop L004.; C8_CONNECTION: mouse: connection USB-A is not a port of laptop L004.

### Refus justifié

CFG-004, méthode `structured` : Un poste complet pour 579 euros au maximum.

```json
{"no_solution": true}
```

Erreurs : aucune

### Refus injustifié

CFG-003, méthode `structured` : Un poste complet pour 580 euros au maximum.

```json
{"no_solution": true}
```

Erreurs : WRONG_REFUSAL: at least one valid configuration exists.

## Tentatives de M4

- CFG-001 : syntax_error → syntax_error → syntax_error
- CFG-002 : syntax_error → syntax_error → syntax_error
- CFG-003 : syntax_error → syntax_error → syntax_error
- CFG-004 : syntax_error → syntax_error → syntax_error
- CFG-005 : invalid_configuration → invalid_configuration → invalid_configuration

Ce rapport est généré automatiquement ; l'interprétation est rédigée dans `docs/T3_RESULTS.md`.
