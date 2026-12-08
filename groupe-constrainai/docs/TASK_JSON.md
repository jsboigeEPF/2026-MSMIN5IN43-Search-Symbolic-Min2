# Tâche 1 — Extraction JSON structurée

## 1. Objectif

Transformer une description d’équipement informatique en langage naturel en objet JSON valide respectant un JSON Schema prédéfini. Évaluer si la génération contrainte améliore la validité sans dégrader la qualité sémantique.

## 2. Exemple

Demande illustrative originale, conservée comme contenu de tâche :

> Create a product description for a laptop with 16 GB of RAM, a 512 GB SSD and a price of 799 euros.

La sortie attendue est un objet contenant les informations demandées, conforme à `data/product_schema.json`. Les valeurs générées doivent conserver les informations fournies.

## 3. Fichiers à réaliser

| Fichier | Responsabilité |
|---|---|
| data/product_schema.json | Définir le schéma et ses contraintes. |
| data/json_cases.json | Créer les cas synthétiques et leurs références. |
| src/tasks/json_task.py | Construire le prompt de la tâche. |
| src/validators/json_validator.py | Validation indépendante et évaluation sémantique. |
| tests/test_json.py | Tests unitaires exécutables. |
| notebooks/benchmark_analysis.ipynb | Analyse et visualisation des trois tâches. |

## 4. JSON Schema

Définir un schéma cohérent avec le catalogue partagé : champs, propriétés obligatoires, types, catégories autorisées, contraintes numériques et propriétés inattendues. Les catégories restent cohérentes avec `data/catalog.json`. Toute modification du catalogue ou des contrats communs doit être discutée avec le groupe.

## 5. Jeu de benchmark

Créer environ 30 cas synthétiques, en commençant par un sous-ensemble d’intégration. Inclure descriptions simples ou détaillées, catégories variées, informations manquantes, ambiguïtés et valeurs limites.
Chaque cas contient un identifiant unique, une demande en langage naturel et une référence compatible avec `src/contracts.py`.
Les réponses attendues ne sont jamais incluses dans le prompt. Pour les demandes ambiguës ou incomplètes, définir une politique d’évaluation explicite plutôt que laisser inventer des informations.

## 6. Construction du prompt

Dans `src/tasks/json_task.py` :

    def build_prompt(case: TestCase) -> str:

Construire le prompt propre à la tâche à partir des informations publiques du cas. Le moteur commun applique la méthode choisie ; ne pas créer un moteur LLM distinct dans ce module.

## 7. Validateur indépendant

Dans `src/validators/json_validator.py` :

    def validate(output: str, case: TestCase) -> ValidationResult:

- Analyser la sortie avec le module Python json et détecter les JSON malformés.
- Valider l’objet avec jsonschema.
- Détecter champs obligatoires absents, types incorrects et propriétés interdites.
- Vérifier les bornes numériques et catégories autorisées.
- Réserver la comparaison sémantique à une fonction `evaluate()` appelée après génération ; ne jamais exposer les références via M4.
- Renvoyer un ValidationResult compatible avec `src/contracts.py` et des erreurs utiles.

Le validateur ne répare pas silencieusement les sorties et n’utilise pas un autre LLM pour juger la validité. Un JSON syntaxiquement valide peut être faux : structure et sens sont évalués séparément.

## 8. Méthodes

- M1 : Génération par prompt simple.
- M2 : Sorties structurées, par JSON Schema.
- M3 : Décodage guidé par grammaire explicite.
- M4 : Post-validation et nouvelles tentatives limitées.

Le moteur commun est dans `src/llm.py` et `src/methods.py`. Le même validateur JSON indépendant est utilisé pour les quatre méthodes.

## 9. Tests unitaires

Implémenter des tests pytest dans `tests/test_json.py` : JSON conforme, JSON malformé, propriété obligatoire absente, mauvais type, catégorie invalide, prix négatif, propriété supplémentaire interdite, bornes, JSON valide mais sémantiquement faux et sortie vide.
Depuis `groupe-constrainai` :

    python -m pytest tests/test_json.py -v

Documenter les résultats réellement obtenus et corriger les échecs.

## 10. Analyse du benchmark

Le notebook `notebooks/benchmark_analysis.ipynb` compare les quatre méthodes sur les trois tâches : syntaxe, validité globale, contraintes applicables, qualité sémantique, latence moyenne, tokens moyens, tentatives, échecs et compromis qualité/coût.
Utiliser pandas et matplotlib pour des tableaux et graphiques lisibles. Toutes les mesures sont réelles ; aucune donnée inventée ni remplacement des valeurs absentes par zéro.

## 11. Organisation Git historique

La branche dédiée était `feat/json` (nom initialement proposé : `feature/json-task`). Prévoir des commits réguliers et descriptifs, travailler uniquement dans le dossier du groupe, relire les contrats et coordonner les interfaces partagées. Ne pas committer secrets, fichiers d’environnement, poids, environnements virtuels ou caches.

## 12. Livrables attendus

Schéma complet, cas synthétiques, constructeur de prompt fonctionnel, validateur indépendant, tests exécutables documentés, intégration des quatre méthodes, notebook comparatif, limites et échecs observés, contributions Git visibles et participation aux slides.

## 13. Références

- Notebooks du cours : 03_Structured_Outputs.ipynb et 03c_Constrained_Decoding_Python.ipynb.
- JSON Schema : https://json-schema.org/
- jsonschema : https://python-jsonschema.readthedocs.io/
- pytest : https://docs.pytest.org/

## 14. Protocole expérimental préparé

Le prompt initial V1 (`json-v3`) est archivé exactement. Le prompt V3 actif est `json-extract-v3` ; schéma, grammaire et 30 références restent inchangés.
Les six cas Smoke ont été fixés avant la première génération réelle. Le script impose les paramètres historiques T2/T3, réutilise l’enregistreur et l’audit de mesure, conserve demandes et sources exactes, et sépare l’évaluation des références de M4.
Une sortie invalide vaut zéro ; une génération en erreur ne peut réussir. Toujours présenter accord sur dix champs **et** taux de réponses entièrement correctes. Le score sur champs non-null est une métrique complémentaire moyenne par cas, avec son propre dénominateur.

Les cinq expériences réelles sont terminées : Smoke/Full V1, Smoke V2, Smoke/Full V3. Aucun Full V2. V3 reste figé comme prompt final ; la mention historique d’approbation de publication correspond à la phase de finalisation T1. V2/V3 ont été conçues après observation des résultats précédents : comparaisons de développement, non évaluation indépendante. La conversion/reconnaissance native llama.cpp est documentée séparément et n’est pas une génération.
Voir [JSON_CONTRIBUTION.md](JSON_CONTRIBUTION.md), [JSON_COMPATIBILITY.md](JSON_COMPATIBILITY.md) et [JSON_NOTEBOOK_PLAN.md](JSON_NOTEBOOK_PLAN.md).
