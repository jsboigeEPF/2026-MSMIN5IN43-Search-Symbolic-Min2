# Tâche 3 — Génération de configurations sous contraintes symboliques

## 1. Objectif

Générer une configuration d’équipements depuis une demande en langage naturel en respectant plusieurs contraintes. Associer génération LLM et raisonnement symbolique Z3 pour étudier la validité structurelle et la nécessité d’une validation logique indépendante.

## 2. Exemple

Demande illustrative originale conservée :

> Configure a complete computer workstation with at least 16 GB of RAM, a monitor of at least 24 inches, a keyboard and a mouse, with a maximum budget of 900 euros.

Exemple de configuration valide :

    {
        "laptop": "L002",
        "monitor": "M002",
        "keyboard": "K001",
        "mouse": "S001"
    }

Les produits existent dans le catalogue partagé. Le prix total de cet exemple est 830 euros. Z3 doit vérifier la configuration indépendamment.

## 3. Fichiers à réaliser

| Fichier | Responsabilité |
|---|---|
| data/config_cases.json | Cas synthétiques de configuration. |
| src/tasks/config_task.py | Constructeur de prompt et structure de sortie. |
| src/validators/z3_validator.py | Vérification symbolique indépendante. |
| tests/test_config.py | Tests unitaires exécutables. |
| docs/TASK_Z3.md | Choix d’implémentation, contraintes et limites. |

Catalogue commun : `data/catalog.json`. Interfaces : `src/contracts.py`.

## 4. Contraintes de configuration

### C1 — Existence des produits

Chaque identifiant sélectionné doit exister dans le catalogue. Rejeter les identifiants inconnus ou inventés.

### C2 — Catégories

Chaque produit appartient à la bonne catégorie. Un moniteur ne peut pas servir d’ordinateur portable, de clavier ou de souris.

### C3 — Budget

La somme des prix est inférieure ou égale au budget maximal. Les prix proviennent du catalogue, jamais de valeurs générées par le LLM.

### C4 — Disponibilité en stock

Chaque produit sélectionné possède un stock suffisant. Dans le modèle initial, chaque sélection représente une unité ; rejeter le stock nul.

### C5 — RAM

L’ordinateur respecte la RAM minimale demandée.

### C6 — Stockage

L’ordinateur respecte le stockage minimal lorsqu’il est demandé.

### C7 — Écran

Le moniteur respecte la taille minimale lorsqu’elle est demandée.

### C8 — Compatibilité des connexions

La connexion de chaque périphérique est supportée par l’ordinateur. Le modèle initial compare les types, pas le nombre de ports physiques.

### C9 — Équipements obligatoires

Exactement un ordinateur portable, un moniteur, un clavier et une souris. Rejeter équipements absents, sélections dupliquées et champs inattendus.

## 5. Modélisation symbolique Z3

Utiliser z3-solver en Python pour les choix symboliques et les contraintes de budget, catégorie, stock, matériel et connectique. Lier les variables aux identifiants réellement générés ; vérifier cette sélection au lieu d’en chercher une autre.
Un contrôle de faisabilité distinct peut déterminer s’il existe une configuration valide ; il ne remplace jamais la vérification de la sortie originale.

- SAT : contraintes satisfiables.
- UNSAT : contraintes insatisfiables.
- UNKNOWN : le solveur n’a pas pu conclure.

Configurer un délai pour éviter une exécution indéfinie. UNKNOWN n’est jamais une configuration acceptée.

## 6. Jeu de benchmark

Créer environ 30 cas synthétiques, avec un sous-ensemble initial d’intégration : configurations faisables simples, budgets différents, exigences RAM/stockage/écran, compatibilité, ruptures de stock, budget exactement atteint, plusieurs solutions possibles, demandes infaisables, exigences absentes ou invalides.
Chaque cas suit TestCase dans `src/contracts.py`. Les annotations d’évaluation incluent les exigences et la faisabilité ; ne pas imposer une combinaison unique si plusieurs conviennent.
Les exigences publiques peuvent figurer dans le prompt ; les réponses attendues et solutions de référence restent réservées à l’évaluation.

## 7. Construction du prompt

Dans `src/tasks/config_task.py` :

    def build_prompt(case: TestCase) -> str:

Fournir exigences publiques, informations utiles du catalogue et format de sortie. Demander des identifiants existants, sans inventer de produits. Définir une réponse normalisée pour l’infaisabilité et coordonner ce format avec le moteur commun avant de finaliser schéma et grammaire. Ne pas créer de moteur LLM séparé.

## 8. Validateur indépendant

Dans `src/validators/z3_validator.py` :

    def validate(output: str, case: TestCase) -> ValidationResult:

