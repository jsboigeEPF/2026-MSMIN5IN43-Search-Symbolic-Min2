# Benchmark global hors ligne

Le benchmark charge les mesures réelles existantes ; il ne génère jamais de texte,
ne contacte pas llama.cpp et ne modifie aucune archive. Le notebook et l’interface utilisent la même API Python. Assistance IA déclarée dans le README.

## Exécution

Depuis `groupe-constrainai/`, dépendances de `requirements.txt` installées :

```sh
python -m src.benchmark
python -m src.benchmark --output outputs/benchmark_final
python -m src.benchmark --history --output outputs/benchmark_history
python -m src.benchmark --run t3_full_20261205T235341Z
```

Les sorties par défaut correspondent toujours aux décisions suivantes :

| Tâche | Version | Archive exacte | Principales | Particulières |
|---|---|---|---:|---:|
| T1 JSON | V3 | json_full_20261206T133044Z | 120 | 0 |
| T2 DSL | V3 | t2_full_20261204T171906Z | 112 | 8 |
| T3 Z3 | V1 | t3_full_20261205T235341Z | 112 | 8 |
| Total | — | Trois Full validés | 344 | 16 |

Aucune sélection chronologique, aucun repli sur une autre version si une archive
manque. `--history` charge explicitement les quinze séries : 936 évaluations,
904 principales et 32 particulières. Les agrégats restent séparés par run, tâche,
méthode et périmètre ; les 936 évaluations ne sont pas un échantillon indépendant.

Un export exige un **nouveau dossier**, sans écrasement. `outputs/` est ignoré par
Git. Les exports sous `results/` sont interdits. Un dossier d'export déjà présent
provoque un refus ; donner un nouveau nom pour répéter la commande.

## Fichiers réutilisables

- `analysis.json` : sélection finale, provenance complète, contrôles et agrégats
  des scopes `primary`, `special`, `all`, `feasible`, `infeasible`.
