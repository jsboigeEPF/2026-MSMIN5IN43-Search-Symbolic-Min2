# T3 — Informations pour l'intégration

## Interfaces

```python
from src.tasks.config_task import build_prompt, load_grammar, CONFIG_SCHEMA
from src.validators.z3_validator import validate, analyze

engine.run(case, method, build_prompt(case), validate,
           json_schema=CONFIG_SCHEMA, grammar=load_grammar())
result, details = analyze(output, case)  # détails pour l'analyse des échecs
```

## Décisions validées par la responsable de l'intégration

1. Format de refus : `{"no_solution": true}`.
2. M4 : message générique du moteur commun, identique pour les trois tâches. `methods.py` et `llm.py` ne sont pas modifiés par T3.
3. Les exigences structurées restent dans `context.requirements` ; la limite est documentée dans [Z3.md](Z3.md).

## Pour le benchmark global

- Passer au moteur un cas sans `expected` (conserver `context.requirements`).
- Calculer les taux sur les cas dont `expected.feasible` n'est pas `null` ; présenter les 2 autres à part.
- Ne jamais compter comme valide une erreur de génération ou un `unknown`.
- Comparer les latences avec la durée mesurée autour de `engine.run()`.
- `src/check_config_live.py` réutilise `RecordingClient`, `audit_run`, `preflight` et `total_if_known` de `src/check_dsl_live.py`.

## État

- Prompt actif final : **V1**, restauré exactement après décision sur les cinq séries. La recommandation M3 concerne l'analyse ; le runner continue de comparer les quatre méthodes.
- Expériences terminées : Smoke/Full V1, Smoke V2, Smoke/Full V3. Aucun Full V2, aucune V4.
- Résultats et limites : [T3_RESULTS.md](T3_RESULTS.md). Sources V1/V2/V3 et empreintes des 35 fichiers expérimentaux : [prompts/t3_versions.json](prompts/t3_versions.json).
- Installation, validation et reproduction dans une copie isolée : [Z3.md](Z3.md).
- Tests finaux : voir la section de finalisation de [T3_RESULTS.md](T3_RESULTS.md) ; tests sans LLM, aucune nouvelle génération pendant la finalisation.
- Assistance IA : développement avec Claude (Anthropic), comparaison et finalisation avec Codex ; relecture humaine requise avant publication.
