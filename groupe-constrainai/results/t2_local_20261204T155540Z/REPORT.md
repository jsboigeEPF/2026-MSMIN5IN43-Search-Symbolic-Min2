# Vérification réelle locale du mini-DSL T2

## Périmètre et protocole

Exécution du 04/12/2026 à 16:55:40 (Europe/Paris). Les 24 générations prévues sont présentes, sans sélection après observation ; 27 appels réels au modèle en incluant les nouvelles tentatives de M4. Aucun échauffement par génération supplémentaire.

Cette vérification porte exclusivement sur T2. Ce n’est ni le benchmark global, ni une comparaison statistique sur plusieurs répétitions. Les deux demandes nécessitant clarification ne font pas partie de cette sélection prédéfinie de six recherches prises en charge.

| Cas | Difficulté | Demande exacte |
|---|---|---|
| DSL-002 | Sans filtre | Tous les moniteurs. |
| DSL-005 | Filtre numérique | Portables à 800 euros maximum. |
| DSL-006 | Conditions AND | Portables disponibles avec au moins 16 Go de RAM et au plus 800 euros. |
| DSL-015 | Conditions OR | Portables à au plus 500 euros ou avec au moins 32 Go de RAM. |
| DSL-016 | Combinaison AND/OR | Portables à au plus 350 euros, ou avec au moins 32 Go de RAM et disponibles. |
| DSL-022 | Aucun résultat attendu | Moniteurs de 40 pouces minimum. |

## Modèle et paramètres

- Moteur existant : `GenerationEngine`, client existant : `LLMClient`.
- Modèle demandé et annoncé par le serveur : `qwen2.5-1.5b-instruct`.
- Fichier annoncé : `qwen2.5-1.5b-instruct-q4_k_m.gguf` ; build llama.cpp `b12774-171527522`.
- Température **0**, graine **42**, limite **512 tokens**, timeout **120 s**, sans modification de la configuration existante.
- M4 : trois tentatives au maximum ; M2 : `QUERY_SCHEMA` existant ; M3 : `products.gbnf` existant.
- Un seul client et des appels séquentiels au même serveur local. Les paramètres serveur non explicitement envoyés sont conservés dans le manifeste, sans modification.
- Ordre des cas fixé avant génération. Pour limiter un ordre systématique, les méthodes sont décalées d’une position entre les cas ; l’ordre réel complet figure dans les journaux. Six cas ne permettent pas un équilibrage parfait.
- Aucune réponse attendue dans les entrées de génération : `expected=None`, `context={}`. Le callback est `validate()` ; `evaluate()` ne s’exécute qu’après la fin des 24 générations.
- Le client de journalisation délègue sans changement à `LLMClient.generate` ; il ne constitue pas un autre moteur de génération.
- Les empreintes SHA-256 des sources, données et grammaires exécutées sont enregistrées dans `manifest.json`.

## Comparaison préliminaire

| Méthode | Syntaxe valide | Opérationnel valide | Sémantiquement correct | IDs exacts | Score moyen / 1 | Latence moteur moyenne (ms) | Durée commune moyenne (ms) | Tokens entrée | Tokens sortie | Total tokens | Tentatives |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| M1 — Baseline | 4/6 | 4/6 | 1/6 | 2/6 | 0.283 | 460.338 | 467.008 | 1408 | 107 | 1515 | 6 |
| M2 — Structured Outputs | 0/6 | 0/6 | 0/6 | 0/6 | 0.000 | 485.334 | 485.941 | 1504 | 168 | 1672 | 6 |
| M3 — GBNF | 6/6 | 6/6 | 1/6 | 3/6 | 0.367 | 458.006 | 462.508 | 1408 | 117 | 1525 | 6 |
| M4 — Post-validation | 5/6 | 5/6 | 1/6 | 2/6 | 0.283 | 427.744 | 427.794 | 2229 | 149 | 2378 | 9 |

Les moyennes de score portent toutes sur six générations, sorties DSL invalides comprises (score 0). Le F1 d’une sortie inexécutable est indisponible, pas remplacé par un résultat vide. Les moyennes de F1 éventuellement présentes dans le JSON portent donc sur 4, 0, 6 et 5 sorties exécutables respectivement et ne doivent pas être comparées sans ces dénominateurs.

Aucune erreur HTTP, timeout ou erreur du client n’a été remontée ; aucune erreur de référence ou de calcul sémantique n’a été observée. Neuf sorties finales sont invalides syntaxiquement. Les six réponses brutes de M2 sont des objets JSON conformes à `QUERY_SCHEMA` : le problème se situe dans leur chaîne DSL.

## Audit des mesures

Les 24 audits de cumul et de périmètre de mesure réussissent. Les compteurs enregistrés pour chaque appel sont ceux retournés par le serveur et conservés par `LLMClient`. Aucune estimation de tokens n’est substituée à une mesure absente.