- Analyser le JSON et vérifier sa structure, les champs absents ou inattendus.
- Vérifier l’existence des produits et charger caractéristiques/prix du catalogue.
- Encoder exigences et contraintes Z3, puis lier les variables aux choix générés.
- Contrôler la satisfaction des contraintes et la qualité indépendamment du format JSON.
- Renvoyer un ValidationResult compatible avec les contrats et des erreurs identifiant les contraintes violées.

Ne jamais modifier ou réparer silencieusement la configuration. Pour un refus, contrôler la faisabilité de la demande d’origine. Un refus est incorrect si une configuration valide existe.

## 9. Méthodes de génération

- M1 : Génération par prompt simple.
- M2 : Sorties structurées, par JSON Schema.
- M3 : Décodage guidé par grammaire explicite.
- M4 : Post-validation et nouvelles tentatives limitées.

Le moteur commun est dans `src/llm.py` et `src/methods.py`. Schéma et grammaire contraignent la structure, sans garantir budget, stock ou compatibilité. Le même validateur Z3 indépendant est utilisé pour les quatre méthodes.

Le validateur expose les violations détaillées pour l’analyse. Décision d’intégration : M4 n’envoie qu’un retour générique, identique pour les trois tâches. Les erreurs détaillées et témoins de faisabilité ne sont pas injectés dans les nouvelles tentatives. Ce choix diffère d’une réparation ciblée par contrainte et doit être explicite dans les résultats M4 ; le moteur reste inchangé.

## 10. Tests unitaires

Dans `tests/test_config.py`, couvrir : configuration valide, JSON malformé, équipement obligatoire absent, identifiant inconnu, catégorie incorrecte, budget dépassé ou exactement atteint, RAM/stockage/écran insuffisants, connexion incompatible, rupture de stock, plusieurs solutions, demande infaisable, faux refus, exigences invalides ou absentes, délai du solveur ou UNKNOWN, sortie vide.
Inclure réussites et échecs ; des simulations peuvent reproduire les défaillances du solveur.

    python -m pytest tests/test_config.py -v

Exécuter depuis le dossier groupe, documenter les résultats et corriger les échecs.

## 11. Métriques d’évaluation

Pour chaque méthode : syntaxe JSON, structure, contraintes symboliques, validité globale, qualité sémantique, latence, tokens, tentatives et types d’échec.
La qualité reflète le respect des exigences ; plusieurs configurations peuvent obtenir le même score si elles satisfont les mêmes besoins. Enregistrer via la chaîne commune, sans inventer de mesure.

## 12. Analyse des échecs

Distinguer structure valide et correction logique. Identifier les contraintes souvent violées, comparer sorties structurées, grammaire et post-validation symbolique. Mesurer l’efficacité des nouvelles tentatives, leur latence et leurs tokens. Documenter les limites de la compatibilité matérielle simplifiée.

## 13. Organisation Git historique

Branche dédiée : `feat/config-z3` (nom initialement proposé : `feature/z3-task`). Commits réguliers et descriptifs, modifications limitées au dossier groupe, relecture des contrats, coordination du catalogue/interfaces, participation aux revues et tests d’intégration. Ne pas publier secrets, fichiers d’environnement, poids, environnements virtuels ou caches.

## 14. Livrables attendus

Cas synthétiques, constructeur de prompt, modèle formel de contraintes, validateur Z3 indépendant, tests et résultats documentés, intégration des quatre méthodes, analyse des violations/échecs, choix et limites, contributions Git visibles et participation aux slides.

## 15. Références

- Notebooks du cours : 03c_Constrained_Decoding_Python.ipynb et 03_Structured_Outputs.ipynb.
- Guide Z3 : https://microsoft.github.io/z3guide/
- Dépôt Z3 : https://github.com/Z3Prover/z3
- JSON Schema : https://json-schema.org/
- pytest : https://docs.pytest.org/

## 16. Notes d’implémentation

Voir [Z3.md](Z3.md) pour l’implémentation, les tests et limites (branche historique : feat/config-z3).

## 17. Décision expérimentale finale

Le prompt actif est V1, restauré octet pour octet depuis `7e7b8d1` et vérifié contre l’empreinte du Full V1 et les demandes réellement enregistrées. V2 est une expérience Smoke négative conservée. V3 améliore syntaxe et configurations faisables mais ne produit aucun refus justifié ; elle reste une comparaison de développement, pas la référence active de la tâche mixte. Aucune tentative n’a récupéré de cas dans les expériences enregistrées. Aucun Full V2 ni V4.

Voir [T3_RESULTS.md](T3_RESULTS.md) pour les mesures et limites, [Z3.md](Z3.md) pour l’installation/reproduction isolée, [prompts/t3_versions.json](prompts/t3_versions.json) pour les sources et empreintes exactes. Ces expériences suivent l’observation des résultats précédents et ne constituent pas une évaluation indépendante. La finalisation ne comprend aucune nouvelle expérience LLM.
