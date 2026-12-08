# T2 — Cahier des charges du mini-DSL

## Objectif et périmètre

Transformer une recherche de produits en langage naturel en une requête
formelle, puis vérifier sa forme et mesurer sa fidélité à la demande.
T2 utilise le catalogue synthétique partagé de `data/catalog.json` et le
moteur commun. Il ne développe pas un autre client LLM.

La livraison T2 comprend le prompt, les grammaires Lark/GBNF, le parseur,
l’exécution sur catalogue, les métriques sémantiques, les cas synthétiques,
les tests et les résultats réels des quatre méthodes. Le benchmark global
JSON/DSL/Z3 et l’application Streamlit restent des travaux collectifs distincts.

## Langage requis

Une recherche commence par `FIND`, suivi d’un type de produit. Elle peut
comporter une clause `WHERE`. Sans filtre demandé, elle sélectionne tous les
produits de ce type, sans ajouter implicitement de disponibilité.

| Type | Champs numériques autorisés |
|---|---|
| `laptop` | `price`, `stock`, `ram_gb`, `storage_gb` |
| `monitor` | `price`, `stock`, `screen_inches` |
| `keyboard`, `mouse` | `price`, `stock` |

- Comparaisons : `=`, `!=`, `<`, `<=`, `>`, `>=`.
- Logique : `AND`, `OR`, avec priorité de `AND`.
- Valeurs : nombres non négatifs, point décimal facultatif, sans unité.
- Les champs inapplicables au type choisi doivent être rejetés.
- Les champs inconnus, opérateurs non pris en charge et contenus supplémentaires
  doivent être rejetés sans réparation silencieuse.
- Les filtres textuels, connexions, tris, limites et parenthèses sont hors langage.
- La grammaire de génération et le parseur indépendant doivent reconnaître la
  même syntaxe ; les restrictions de champs sont vérifiées séparément.

## Séparation des responsabilités

`build_prompt(case) -> str` décrit le langage et la demande sans utiliser
`expected`. Les mêmes règles sémantiques s’appliquent aux quatre méthodes.

`validate(output, case) -> ValidationResult` contrôle uniquement la syntaxe
et les champs applicables. Il ne consulte pas `expected` et constitue le
callback utilisé par le moteur, notamment pour les nouvelles tentatives de M4.

`evaluate(output, case)` intervient après génération. Il exécute la requête
sans `eval` ni `exec`, compare les produits et les conditions aux références,
et fournit les métriques détaillées sans modifier la validité opérationnelle.
Une mauvaise réponse sémantique ou une erreur de référence ne doit jamais
provoquer une nouvelle génération.

## Quatre méthodes à comparer

| Méthode | Exigence |
|---|---|
| M1 | Génération libre du DSL, sans contrainte de décodage. |
| M2 | Objet JSON contenant la chaîne `query` ; extraction avant validation DSL. Le schéma de l’enveloppe ne garantit pas la requête. |
| M3 | Décodage guidé par la grammaire GBNF. |
| M4 | Génération libre et validation opérationnelle, trois tentatives au maximum ; coûts cumulés sur toutes les tentatives. |

Les comparaisons utilisent le même modèle, les mêmes cas et des paramètres
comparables. Les mesures manquantes restent indisponibles, jamais inventées.
Les résultats défavorables et erreurs doivent être conservés.

## Données et évaluation attendues

Le jeu contient environ 30 cas synthétiques conformes à `TestCase` : recherches
simples, comparaisons numériques, AND/OR, budgets, RAM, stockage, écran, stock,
bornes exactes, résultats multiples ou vides, ambiguïtés et demandes hors langage.
Les IDs attendus sont vérifiés indépendamment sur le catalogue partagé.

L’évaluation distingue syntaxe, contraintes opérationnelles et qualité
sémantique. Elle conserve précision, rappel, F1, correspondance exacte des IDs,
équivalence des conditions, latence, tokens, tentatives et erreurs.
La politique de score et les conventions sur les ensembles vides sont définies
dans [DSL.md](DSL.md). Les conditions doivent être comparées pour détecter les
bons résultats obtenus par coïncidence, notamment les ensembles vides.

Les clarifications sont analysées séparément des recherches prises en charge.
Leur annotation reste réservée à l’évaluation ; la grammaire actuelle ne possède
pas de réponse de clarification. L’évaluation complémentaire distingue les cas
ayant servi au développement du prompt des autres cas du même jeu.

## Critères de vérification

Les tests doivent couvrir les requêtes sans filtre, chaque comparateur,
AND/OR et leur priorité, champs et types inconnus ou incompatibles, sorties
vides ou malformées, contenu dangereux, frontières numériques, résultats vides
ou multiples, formulations équivalentes et erreurs sémantiques malgré des IDs
corrects. Ils doivent aussi vérifier l’indépendance des nouvelles tentatives vis-à-vis des
références, les erreurs de données et les cumuls de mesure.

Les tests simulés et les expériences avec le véritable modèle sont identifiés
séparément. Les commandes et résultats réellement exécutés sont documentés.

## Livrables, intégration et organisation

- `src/tasks/dsl_task.py`, les deux grammaires et le validateur indépendant.
- `data/dsl_cases.json`, tests Python et contrôle natif facultatif des grammaires.
- Un seul script d’expériences T2, résultats bruts et synthèse expérimentale.
- [DSL.md](DSL.md) : implémentation et interfaces d’intégration.
- [T2_RESULTS.md](T2_RESULTS.md) : protocole, résultats et limites observées.
- README : installation, lancement et déclaration générale d’assistance IA.

Les contrats partagés sont ceux de `src/contracts.py`. Les évolutions communes
se coordonnent avec les responsables JSON/Z3 ; T2 n’en modifie pas les fichiers.
Le travail reste dans `groupe-constrainai`, sur `feat/llm-dsl`. Les secrets,
fichiers `.env`, environnements et poids de modèles ne sont pas publiés.
