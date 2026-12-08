# T2 — Documentation technique du mini-DSL

T2 transforme une recherche en langage naturel en DSL, valide sa forme,
l’exécute sur un catalogue synthétique et évalue sa fidélité. Le langage requis
et les critères d’acceptation sont définis dans [TASK_DSL.md](TASK_DSL.md).
Les mesures réelles et le choix du prompt final sont dans
[T2_RESULTS.md](T2_RESULTS.md). Le README porte les instructions d’installation.

## Architecture et langage

```text
FIND laptop WHERE ram_gb >= 16 AND price <= 800 AND stock > 0
```

Les mots-clés sont en majuscules, les types et champs en minuscules. Les blancs
autorisés sont espace, tabulation, CR et LF. Ils sont obligatoires après les
mots-clés et avant AND/OR ; facultatifs autour des comparaisons. Les nombres
acceptent des zéros initiaux et un point décimal, sans signe ni exposant.
Les unités sont euros, Go et pouces selon le champ, mais ne figurent jamais
dans les valeurs DSL. Le stock est un compte ; la disponibilité exige
explicitement `stock > 0`. Une recherche sans filtre inclut les produits sans stock.

Le parseur Lark Earley utilise `products.lark`. Il gère les préfixes d’espaces
communs avant AND/OR en conservant les mêmes règles que `products.gbnf`, utilisée
par M3. Les grammaires ferment la liste des types, champs et opérateurs ; les
restrictions de champs par type sont vérifiées après parsing.

L’AST `Query` contient un type et une liste de groupes : OR entre les groupes,
AND dans chaque groupe. Cette représentation exprime directement la priorité
AND avant OR. L’exécution applique des opérateurs explicitement sélectionnés,
sans `eval` ni `exec`. Les fractions exactes préservent les décimales du DSL et
du catalogue. Les données sont contrôlées avant exécution : structure, IDs
uniques, types connus, nombres non négatifs et stock entier. Les données
corrompues ne produisent pas de résultat partiel silencieux.

## Interfaces

| Interface | Fonction |
|---|---|
| `build_prompt(case) -> str` | Lire uniquement `case.prompt` et construire les instructions. |
| `QUERY_SCHEMA` | Enveloppe M2 : objet avec une chaîne `query`, sans autre propriété. |
| `load_grammar() -> str` | Charger GBNF pour M3. |
| `parse_query(output) -> Query` | Reconnaître la syntaxe et construire l’AST. |
| `execute_query(query, catalog) -> list[str]` | Contrôler le catalogue et retourner les IDs sélectionnés. |
| `validate(output, case) -> ValidationResult` | Syntaxe et champs applicables, sans lire aucun champ de `case`. |
| `evaluate(output, case) -> (ValidationResult, dict)` | Évaluation de référence après génération. |

### Validité opérationnelle

`syntax_valid` décrit la reconnaissance par la grammaire. `constraints_valid`
décrit les champs applicables, ou vaut `None` si la syntaxe est invalide.
`semantic_score` reste `None` à cette étape. La propriété commune `valid`
représente cette validité opérationnelle, pas la fidélité à la demande.

Le moteur reçoit le même callback `validate` pour toutes les méthodes.
M4 peut corriger une sortie malformée ou un champ inapplicable mais doit s’arrêter
sur une requête opérationnellement valide, même sémantiquement incorrecte.
Son message correctif actuel est générique et contient la sortie précédente,
jamais les réponses attendues ni les métriques expérimentales.

M1/M4 ne font aucune extraction ou réparation de DSL. M2 extrait la chaîne
`query` du JSON avant validation. M3 reçoit GBNF. Le prompt final commun est
neutre sur l’enveloppe ; M2 conserve son instruction JSON spécifique dans
`GenerationEngine`. Aucun nettoyage automatique de préfixe ou Markdown n’est appliqué.

### Évaluation expérimentale

Le premier résultat de `evaluate` conserve la validité opérationnelle et ses
erreurs ; seul le score sémantique est enrichi quand il est calculable.
Le dictionnaire de métriques contient :

- `product_ids`, `precision`, `recall`, `f1`, `exact_match` ;
- `conditions_equivalent`, `semantic_valid` ;
- `status`, `include_in_supported_metrics`, `evaluation_errors`.

`semantic_valid` exige les IDs exacts et l’équivalence des conditions. Une
mauvaise réponse peut donc avoir `valid=True` et `semantic_valid=False`.
Une erreur de référence, catalogue ou calcul est isolée dans
`evaluation_errors`, avec score indisponible, sans modifier la validité ni
provoquer de nouvelle tentative. Les métriques déjà calculées restent disponibles.

| Statut | Interprétation |
|---|---|
| `evaluated` | Recherche prise en charge ; métriques calculées. |
| `invalid_output` | Référence vérifiée, sortie inexécutable ; score 0, récupération indisponible. |
| `unsupported` | Clarification ; exclusion des taux sur les recherches prises en charge. |
| `evaluation_error` | Données ou calcul indisponibles ; signaler séparément les valeurs manquantes. |

`include_in_supported_metrics` vaut `False` pour les clarifications, `True`
après vérification d’une référence de recherche, `None` si elle n’a pas abouti.
Les erreurs d’évaluation ne doivent pas réduire silencieusement les dénominateurs.

## Références, score et équivalence

Les cas pris en charge stockent dans `expected` une requête et ses IDs :

```json
{"query": "FIND monitor WHERE screen_inches >= 40", "product_ids": []}
```

Ces annotations sont réservées à l’évaluation. Leur cohérence avec le catalogue
est contrôlée ; les tests utilisent aussi une seconde implémentation par
prédicats directs. Le validateur ne comprend pas lui-même le langage naturel :
la qualité des annotations reste une limite du protocole.