- **Latence moteur M1–M3** : durée mesurée par `LLMClient.generate`, incluant HTTP et traitement de la réponse ; elle exclut la validation opérationnelle et, pour M2, l’extraction JSON effectuée ensuite par le moteur.
- **Latence moteur M4** : boucle entière, y compris toutes les générations, validations opérationnelles et préparation des corrections.
- **Durée commune `engine_wall_ms`** : chronométrage autour de `GenerationEngine.run`, avec validation opérationnelle et extraction M2 pour toutes les méthodes ; sans évaluation de référence ni écriture des journaux.
- **Somme des latences client** : addition des durées des appels réellement effectués. La différence avec la latence moteur de M4 mesure notamment les validations et la gestion de sa boucle.
- Les compteurs M4 cumulent les tokens d’entrée et de sortie de toutes les tentatives, y compris les échecs. Les prompts correctifs sont inclus dans les tokens d’entrée.
- Le coût en tokens de M2 comprend la consigne JSON ajoutée par le moteur et le JSON de sortie ; celui de M1/M3 correspond aux requêtes DSL directes.

| Cas M4 | Tentatives | Entrée cumulée | Sortie cumulée | Total | Somme client (ms) | Boucle moteur (ms) | Surcoût boucle (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|
| DSL-002 | 1 | 226 | 18 | 244 | 311.537 | 314.983 | 3.446 |
| DSL-005 | 3 | 761 | 36 | 797 | 638.456 | 643.893 | 5.437 |
| DSL-006 | 1 | 240 | 18 | 258 | 283.754 | 288.187 | 4.433 |
| DSL-015 | 2 | 529 | 43 | 572 | 760.377 | 765.876 | 5.499 |
| DSL-016 | 1 | 243 | 23 | 266 | 379.230 | 386.508 | 7.278 |
| DSL-022 | 1 | 230 | 11 | 241 | 160.096 | 167.016 | 6.920 |

M4 est ici plus rapide en moyenne malgré davantage d’appels : ce petit essai ne démontre aucun avantage de vitesse. Aucun contrôle du cache de préfixes, des requêtes externes au serveur ou de la charge matérielle n’a été réalisé. L’absence d’échauffement et l’ordre des appels peuvent influencer les durées ; leurs contributions ne sont pas mesurées. Aucun réglage de cache ou de serveur n’a été changé.

## Erreurs réellement observées

1. **Filtres inventés** : pour « Tous les moniteurs », M1, M3 et M4 ajoutent une taille comprise entre 19 et 23 pouces ; ils ne retournent que M001 au lieu des quatre moniteurs.
2. **Borne de prix mal traduite** : « 800 euros maximum » devient une égalité. M1 et M4 ajoutent aussi `€`, interdit par le langage. M4 oscille entre `= 800€` et `>= 800€` et reste invalide après trois tentatives. M3 garantit une forme valide mais produit `price = 800.0 AND stock > 0`, avec un filtre de stock non demandé et aucun résultat.
3. **Condition omise** : pour DSL-006, M1, M3 et M4 oublient `stock > 0`. Les produits L002 et L006 restent les bons sur le catalogue actuel (F1 = 1), mais les conditions ne sont pas équivalentes (score = 0,5). Aucun retry sémantique ne corrige artificiellement cette omission.
4. **Logique OR dégradée** : M1 utilise des parenthèses interdites pour DSL-015. M4 retire ensuite les parenthèses mais remplace le OR par AND : la syntaxe devient valide, le sens reste faux. M3 trouve les bons IDs au moyen de conditions supplémentaires injustifiées, détectées par l’équivalence logique (score = 0,5).
5. **Combinaison AND/OR mal traduite** : pour DSL-016, M1, M3 et M4 génèrent uniquement des AND et renvoient un ensemble vide au lieu de L003, L004 et L005.
6. **JSON valide, DSL invalide** : les six sorties M2 respectent le schéma de l’enveloppe mais omettent `FIND`, parfois aussi `WHERE`, ou emploient des unités et une syntaxe non prises en charge. La cause exacte n’est pas établie. Le prompt commun demande une requête seule puis le moteur ajoute la consigne JSON ; ce format mérite une analyse distincte, sans attribuer à cette coexistence une causalité démontrée.
7. **Réussite commune observée** : DSL-022 (« Moniteurs de 40 pouces minimum ») est correctement traduit par M1, M3 et M4, avec des résultats vides et une équivalence logique vraie. Il ne s’agit pas d’un résultat vide accidentel.

## Détail des 24 générations

Les sorties ci-dessous sont celles du modèle, sans réparation. Pour M2, la première sortie est la chaîne extraite par le moteur ; l’enveloppe JSON brute est également reproduite. Les produits et métriques portent sur la sortie finale, et les mesures de M4 cumulent toutes les tentatives.

`N/D` signifie indisponible. Une sortie invalide n’est pas interprétée comme une requête retournant zéro produit. La réussite sémantique exige les IDs exacts et l’équivalence logique. Le score est `(F1 + équivalence) / 2`, choix méthodologique décrit dans `docs/DSL.md`.

### DSL-002 — Tous les moniteurs.

#### M1 — Baseline — appel #1

Sortie finale du moteur :

```text
FIND monitor WHERE screen_inches >= 19 AND screen_inches <= 23
```

| Mesure | Valeur |
|---|---|
| Validité syntaxique | oui |
| Contraintes opérationnelles | oui |
| Validité opérationnelle | oui |
| Produits trouvés | M001 |
| Réussite sémantique stricte | non |
| Score sémantique | 0.200 |
| Précision / rappel / F1 | 1.000 / 0.250 / 0.400 |
| IDs exactement attendus | non |
| Conditions logiquement équivalentes | non |
| Latence moteur (ms) | 1340.369 |
| Durée commune (ms) | 1364.639 |
| Tokens d’entrée / sortie / total | 226 / 18 / 244 |
| Nombre de tentatives | 1 |
| Erreur de génération | aucune |
| Erreurs opérationnelles | aucune |
| Erreurs d’évaluation | aucune |
| Statut d’évaluation | evaluated |

#### M2 — Structured Outputs — appel #2

Sortie finale du moteur :

```text
monitor WHERE screen_inches >= 20 AND screen_inches <= 30
```

| Mesure | Valeur |
|---|---|
| Validité syntaxique | non |
| Contraintes opérationnelles | N/D |
| Validité opérationnelle | non |
| Produits trouvés | N/D |
| Réussite sémantique stricte | non |
| Score sémantique | 0.000 |
| Précision / rappel / F1 | N/D / N/D / N/D |
| IDs exactement attendus | N/D |
| Conditions logiquement équivalentes | N/D |
| Latence moteur (ms) | 459.955 |
| Durée commune (ms) | 460.865 |
| Tokens d’entrée / sortie / total | 242 / 28 / 270 |
| Nombre de tentatives | 1 |
| Erreur de génération | aucune |
| Erreurs opérationnelles | Invalid DSL syntax or output size. |
| Erreurs d’évaluation | aucune |
| Statut d’évaluation | invalid_output |

Tentative 1 — sortie brute réelle :

```text
{
  "query": "monitor WHERE screen_inches >= 20 AND screen_inches <= 30"
}
```

Entrée : 242 tokens ; sortie : 28 tokens ; latence client : 459.955 ms ; erreur de génération : aucune.

#### M3 — GBNF — appel #3

Sortie finale du moteur :

```text
FIND monitor WHERE screen_inches >= 19 AND screen_inches <= 23
```

| Mesure | Valeur |
|---|---|
| Validité syntaxique | oui |
| Contraintes opérationnelles | oui |
| Validité opérationnelle | oui |
| Produits trouvés | M001 |
| Réussite sémantique stricte | non |
| Score sémantique | 0.200 |
| Précision / rappel / F1 | 1.000 / 0.250 / 0.400 |
| IDs exactement attendus | non |
| Conditions logiquement équivalentes | non |
| Latence moteur (ms) | 860.048 |
| Durée commune (ms) | 865.613 |
| Tokens d’entrée / sortie / total | 226 / 18 / 244 |
| Nombre de tentatives | 1 |
| Erreur de génération | aucune |
| Erreurs opérationnelles | aucune |
| Erreurs d’évaluation | aucune |
| Statut d’évaluation | evaluated |

#### M4 — Post-validation — appel #4

Sortie finale du moteur :

```text
FIND monitor WHERE screen_inches >= 19 AND screen_inches <= 23
```

| Mesure | Valeur |
|---|---|
| Validité syntaxique | oui |
| Contraintes opérationnelles | oui |
| Validité opérationnelle | oui |
| Produits trouvés | M001 |
| Réussite sémantique stricte | non |
| Score sémantique | 0.200 |
| Précision / rappel / F1 | 1.000 / 0.250 / 0.400 |
| IDs exactement attendus | non |
| Conditions logiquement équivalentes | non |
| Latence moteur (ms) | 314.983 |
| Durée commune (ms) | 315.075 |
| Tokens d’entrée / sortie / total | 226 / 18 / 244 |
| Nombre de tentatives | 1 |
| Erreur de génération | aucune |
| Erreurs opérationnelles | aucune |
| Erreurs d’évaluation | aucune |
| Statut d’évaluation | evaluated |

### DSL-005 — Portables à 800 euros maximum.

#### M1 — Baseline — appel #8

Sortie finale du moteur :

```text
FIND laptop WHERE price = 800€
```

| Mesure | Valeur |
|---|---|
| Validité syntaxique | non |
| Contraintes opérationnelles | N/D |
| Validité opérationnelle | non |
| Produits trouvés | N/D |
| Réussite sémantique stricte | non |
| Score sémantique | 0.000 |
| Précision / rappel / F1 | N/D / N/D / N/D |
| IDs exactement attendus | N/D |
| Conditions logiquement équivalentes | N/D |
| Latence moteur (ms) | 185.574 |
| Durée commune (ms) | 187.485 |
| Tokens d’entrée / sortie / total | 229 / 12 / 241 |
| Nombre de tentatives | 1 |
| Erreur de génération | aucune |
| Erreurs opérationnelles | Invalid DSL syntax or output size. |
| Erreurs d’évaluation | aucune |
| Statut d’évaluation | invalid_output |

#### M2 — Structured Outputs — appel #5

Sortie finale du moteur :

```text
laptop price:800 AND stock:available
```

| Mesure | Valeur |
|---|---|
| Validité syntaxique | non |
| Contraintes opérationnelles | N/D |
| Validité opérationnelle | non |
| Produits trouvés | N/D |
| Réussite sémantique stricte | non |
| Score sémantique | 0.000 |
| Précision / rappel / F1 | N/D / N/D / N/D |
| IDs exactement attendus | N/D |
| Conditions logiquement équivalentes | N/D |
| Latence moteur (ms) | 408.605 |
| Durée commune (ms) | 409.087 |
| Tokens d’entrée / sortie / total | 245 / 24 / 269 |
| Nombre de tentatives | 1 |
| Erreur de génération | aucune |
| Erreurs opérationnelles | Invalid DSL syntax or output size. |
| Erreurs d’évaluation | aucune |
| Statut d’évaluation | invalid_output |

Tentative 1 — sortie brute réelle :

```text
{
  "query": "laptop price:800 AND stock:available"
}
```

Entrée : 245 tokens ; sortie : 24 tokens ; latence client : 408.605 ms ; erreur de génération : aucune.

#### M3 — GBNF — appel #6

Sortie finale du moteur :

```text
FIND laptop WHERE price = 800.0 AND stock > 0
```

| Mesure | Valeur |
|---|---|
| Validité syntaxique | oui |
| Contraintes opérationnelles | oui |
| Validité opérationnelle | oui |
| Produits trouvés | aucun ([]) |
| Réussite sémantique stricte | non |
| Score sémantique | 0.000 |
| Précision / rappel / F1 | 0.000 / 0.000 / 0.000 |
| IDs exactement attendus | non |
| Conditions logiquement équivalentes | non |
| Latence moteur (ms) | 312.626 |
| Durée commune (ms) | 316.258 |
| Tokens d’entrée / sortie / total | 229 / 18 / 247 |
| Nombre de tentatives | 1 |
| Erreur de génération | aucune |
| Erreurs opérationnelles | aucune |
| Erreurs d’évaluation | aucune |
| Statut d’évaluation | evaluated |

#### M4 — Post-validation — appel #7

Sortie finale du moteur :

```text
FIND laptop WHERE price = 800€
```

| Mesure | Valeur |
|---|---|
| Validité syntaxique | non |
| Contraintes opérationnelles | N/D |
| Validité opérationnelle | non |
| Produits trouvés | N/D |
| Réussite sémantique stricte | non |
| Score sémantique | 0.000 |
| Précision / rappel / F1 | N/D / N/D / N/D |
| IDs exactement attendus | N/D |
| Conditions logiquement équivalentes | N/D |
| Latence moteur (ms) | 643.893 |
| Durée commune (ms) | 643.925 |
| Tokens d’entrée / sortie / total | 761 / 36 / 797 |
| Nombre de tentatives | 3 |
| Erreur de génération | aucune |
| Erreurs opérationnelles | Invalid DSL syntax or output size. |
| Erreurs d’évaluation | aucune |
| Statut d’évaluation | invalid_output |

Tentative 1 — sortie brute réelle :

```text
FIND laptop WHERE price = 800€
```

Entrée : 229 tokens ; sortie : 12 tokens ; latence client : 180.789 ms ; erreur de génération : aucune.

Tentative 2 — sortie brute réelle :

```text
FIND laptop WHERE price >= 800€
```

Entrée : 266 tokens ; sortie : 12 tokens ; latence client : 244.762 ms ; erreur de génération : aucune.

Tentative 3 — sortie brute réelle :

```text
FIND laptop WHERE price = 800€
```

Entrée : 266 tokens ; sortie : 12 tokens ; latence client : 212.905 ms ; erreur de génération : aucune.

### DSL-006 — Portables disponibles avec au moins 16 Go de RAM et au plus 800 euros.

#### M1 — Baseline — appel #11

Sortie finale du moteur :

```text
FIND laptop WHERE ram_gb >= 16 AND price <= 800
```

| Mesure | Valeur |
|---|---|
| Validité syntaxique | oui |
| Contraintes opérationnelles | oui |
| Validité opérationnelle | oui |
| Produits trouvés | L002, L006 |
| Réussite sémantique stricte | non |
| Score sémantique | 0.500 |
| Précision / rappel / F1 | 1.000 / 1.000 / 1.000 |
| IDs exactement attendus | oui |
| Conditions logiquement équivalentes | non |
| Latence moteur (ms) | 304.355 |
| Durée commune (ms) | 307.344 |
| Tokens d’entrée / sortie / total | 240 / 18 / 258 |
| Nombre de tentatives | 1 |
| Erreur de génération | aucune |
| Erreurs opérationnelles | aucune |
| Erreurs d’évaluation | aucune |
| Statut d’évaluation | evaluated |

#### M2 — Structured Outputs — appel #12

Sortie finale du moteur :

```text
laptop stock > 0 AND ram_gb >= 16 AND price <= 800
```

| Mesure | Valeur |
|---|---|
| Validité syntaxique | non |
| Contraintes opérationnelles | N/D |
| Validité opérationnelle | non |
| Produits trouvés | N/D |
| Réussite sémantique stricte | non |
| Score sémantique | 0.000 |
| Précision / rappel / F1 | N/D / N/D / N/D |
| IDs exactement attendus | N/D |
| Conditions logiquement équivalentes | N/D |
| Latence moteur (ms) | 560.876 |
| Durée commune (ms) | 561.306 |
| Tokens d’entrée / sortie / total | 256 / 33 / 289 |
| Nombre de tentatives | 1 |
| Erreur de génération | aucune |
| Erreurs opérationnelles | Invalid DSL syntax or output size. |
| Erreurs d’évaluation | aucune |
| Statut d’évaluation | invalid_output |

Tentative 1 — sortie brute réelle :

```text
{
  "query": "laptop stock > 0 AND ram_gb >= 16 AND price <= 800"
}
```

Entrée : 256 tokens ; sortie : 33 tokens ; latence client : 560.876 ms ; erreur de génération : aucune.

#### M3 — GBNF — appel #9

Sortie finale du moteur :

```text
FIND laptop WHERE ram_gb >= 16 AND price <= 800
```

| Mesure | Valeur |
|---|---|
| Validité syntaxique | oui |
| Contraintes opérationnelles | oui |
| Validité opérationnelle | oui |
| Produits trouvés | L002, L006 |
| Réussite sémantique stricte | non |
| Score sémantique | 0.500 |
| Précision / rappel / F1 | 1.000 / 1.000 / 1.000 |
| IDs exactement attendus | oui |
| Conditions logiquement équivalentes | non |
| Latence moteur (ms) | 515.899 |
| Durée commune (ms) | 521.440 |
| Tokens d’entrée / sortie / total | 240 / 18 / 258 |
| Nombre de tentatives | 1 |
| Erreur de génération | aucune |
| Erreurs opérationnelles | aucune |
| Erreurs d’évaluation | aucune |
| Statut d’évaluation | evaluated |

#### M4 — Post-validation — appel #10

Sortie finale du moteur :

```text
FIND laptop WHERE ram_gb >= 16 AND price <= 800
```

| Mesure | Valeur |
|---|---|
| Validité syntaxique | oui |
| Contraintes opérationnelles | oui |
| Validité opérationnelle | oui |
| Produits trouvés | L002, L006 |
| Réussite sémantique stricte | non |
| Score sémantique | 0.500 |
| Précision / rappel / F1 | 1.000 / 1.000 / 1.000 |
| IDs exactement attendus | oui |
| Conditions logiquement équivalentes | non |
| Latence moteur (ms) | 288.187 |
| Durée commune (ms) | 288.239 |
| Tokens d’entrée / sortie / total | 240 / 18 / 258 |
| Nombre de tentatives | 1 |
| Erreur de génération | aucune |
| Erreurs opérationnelles | aucune |
| Erreurs d’évaluation | aucune |
| Statut d’évaluation | evaluated |

### DSL-015 — Portables à au plus 500 euros ou avec au moins 32 Go de RAM.

#### M1 — Baseline — appel #14

Sortie finale du moteur :

```text
FIND laptop WHERE price <= 500 AND (price != 0 OR ram_gb >= 32)
```

| Mesure | Valeur |
|---|---|
| Validité syntaxique | non |
| Contraintes opérationnelles | N/D |
| Validité opérationnelle | non |
| Produits trouvés | N/D |
| Réussite sémantique stricte | non |
| Score sémantique | 0.000 |
| Précision / rappel / F1 | N/D / N/D / N/D |
| IDs exactement attendus | N/D |
| Conditions logiquement équivalentes | N/D |
| Latence moteur (ms) | 410.055 |
| Durée commune (ms) | 411.845 |
| Tokens d’entrée / sortie / total | 240 / 25 / 265 |
| Nombre de tentatives | 1 |
| Erreur de génération | aucune |
| Erreurs opérationnelles | Invalid DSL syntax or output size. |
| Erreurs d’évaluation | aucune |
| Statut d’évaluation | invalid_output |

#### M2 — Structured Outputs — appel #15

Sortie finale du moteur :

```text
laptop price <= 500 OR ram_gb >= 32
```

| Mesure | Valeur |
|---|---|
| Validité syntaxique | non |
| Contraintes opérationnelles | N/D |
| Validité opérationnelle | non |
| Produits trouvés | N/D |
| Réussite sémantique stricte | non |
| Score sémantique | 0.000 |
| Précision / rappel / F1 | N/D / N/D / N/D |
| IDs exactement attendus | N/D |
| Conditions logiquement équivalentes | N/D |
| Latence moteur (ms) | 522.547 |
| Durée commune (ms) | 523.085 |
| Tokens d’entrée / sortie / total | 256 / 28 / 284 |
| Nombre de tentatives | 1 |
| Erreur de génération | aucune |
| Erreurs opérationnelles | Invalid DSL syntax or output size. |
| Erreurs d’évaluation | aucune |
| Statut d’évaluation | invalid_output |

Tentative 1 — sortie brute réelle :

```text
{
  "query": "laptop price <= 500 OR ram_gb >= 32"
}
```

Entrée : 256 tokens ; sortie : 28 tokens ; latence client : 522.547 ms ; erreur de génération : aucune.

#### M3 — GBNF — appel #16

Sortie finale du moteur :

```text
FIND laptop WHERE price <= 500 AND price >= 32 OR price != 0 AND ram_gb >= 32
```

| Mesure | Valeur |
|---|---|
| Validité syntaxique | oui |
| Contraintes opérationnelles | oui |
| Validité opérationnelle | oui |
| Produits trouvés | L001, L003, L004, L005 |
| Réussite sémantique stricte | non |
| Score sémantique | 0.500 |
| Précision / rappel / F1 | 1.000 / 1.000 / 1.000 |
| IDs exactement attendus | oui |
| Conditions logiquement équivalentes | non |
| Latence moteur (ms) | 513.578 |
| Durée commune (ms) | 519.168 |
| Tokens d’entrée / sortie / total | 240 / 29 / 269 |
| Nombre de tentatives | 1 |
| Erreur de génération | aucune |
| Erreurs opérationnelles | aucune |
| Erreurs d’évaluation | aucune |
| Statut d’évaluation | evaluated |

#### M4 — Post-validation — appel #13

Sortie finale du moteur :

```text
FIND laptop WHERE price <= 500 AND ram_gb >= 32
```

| Mesure | Valeur |
|---|---|
| Validité syntaxique | oui |
| Contraintes opérationnelles | oui |
| Validité opérationnelle | oui |
| Produits trouvés | aucun ([]) |
| Réussite sémantique stricte | non |
| Score sémantique | 0.000 |
| Précision / rappel / F1 | 0.000 / 0.000 / 0.000 |
| IDs exactement attendus | non |
| Conditions logiquement équivalentes | non |
| Latence moteur (ms) | 765.876 |
| Durée commune (ms) | 765.907 |
| Tokens d’entrée / sortie / total | 529 / 43 / 572 |
| Nombre de tentatives | 2 |
| Erreur de génération | aucune |
| Erreurs opérationnelles | aucune |
| Erreurs d’évaluation | aucune |
| Statut d’évaluation | evaluated |

Tentative 1 — sortie brute réelle :

```text
FIND laptop WHERE price <= 500 AND (price != 0 OR ram_gb >= 32)
```

Entrée : 240 tokens ; sortie : 25 tokens ; latence client : 403.572 ms ; erreur de génération : aucune.

Tentative 2 — sortie brute réelle :

```text
FIND laptop WHERE price <= 500 AND ram_gb >= 32
```

Entrée : 289 tokens ; sortie : 18 tokens ; latence client : 356.805 ms ; erreur de génération : aucune.

### DSL-016 — Portables à au plus 350 euros, ou avec au moins 32 Go de RAM et disponibles.

#### M1 — Baseline — appel #17

Sortie finale du moteur :

```text
FIND laptop WHERE price <= 350 AND ram_gb >= 32 AND stock > 0
```

| Mesure | Valeur |
|---|---|
| Validité syntaxique | oui |
| Contraintes opérationnelles | oui |
| Validité opérationnelle | oui |
| Produits trouvés | aucun ([]) |
| Réussite sémantique stricte | non |
| Score sémantique | 0.000 |
| Précision / rappel / F1 | 0.000 / 0.000 / 0.000 |
| IDs exactement attendus | non |
| Conditions logiquement équivalentes | non |
| Latence moteur (ms) | 359.791 |
| Durée commune (ms) | 366.653 |
| Tokens d’entrée / sortie / total | 243 / 23 / 266 |
| Nombre de tentatives | 1 |
| Erreur de génération | aucune |
| Erreurs opérationnelles | aucune |
| Erreurs d’évaluation | aucune |
| Statut d’évaluation | evaluated |

#### M2 — Structured Outputs — appel #18

Sortie finale du moteur :

```text
laptop price <= 350 EUR AND ram_gb >= 32 GB AND stock > 0
```

| Mesure | Valeur |
|---|---|
| Validité syntaxique | non |
| Contraintes opérationnelles | N/D |
| Validité opérationnelle | non |
| Produits trouvés | N/D |
| Réussite sémantique stricte | non |
| Score sémantique | 0.000 |
| Précision / rappel / F1 | N/D / N/D / N/D |
| IDs exactement attendus | N/D |
| Conditions logiquement équivalentes | N/D |
| Latence moteur (ms) | 545.867 |
| Durée commune (ms) | 546.242 |
| Tokens d’entrée / sortie / total | 259 / 35 / 294 |
| Nombre de tentatives | 1 |
| Erreur de génération | aucune |
| Erreurs opérationnelles | Invalid DSL syntax or output size. |
| Erreurs d’évaluation | aucune |
| Statut d’évaluation | invalid_output |

Tentative 1 — sortie brute réelle :

```text
{
  "query": "laptop price <= 350 EUR AND ram_gb >= 32 GB AND stock > 0"
}
```

Entrée : 259 tokens ; sortie : 35 tokens ; latence client : 545.867 ms ; erreur de génération : aucune.

#### M3 — GBNF — appel #19

Sortie finale du moteur :

```text
FIND laptop WHERE price <= 350 AND ram_gb >= 32 AND stock > 0
```

| Mesure | Valeur |
|---|---|
| Validité syntaxique | oui |
| Contraintes opérationnelles | oui |
| Validité opérationnelle | oui |
| Produits trouvés | aucun ([]) |
| Réussite sémantique stricte | non |
| Score sémantique | 0.000 |
| Précision / rappel / F1 | 0.000 / 0.000 / 0.000 |
| IDs exactement attendus | non |
| Conditions logiquement équivalentes | non |
| Latence moteur (ms) | 374.553 |
| Durée commune (ms) | 378.731 |
| Tokens d’entrée / sortie / total | 243 / 23 / 266 |
| Nombre de tentatives | 1 |
| Erreur de génération | aucune |
| Erreurs opérationnelles | aucune |
| Erreurs d’évaluation | aucune |
| Statut d’évaluation | evaluated |

#### M4 — Post-validation — appel #20

Sortie finale du moteur :

```text
FIND laptop WHERE price <= 350 AND ram_gb >= 32 AND stock > 0
```

| Mesure | Valeur |
|---|---|
| Validité syntaxique | oui |
| Contraintes opérationnelles | oui |
| Validité opérationnelle | oui |
| Produits trouvés | aucun ([]) |
| Réussite sémantique stricte | non |
| Score sémantique | 0.000 |
| Précision / rappel / F1 | 0.000 / 0.000 / 0.000 |
| IDs exactement attendus | non |
| Conditions logiquement équivalentes | non |
| Latence moteur (ms) | 386.508 |
| Durée commune (ms) | 386.564 |
| Tokens d’entrée / sortie / total | 243 / 23 / 266 |
| Nombre de tentatives | 1 |
| Erreur de génération | aucune |
| Erreurs opérationnelles | aucune |
| Erreurs d’évaluation | aucune |
| Statut d’évaluation | evaluated |

### DSL-022 — Moniteurs de 40 pouces minimum.

#### M1 — Baseline — appel #24

Sortie finale du moteur :

```text
FIND monitor WHERE screen_inches >= 40
```

| Mesure | Valeur |
|---|---|
| Validité syntaxique | oui |
| Contraintes opérationnelles | oui |
| Validité opérationnelle | oui |
| Produits trouvés | aucun ([]) |
| Réussite sémantique stricte | oui |
| Score sémantique | 1.000 |
| Précision / rappel / F1 | 1.000 / 1.000 / 1.000 |
| IDs exactement attendus | oui |
| Conditions logiquement équivalentes | oui |
| Latence moteur (ms) | 161.885 |
| Durée commune (ms) | 164.084 |
| Tokens d’entrée / sortie / total | 230 / 11 / 241 |
| Nombre de tentatives | 1 |
| Erreur de génération | aucune |
| Erreurs opérationnelles | aucune |
| Erreurs d’évaluation | aucune |
| Statut d’évaluation | evaluated |

#### M2 — Structured Outputs — appel #21

Sortie finale du moteur :

```text
monitor screen_inches >= 40
```

| Mesure | Valeur |
|---|---|
| Validité syntaxique | non |
| Contraintes opérationnelles | N/D |
| Validité opérationnelle | non |
| Produits trouvés | N/D |
| Réussite sémantique stricte | non |
| Score sémantique | 0.000 |
| Précision / rappel / F1 | N/D / N/D / N/D |
| IDs exactement attendus | N/D |
| Conditions logiquement équivalentes | N/D |
| Latence moteur (ms) | 414.156 |
| Durée commune (ms) | 415.060 |
| Tokens d’entrée / sortie / total | 246 / 20 / 266 |
| Nombre de tentatives | 1 |
| Erreur de génération | aucune |
| Erreurs opérationnelles | Invalid DSL syntax or output size. |
| Erreurs d’évaluation | aucune |
| Statut d’évaluation | invalid_output |

Tentative 1 — sortie brute réelle :

```text
{
  "query": "monitor screen_inches >= 40"
}
```

Entrée : 246 tokens ; sortie : 20 tokens ; latence client : 414.156 ms ; erreur de génération : aucune.

#### M3 — GBNF — appel #22

Sortie finale du moteur :

```text
FIND monitor WHERE screen_inches >= 40
```

| Mesure | Valeur |
|---|---|
| Validité syntaxique | oui |
| Contraintes opérationnelles | oui |
| Validité opérationnelle | oui |
| Produits trouvés | aucun ([]) |
| Réussite sémantique stricte | oui |
| Score sémantique | 1.000 |
| Précision / rappel / F1 | 1.000 / 1.000 / 1.000 |
| IDs exactement attendus | oui |
| Conditions logiquement équivalentes | oui |
| Latence moteur (ms) | 171.333 |
| Durée commune (ms) | 173.839 |
| Tokens d’entrée / sortie / total | 230 / 11 / 241 |
| Nombre de tentatives | 1 |
| Erreur de génération | aucune |
| Erreurs opérationnelles | aucune |
| Erreurs d’évaluation | aucune |
| Statut d’évaluation | evaluated |

#### M4 — Post-validation — appel #23

Sortie finale du moteur :

```text
FIND monitor WHERE screen_inches >= 40
```

| Mesure | Valeur |
|---|---|
| Validité syntaxique | oui |
| Contraintes opérationnelles | oui |
| Validité opérationnelle | oui |
| Produits trouvés | aucun ([]) |
| Réussite sémantique stricte | oui |
| Score sémantique | 1.000 |
| Précision / rappel / F1 | 1.000 / 1.000 / 1.000 |
| IDs exactement attendus | oui |
| Conditions logiquement équivalentes | oui |
| Latence moteur (ms) | 167.016 |
| Durée commune (ms) | 167.051 |
| Tokens d’entrée / sortie / total | 230 / 11 / 241 |
| Nombre de tentatives | 1 |
| Erreur de génération | aucune |
| Erreurs opérationnelles | aucune |
| Erreurs d’évaluation | aucune |
| Statut d’évaluation | evaluated |

## Reproduction et fichiers

Depuis `groupe-constrainai`, avec le serveur local déjà démarré et l’environnement virtuel activé :

```bash
python -m src.check_dsl_live
python -m pytest tests/test_dsl.py -v
python -m pytest tests/test_dsl_live.py -v
python -m pytest -q
git diff --check
git status --short
```

Le script crée un nouveau dossier horodaté sous `results/`. Il refuse d’écraser un dossier existant et vérifie que le serveur local annonce le modèle demandé. Il ne modifie pas le serveur, le prompt partagé ni les paramètres de génération.

- `manifest.json` : paramètres, métadonnées serveur, protocole et empreintes des fichiers.
- `generations.jsonl` : journal progressif des 24 exécutions, avec les 27 réponses brutes et prompts transmis.
- `evaluations.json` : mesures complètes, métriques par sortie et synthèse des quatre méthodes.
- `REPORT.md` : présentation lisible des mêmes résultats ; valeurs arrondies ici, précision complète dans le JSON.

Après ajout du script et de quatre tests de mesure simulés : **161 tests unitaires réussis**, dont **120 tests DSL** et **4 tests de journalisation/cumul**. Ces tests sont distincts des 27 appels réels au serveur.

## Suites recommandées

Conserver cette série comme état de référence. Avant une autre série, discuter une clarification du prompt T2 (notamment le format M2), des exemples génériques sans réponses du jeu de test et des distinctions maximum/égalité, AND/OR et stock. Toute évolution doit être versionnée et suivie d’une nouvelle série complète, en conservant les résultats actuels. Aucune correction de prompt, de modèle, d’interface ou de spécification n’a été appliquée pour améliorer cette série.

Pour une comparaison ultérieure, prévoir davantage de cas et de répétitions, un ordre mieux équilibré et une politique explicite de cache et d’échauffement. Garder la distinction entre durée commune, latence client et boucle M4, ainsi que l’indisponibilité des métriques pour les sorties inexécutables. Le benchmark global et Streamlit restent à développer séparément.
