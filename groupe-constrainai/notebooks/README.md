# Analyse ConstrainAI hors ligne

`benchmark_analysis.ipynb` est le notebook de soutenance commun aux trois tâches.
Il charge les quinze expériences réelles via `src.analysis`, contrôle les 936
évaluations et épingle la comparaison principale :

- T1 JSON Full V3 : `json_full_20261206T133044Z` ;
- T2 DSL Full V3 : `t2_full_20261204T171906Z` ;
- T3 Z3 Full V1 : `t3_full_20261205T235341Z`.

La vue finale contient 360 évaluations, 344 principales et 16 particulières.
Les exclusions et scores sémantiques restent propres à chaque tâche. Aucune
sélection de la dernière archive, aucune moyenne sémantique globale, aucun appel
LLM et aucune réécriture des archives.

Depuis le dossier groupe, installer `requirements.txt`, ouvrir Jupyter et exécuter
toutes les cellules. Le notebook localise le projet depuis la racine, le dossier
groupe ou notebooks/. Il exporte 15 figures PNG/SVG dans `reports/figures/`,
réutilisables dans les slides. Un noyau Python avec les dépendances est nécessaire.

```sh
python -m jupyter nbconvert --to notebook --execute \
  --ExecutePreprocessor.timeout=180 --inplace notebooks/benchmark_analysis.ipynb
```

Les tableaux JSON/CSV et preuves par tentative sont exportables indépendamment :

```sh
python -m src.benchmark --output outputs/benchmark_final
python -m src.benchmark --history --output outputs/benchmark_history
```

Choisir un nouveau dossier pour chaque export : aucun écrasement. La lecture
simple `python -m src.benchmark` ne crée pas de fichier.

Voir [BENCHMARK.md](../docs/BENCHMARK.md) pour l'API commune, les métriques,
contrôles et limites, et les rapports T1/T2/T3 pour l'historique scientifique.