Précision, rappel et F1 comparent les ensembles de produits. Deux ensembles
vides donnent 1 pour les trois métriques ; un seul ensemble vide donne 0.
Une sortie inexécutable donne des métriques de récupération indisponibles,
pas un ensemble vide. La correspondance exacte est conservée séparément.

```text
score = (F1 + indicatrice(conditions_equivalent)) / 2
```

Cette pondération est un choix méthodologique du projet, non une métrique
standard validée empiriquement. Elle équilibre récupération sur le catalogue
et fidélité logique. Des IDs exacts obtenus sans équivalence valent au maximum
0,5. Les composantes et la réussite stricte doivent rester visibles : le score
seul masque des distinctions, et son terme d’équivalence est discontinu.

Pour comparer les conditions, l’algorithme réunit leurs seuils et zéro par
champ, teste chaque seuil, les intervalles ouverts et la zone au-delà du dernier
seuil. Le produit cartésien couvre les combinaisons de vérité des comparaisons.
Le stock est un entier non négatif : on utilise ses voisins entiers autour
des seuils. Les autres champs sont des réels non négatifs, sans restriction
aux capacités commerciales ou aux centimes. Les fractions évitent les arrondis.

Cette méthode est exhaustive pour ce langage et ce domaine, sous son plafond
de calcul. Elle reconnaît permutations et reformulations logiques, dont
`stock > 0` équivalent à `stock >= 1`. Deux contradictions d’un même type sont
équivalentes ; une contradiction et un filtre actuellement vide mais
satisfaisable ne le sont pas. Les types doivent toujours coïncider.

## Clarifications et limites

Les annotations `expected.unsupported=True` ne servent qu’après génération.
DSL-029 demande une connexion USB-C hors langage ; DSL-030 ne précise pas ce
que signifie « pas cher ». Leur statut reste `unsupported`, que le modèle
produise une requête, du texte ou une sortie invalide. Aucun score sémantique
ni taux automatique de clarification réussie n’est calculé pour ces cas.
La grammaire n’a pas de réponse de clarification et M2 n’a pas de variante dédiée.

La sortie est limitée à 8192 caractères dans le validateur, limite distincte
de la grammaire. L’équivalence est limitée à 100000 combinaisons ; un dépassement
signale une évaluation indisponible sans nouvelle tentative. Earley et le produit cartésien
peuvent être coûteux pour de longues requêtes. Les grammaires garantissent la
forme, pas la bonne sélection des filtres, du type ou des valeurs.

## Exécution et vérification

```bash
python -m src.check_dsl_live --suite smoke
python -m src.check_dsl_live --suite full
python -m pytest -q
```

`smoke` utilise six demandes fixes. `full` exécute uniquement T2 : 28 recherches
et deux clarifications, avec les quatre méthodes. Le script conserve toutes
les tentatives dans un nouveau dossier, sans écrasement. Les groupes de
résultats distinguent les six cas de développement, les 22 complémentaires
et les clarifications ; ils ne pilotent pas la génération.

Les tests Python n’exigent aucun serveur. Les tests DSL couvrent les frontières,
la logique, les métriques, les données corrompues et les références accidentelles.
Les tests de mesure emploient des clients simulés et vérifient notamment que
l’évaluation attend la fin de toutes les générations. Les résultats réels et
les totaux de vérification sont centralisés dans [T2_RESULTS.md](T2_RESULTS.md).

Le contrôle natif facultatif des grammaires se lance, sur l’installation macOS
Homebrew utilisée, avec :

```bash
clang++ -std=c++17 tests/dsl_gbnf_check.cpp -L/opt/homebrew/lib -lllama -Wl,-rpath,/opt/homebrew/lib -o /tmp/check_dsl_gbnf
python tests/check_dsl_grammars.py /tmp/check_dsl_gbnf
```

Il ne charge pas de modèle et n’est pas collecté par pytest. Le helper dépend
d’API C++ internes de llama.cpp 1.1.0 ; chemins et signatures peuvent changer.
Ce contrôle n’est pas une dépendance obligatoire ni une preuve formelle de
l’équivalence des grammaires sur toutes les chaînes.

## Intégration au benchmark commun

Conserver le cas complet pour l’évaluation et une copie sans références pour
le moteur. Les signatures communes ne changent pas :

```python
from dataclasses import replace
from src.tasks.dsl_task import build_prompt, QUERY_SCHEMA, load_grammar
from src.validators.dsl_validator import validate, evaluate

input_case = replace(case, expected=None, context={})
result = engine.run(
    input_case, method, build_prompt(input_case), validate,
    json_schema=QUERY_SCHEMA, grammar=load_grammar(),
)
# Après génération, jamais dans la décision de retry :
evaluated_validation, metrics = evaluate(result.generation.output, case)
```

Le moteur choisit la ressource adaptée ; le client ne reçoit pas simultanément
schéma et grammaire. `result.validation` reste opérationnel. Exporter le score
et les métriques détaillées séparément, sans utiliser les références pour
retenter une génération. Une erreur de génération exclut toute réussite
sémantique, même si sa sortie partielle est analysable à titre de diagnostic.

Les tokens M4 couvrent toutes les tentatives. La latence native de M1–M3 mesure
le client HTTP ; celle de M4 couvre sa boucle. `engine_wall_ms` offre un
périmètre commun incluant validation et extraction M2, sans évaluation de
référence ni écriture de journal. Le benchmark global doit conserver ces
périmètres et les dénominateurs explicites.

T2 est techniquement raccordable aux tâches JSON/Z3 via les contrats existants.
L’intégration de leurs implémentations et le benchmark des trois tâches restent
à réaliser collectivement ; la compatibilité des signatures n’en constitue
pas une validation de bout en bout.
