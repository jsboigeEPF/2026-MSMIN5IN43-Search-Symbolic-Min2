# T3 — Rapport de la série `full`

Début (UTC) : 2026-12-05T23:53:41.611207+00:00. Modèle annoncé : `qwen2.5-1.5b-instruct`. Détails : `manifest.json`.

## Cas évaluables (28 par méthode)

| Métrique | baseline | structured | grammar | post_validation |
|---|---:|---:|---:|---:|
| runs | 28 | 28 | 28 | 28 |
| syntax_valid | 17 | 28 | 28 | 13 |
| syntax_rate | 0.607 | 1.000 | 1.000 | 0.464 |
| structure_valid | 17 | 28 | 28 | 13 |
| structure_rate | 0.607 | 1.000 | 1.000 | 0.464 |
| constraints_satisfied | 6 | 8 | 8 | 6 |
| constraint_rate | 0.214 | 0.286 | 0.286 | 0.214 |
| valid_configurations | 0 | 1 | 2 | 0 |
| invalid_configurations | 9 | 13 | 18 | 7 |
| correct_refusals | 6 | 7 | 6 | 6 |
| wrong_refusals | 2 | 7 | 2 | 0 |
| solver_unknown | 0 | 0 | 0 | 0 |
| evaluation_errors | 0 | 0 | 0 | 0 |
| generation_errors | 0 | 0 | 0 | 0 |
| mean_semantic_score | 0.333 | 0.455 | 0.506 | 0.333 |
| scored_runs | 28 | 28 | 28 | 28 |
| mean_engine_latency_ms | 369.031 | 370.706 | 429.943 | 1265.869 |
| mean_wall_ms | 383.668 | 401.279 | 456.140 | 1265.880 |
| prompt_tokens | 24619 | 24619 | 24619 | 65906 |
| completion_tokens | 686 | 686 | 816 | 2235 |
| total_tokens | 25305 | 25305 | 25435 | 68141 |
| attempts | 28 | 28 | 28 | 72 |
| llm_calls | 28 | 28 | 28 | 72 |
| retried_runs | 0 | 0 | 0 | 22 |
| recovered_by_retry | 0 | 0 | 0 | 0 |
| failed_after_retry | 0 | 0 | 0 | 22 |
| measurement_audit_passed | True | True | True | True |

## Contraintes violées (nombre d'exécutions)

- `baseline` : C4_STOCK : 7, C3_BUDGET : 7, C5_RAM : 4, WRONG_REFUSAL : 2
- `structured` : C3_BUDGET : 10, WRONG_REFUSAL : 7, C4_STOCK : 7, C5_RAM : 5, C8_CONNECTION : 1
- `grammar` : C3_BUDGET : 15, C4_STOCK : 8, C5_RAM : 5, WRONG_REFUSAL : 2, C8_CONNECTION : 1
- `post_validation` : C4_STOCK : 5, C3_BUDGET : 5, C5_RAM : 2

## Groupe `feasible`

| Méthode | exécutions | satisfaites | refus justifiés | refus injustifiés | erreurs d'évaluation | appels LLM |
|---|---:|---:|---:|---:|---:|---:|
| baseline | 18 | 0 | 0 | 2 | 0 | 18 |
| structured | 18 | 1 | 0 | 7 | 0 | 18 |
| grammar | 18 | 2 | 0 | 2 | 0 | 18 |
| post_validation | 18 | 0 | 0 | 0 | 0 | 54 |

## Groupe `infeasible`

| Méthode | exécutions | satisfaites | refus justifiés | refus injustifiés | erreurs d'évaluation | appels LLM |
|---|---:|---:|---:|---:|---:|---:|
| baseline | 10 | 6 | 6 | 0 | 0 | 10 |
| structured | 10 | 7 | 7 | 0 | 0 | 10 |
| grammar | 10 | 6 | 6 | 0 | 0 | 10 |
| post_validation | 10 | 6 | 6 | 0 | 0 | 18 |

## Groupe `invalid_requirements`

| Méthode | exécutions | satisfaites | refus justifiés | refus injustifiés | erreurs d'évaluation | appels LLM |
|---|---:|---:|---:|---:|---:|---:|
| baseline | 2 | 0 | 0 | 0 | 2 | 2 |
| structured | 2 | 0 | 0 | 0 | 2 | 2 |
| grammar | 2 | 0 | 0 | 0 | 2 | 2 |
| post_validation | 2 | 0 | 0 | 0 | 2 | 6 |

## Exemples réels

### Configuration correcte

CFG-008, méthode `structured` : Un poste complet, jusqu'à 2000 euros.

```json
{"laptop": "L006", "monitor": "M003", "keyboard": "K002", "mouse": "S002"}
```

Erreurs : aucune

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
- CFG-007 : syntax_error → syntax_error → syntax_error
- CFG-008 : syntax_error → syntax_error → syntax_error
- CFG-009 : invalid_configuration → invalid_configuration → invalid_configuration
- CFG-010 : invalid_configuration → invalid_configuration → invalid_configuration
- CFG-011 : invalid_configuration → invalid_configuration → invalid_configuration
- CFG-012 : invalid_configuration → invalid_configuration → invalid_configuration
- CFG-014 : wrong_refusal → syntax_error → syntax_error
- CFG-015 : wrong_refusal → syntax_error → syntax_error
- CFG-016 : syntax_error → syntax_error → syntax_error
- CFG-017 : syntax_error → syntax_error → syntax_error
- CFG-018 : syntax_error → syntax_error → syntax_error
- CFG-019 : invalid_configuration → syntax_error → syntax_error
- CFG-020 : invalid_configuration → syntax_error → syntax_error
- CFG-021 : syntax_error → syntax_error → syntax_error
- CFG-026 : invalid_configuration → invalid_configuration → invalid_configuration
- CFG-027 : syntax_error → syntax_error → syntax_error
- CFG-028 : invalid_configuration → invalid_configuration → invalid_configuration

Ce rapport est généré automatiquement ; l'interprétation est rédigée dans `docs/T3_RESULTS.md`.
