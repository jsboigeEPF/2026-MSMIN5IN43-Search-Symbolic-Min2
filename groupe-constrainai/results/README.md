# Archives expérimentales réelles

Ce répertoire conserve quinze expériences et 936 évaluations : cinq expériences
et 312 évaluations pour chacune des trois tâches. Les Smoke et Full ainsi que
les versions alternatives sont des itérations de développement, pas des
observations indépendantes. Ne supprimer, nettoyer ou écraser aucun fichier.

La comparaison principale est explicitement épinglée :

| Tâche | Série | Version |
|---|---|---|
| JSON | json_full_20261206T133044Z | V3 |
| DSL | t2_full_20261204T171906Z | V3 |
| Configuration Z3 | t3_full_20261205T235341Z | V1 |

Elle contient 360 évaluations, 344 principales et 16 cas particuliers. Le Full
T3 V3 plus récent ne remplace jamais automatiquement le Full V1 retenu.

Les formats historiques sont conservés :

- T1 : manifest, sources exactes, prompts, générations par tentative, résultats
  opérationnels, runs évalués, evaluations.json et summary.json.
- T2 : manifest, generations.jsonl avec tentatives, evaluations.json ; les séries
  ultérieures ont aussi gabarit de prompt et copie du runner. Le premier Smoke V1 n'avait
  pas ces deux copies séparées, mais conserve les prompts par tentative.
- T3 : manifest, gabarit de prompt, runner, generations.jsonl, runs.jsonl, summary.json.
  Il n'existe pas d'evaluations.json pour ces archives ; le chargeur le sait.

Les valeurs inconnues restent null. Les sorties simulées des tests ne sont pas
des mesures expérimentales et ne doivent pas être ajoutées ici.

Le chargeur commun `src.analysis` vérifie les empreintes figées, les lignes,
tentatives, audits et agrégats. Les exports d'analyse doivent aller dans un
nouveau dossier hors results/, par exemple outputs/ (ignoré par Git).

```sh
python -m src.benchmark
python -m src.benchmark --history --output outputs/benchmark_history
```

Voir [BENCHMARK.md](../docs/BENCHMARK.md) et le notebook pour les exclusions,
définitions, graphiques et recommandations. Aucun serveur LLM n'est requis.
