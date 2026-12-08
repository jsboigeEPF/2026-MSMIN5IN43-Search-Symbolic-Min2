# T3 — Rapport de la série `smoke`

Début (UTC) : 2026-12-06T00:17:57.607105+00:00. Modèle annoncé : `qwen2.5-1.5b-instruct`. Détails : `manifest.json`.

## Cas évaluables (6 par méthode)

| Métrique | baseline | structured | grammar | post_validation |
|---|---:|---:|---:|---:|
| runs | 6 | 6 | 6 | 6 |
| syntax_valid | 0 | 6 | 6 | 0 |
| syntax_rate | 0.000 | 1.000 | 1.000 | 0.000 |
| structure_valid | 0 | 6 | 6 | 0 |
| structure_rate | 0.000 | 1.000 | 1.000 | 0.000 |
| constraints_satisfied | 0 | 0 | 0 | 0 |
| constraint_rate | 0.000 | 0.000 | 0.000 | 0.000 |
| valid_configurations | 0 | 0 | 0 | 0 |
| invalid_configurations | 0 | 6 | 6 | 0 |
| correct_refusals | 0 | 0 | 0 | 0 |
| wrong_refusals | 0 | 0 | 0 | 0 |
| solver_unknown | 0 | 0 | 0 | 0 |
| evaluation_errors | 0 | 0 | 0 | 0 |
| generation_errors | 0 | 0 | 0 | 0 |
| mean_semantic_score | 0.000 | 0.194 | 0.194 | 0.000 |
| scored_runs | 6 | 6 | 6 | 6 |
| mean_engine_latency_ms | 1016.713 | 846.548 | 746.895 | 2608.545 |
| mean_wall_ms | 1017.914 | 901.774 | 800.873 | 2608.582 |
| prompt_tokens | 5711 | 5711 | 5711 | 18009 |
| completion_tokens | 288 | 288 | 252 | 864 |
| total_tokens | 5999 | 5999 | 5963 | 18873 |
| attempts | 6 | 6 | 6 | 18 |
| llm_calls | 6 | 6 | 6 | 18 |
| retried_runs | 0 | 0 | 0 | 6 |
| recovered_by_retry | 0 | 0 | 0 | 0 |
| failed_after_retry | 0 | 0 | 0 | 6 |
| measurement_audit_passed | True | True | True | True |

## Contraintes violées (nombre d'exécutions)

- `baseline` : aucune
- `structured` : C3_BUDGET : 4, C5_RAM : 1, C8_CONNECTION : 1, C7_SCREEN : 1, C4_STOCK : 1
- `grammar` : C3_BUDGET : 4, C5_RAM : 1, C7_SCREEN : 1
- `post_validation` : aucune

## Groupe `feasible`

| Méthode | exécutions | satisfaites | refus justifiés | refus injustifiés | erreurs d'évaluation | appels LLM |
|---|---:|---:|---:|---:|---:|---:|
| baseline | 4 | 0 | 0 | 0 | 0 | 4 |
| structured | 4 | 0 | 0 | 0 | 0 | 4 |
| grammar | 4 | 0 | 0 | 0 | 0 | 4 |
| post_validation | 4 | 0 | 0 | 0 | 0 | 12 |

## Groupe `infeasible`

| Méthode | exécutions | satisfaites | refus justifiés | refus injustifiés | erreurs d'évaluation | appels LLM |
|---|---:|---:|---:|---:|---:|---:|
| baseline | 2 | 0 | 0 | 0 | 0 | 2 |
| structured | 2 | 0 | 0 | 0 | 0 | 2 |
| grammar | 2 | 0 | 0 | 0 | 0 | 2 |
| post_validation | 2 | 0 | 0 | 0 | 0 | 6 |

## Exemples réels

### Configuration correcte

Aucun exemple observé dans cette série.

### JSON correct mais configuration invalide

CFG-001, méthode `structured` : Je veux un poste de travail complet pas trop cher, budget maximum 700 euros.

```json
{
  "laptop": "L002",
  "monitor": "M002",
  "keyboard": "K002",
  "mouse": "S002"
}
```

Erreurs : C3_BUDGET: total price 870 EUR exceeds the budget of 700 EUR.

### Refus justifié

Aucun exemple observé dans cette série.

### Refus injustifié

Aucun exemple observé dans cette série.

## Tentatives de M4

- CFG-001 : syntax_error → syntax_error → syntax_error
- CFG-002 : syntax_error → syntax_error → syntax_error
- CFG-003 : syntax_error → syntax_error → syntax_error
- CFG-004 : syntax_error → syntax_error → syntax_error
- CFG-005 : syntax_error → syntax_error → syntax_error
- CFG-006 : syntax_error → syntax_error → syntax_error

Ce rapport est généré automatiquement ; l'interprétation est rédigée dans `docs/T3_RESULTS.md`.