- `records.jsonl` : enregistrements normalisés, demande publique, exigences
  publiques T3 et `archive_record` intégral (sorties, prompts exacts, tentatives,
  résultats d'évaluation). Aucun contenu généré n'est nettoyé ou réécrit.
- `summary.csv` : agrégats plats, directement lisibles dans pandas ou Streamlit.
- `evaluations.csv` : métriques par évaluation ; les listes/dictionnaires sont
  encodés en JSON. Le record brut complet reste dans JSONL.
- `special_cases.json` : lignes exclues du périmètre principal, preuves comprises.
- `export_checksums.json` : empreintes des fichiers exportés avant ce fichier.

Les valeurs absentes sont JSON null / cellules CSV vides, jamais zéro. Les sommes
et moyennes de tokens deviennent inconnues si une consommation manque ; le
nombre connu est conservé. Les moyennes de scores et latences précisent leur
couverture ; la médiane de latence n'est publiée que si toutes les durées sont
connues. Un taux indéfini reste null.

## API commune

```python
from src.analysis import load_final, load_history, load_experiment, aggregate

experiments = load_final()                 # les trois IDs explicitement épinglés
records = [r for e in experiments for r in e.records]
summary = aggregate(records, scope='primary')
all_costs = aggregate(records, scope='all')
history = load_history()                  # quinze séries séparées
one = load_experiment('t3_full_20261205T235341Z')
raw = one.records[0]['archive_record']     # prompts et tentatives originaux
provenance = one.provenance               # manifest et empreintes des fichiers
```

`ArchiveError` signifie que les preuves ne doivent pas être utilisées. Ne pas
attraper cette erreur pour sélectionner silencieusement une autre expérience.
La consultation n'importe aucun client LLM. Les seuls appels aux validateurs sont
une analyse après génération des premiers essais M4 T1/T2 ; aucune référence ne
sert à demander de nouvelles tentatives.

## Adaptateurs et contrôles

- T1 : manifest, evaluations.json, summary.json, runs.jsonl, operational_runs.jsonl,
  générations plates et prompts. Copies des sources vérifiées par empreintes.
- T2 : manifest et evaluations.json, avec générations brutes par évaluation.
  M2 conserve son enveloppe JSON dans la tentative et la requête extraite dans
  le résultat moteur. Les exclusions sont dans `evaluation`, pas à la racine.
- T3 : manifest, runs.jsonl, summary.json et générations brutes. Évaluable,
  faisabilité, états de solveur et statuts de tentatives restent séparés.

Chaque série exige la liste complète de ses cas et les quatre méthodes, des
couples uniques, les séquences et nombres prévus, les prompts et tentatives,
la concordance des fichiers redondants et six contrôles de mesure recalculés.
Les agrégats historiques et groupes exportés sont intégralement recalculés et
comparés avec une tolérance numérique de 1e-10 relative / 1e-8 absolue.
Les JSON à clés dupliquées et constantes non finies sont refusés.

`src/analysis/archive_inventory.json` fige les empreintes des fichiers des quinze
archives au moment de l'intégration. Toute différence de fichier, même dans un
rapport, est refusée ; ce manifeste ne doit pas être régénéré pour faire passer
une archive altérée. Il assure l'intégrité, pas une authentification externe.
Les données publiques, schémas et références locaux doivent correspondre à leur empreinte dans le manifest. Les validateurs T1/T2 utilisés pour la seule analyse postérieure des nouvelles tentatives doivent également correspondre à leurs sources archivées.
Les archives ne sont jamais comparées aux prompts actifs d'autres versions.

Limite historique explicite : le premier Smoke T2 V1 ne possède ni copie séparée
du runner ni `prompt_template.txt`. Ses six demandes, prompts exacts par tentative,
paramètres, hashes de sources et mesures sont présents. Il est reconnu comme
ce format ancien précis, pas reconstruit ou présenté comme aussi complet que T1.
Les premières synthèses T2 ne publiaient pas cinq métriques désormais disponibles ;
seuls les champs réellement exportés sont vérifiés dans cette série, puis toutes
les métriques disponibles dans ses records sont calculées dans la vue commune.

## Définitions et dénominateurs

| Tâche | Principal par méthode | Succès strict | Score partiel |
|---|---|---|---|
| T1 | 30 références | Dix champs corrects, sortie opérationnelle, génération sans erreur | Accord sur dix champs ; macro-score sur champs non-null (29 cas en Full) |
| T2 | 28 recherches | IDs exacts et conditions équivalentes, sortie opérationnelle sans erreur | (F1 + équivalence)/2 ; F1 conditionnel avec n disponible |
| T3 | 28 évaluables | Configuration valide ou refus justifié, sans erreur | Fraction des exigences demandées prouvées satisfaites, pas tous les invariants |

T1 : 205 emplacements null et 95 faits fournis en Full ; les hallucinations et
faits sont analysés sur objets conformes, avec leur couverture, sans lire les
sorties invalides entre fences. `provided_erased` compte les faits remplacés par
null, `field_errors` donne les champs incorrects. Aucun score n'est crédité à une
sortie invalide. Les erreurs serveur ne sont jamais des succès.

T2 : DSL-029/030 sont des clarifications, hors recherches. `f1_n` et
`conditions_equivalent_n` indiquent la disponibilité conditionnelle.
`conditions_equivalent_all_rate` et `exact_match_all_rate` divisent les réussites
par toutes les recherches du périmètre, sans masquer les sorties non analysables.
Les valeurs individuelles inconnues restent null.

`structure_valid_all_rate` compte les structures prouvées valides sur toutes les
demandes du périmètre, y compris les sorties illisibles sans verdict de structure.
Le verdict individuel inconnu reste null ; `structure_valid_n` montre sa couverture.
`structure_valid_rate` est le taux conditionnel aux verdicts disponibles et ne
doit pas être utilisé pour le graphique principal T3.

T3 : 18 faisables / 10 infaisables ; CFG-029/030 sont des exigences invalides.
`valid_count`, `correct_refusal_count`, `wrong_refusal_count` et `unknown_count`
sont séparés. UNKNOWN reste non accepté ; son score absent n'est pas zéro.
Une configuration n'est pas tenue de correspondre à une solution Z3 unique.

Les trois scores sémantiques ne sont **jamais moyennés entre tâches**. Les trois
validités opérationnelles ont également des significations différentes ; une
comparaison doit garder les libellés de tâche et définitions.

## Coûts et nouvelles tentatives

`wall_ms` est la durée autour du moteur, validations et nouvelles tentatives M4 compris,
hors écritures et évaluation sémantique. `engine_ms` est l'agrégat du moteur ;
ne pas additionner ces deux durées. Tokens entrée/sortie/total et appels incluent
les tentatives infructueuses. Pour comparer les coûts entre tâches, utiliser
`scope='all'` : trente demandes par méthode. Les coûts des cas particuliers ne
sont pas supprimés.

- `retried` : demandes ayant plus d'un appel.
- `operational_recovery` : premier essai non opérationnel, réponse finale acceptée.
- `semantic_recovery` : premier essai non strictement correct, réponse finale
  strictement correcte selon la tâche ; analyse postérieure uniquement.
- `retry_failed` : retenté et toujours non opérationnel.

Les taux principaux n'incluent pas les cas particuliers ; les tentatives des
cas particuliers restent dans `special` et `all`. Une réparation syntaxique
peut conserver ou ajouter des hallucinations.

## Notebook et graphiques

Ouvrir `notebooks/benchmark_analysis.ipynb`, puis « Run All ». Il utilise seulement
l'API commune et exporte quinze figures PNG + SVG dans `reports/figures/`.
Les couleurs de M1 à M4 sont cohérentes. Les figures comportent dénominateurs,
unités et limites d'interprétation. Les versions sans Full restent absentes.
Les figures sont des artefacts dérivés régénérables ; elles peuvent être remplacées
par une nouvelle exécution du notebook, contrairement aux archives sources.

```sh
python -m jupyter nbconvert --to notebook --execute \
  --ExecutePreprocessor.timeout=180 --inplace notebooks/benchmark_analysis.ipynb
python -m pytest -q
```

Jupyter utilise un noyau Python disposant des dépendances du projet. Les caches
de figures sont dirigés vers outputs/ par la première cellule ; aucun serveur LLM
n'est nécessaire. L'exécution du noyau Jupyter utilise une communication locale,
ce qui est distinct d'une requête au modèle.

## Limites scientifiques

Itérations conçues après observation, jeu synthétique connu, modèle unique,
aucune répétition indépendante ni jeu externe. Latences descriptives (cache,
ordre, charge non contrôlés). M2 et M3 sont techniquement proches puisque le schéma
peut être converti en grammaire. Un objet valide ne garantit pas la fidélité.
Les recommandations T1 V3 / T2 V3 / T3 V1 restent celles déjà décidées ; aucun
nouveau prompt, nouveau score de référence ou nouvelle expérience n'a été créé.


## Correction de portabilité après retour du professeur

`load_experiment` construit les clés d’inventaire par `relative_to(folder).as_posix()` et réutilise le dictionnaire vérifié pour la provenance. Auparavant, `str(relative_path)` utilisait des antislashs sous Windows. La comparaison stricte, les fichiers attendus et les SHA-256 ne changent pas : un fichier absent, ajouté ou modifié reste refusé. Les exports JSON/JSONL sont explicitement UTF-8. Le [rapport complémentaire](../reports/CORRECTIONS_PORTABILITE.md) détaille les régressions, l’erreur secondaire du widget `benchmark_task` et les plateformes réellement testées. Aucune campagne historique n’est rejouée.
