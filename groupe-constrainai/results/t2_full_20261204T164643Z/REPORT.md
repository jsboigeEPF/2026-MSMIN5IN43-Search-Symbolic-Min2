# Résultats réels T2 — t2_full_20261204T164643Z

120 évaluations terminées sur 120 prévues ; 180 appels au modèle en incluant les retries. Toutes les sorties sont conservées. Les mesures exactes et les prompts transmis sont dans les journaux JSON ; les valeurs de ce document sont arrondies.

Le serveur annonce Qwen2.5-1.5B-Instruct Q4_K_M. Température 0, graine 42, limite 512 tokens, timeout 120 s. M4 est limité à trois tentatives. Aucun échauffement ni réglage de cache, aucune modification des interfaces communes, grammaires, schéma, validateur ou références. Le prompt est archivé dans `prompt_template.txt`, et la version du script exécutée dans `runner_source.py` (archive de traçabilité, pas un second moteur).

La durée commune est mesurée autour de `GenerationEngine.run`, validation opérationnelle comprise. La latence propre au moteur est différente : M1–M3 mesurent le client HTTP ; M4 mesure sa boucle complète. L’évaluation de référence et les écritures des journaux sont exclues de la durée commune. Les tokens M4 cumulent toutes les tentatives. Les erreurs et métriques indisponibles restent explicites.

## Recherches prises en charge

| Méthode | Cas | Syntaxe | Opérationnel | Sémantique stricte | IDs exacts | Équivalence | Score moyen | Précision (n) | Rappel (n) | F1 (n) | Tokens E / S / total | Durée commune moy. ms | Appels |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| M1 — Baseline | 28 | 0 | 0 | 0 | 0 | 0 | 0.000 | N/D (0) | N/D (0) | N/D (0) | 14374 / 425 / 14799 | 269.156 | 28 |
| M2 — JSON Schema | 28 | 15 | 15 | 14 | 14 | 14 | 0.512 | 0.967 (15) | 1.000 (15) | 0.978 (15) | 14822 / 685 / 15507 | 438.608 | 28 |
| M3 — GBNF | 28 | 28 | 28 | 24 | 24 | 24 | 0.869 | 0.875 (28) | 0.893 (28) | 0.881 (28) | 14374 / 345 / 14719 | 250.483 | 28 |
| M4 — Post-validation | 28 | 0 | 0 | 0 | 0 | 0 | 0.000 | N/D (0) | N/D (0) | N/D (0) | 45373 / 1277 / 46650 | 818.378 | 84 |

Les moyennes de précision, rappel et F1 portent uniquement sur les sorties exécutables ; leur dénominateur est indiqué entre parenthèses. Le score moyen inclut les sorties invalides avec score 0. Une sortie invalide n’est pas assimilée à une recherche donnant zéro produit.

## Détail de toutes les générations

### 1 — DSL-001 — M1 — Baseline

**Demande :** Tous les ordinateurs portables.

Sortie finale (chaîne extraite pour M2) :

~~~~text
```json
FIND category laptop
```
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 221.427 / 249.245 / 221.427 |
| Tokens entrée / sortie / total | 509 / 10 / 519 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
```json
FIND category laptop
```
~~~~

Tokens entrée/sortie : 509/10 ; latence client : 221.427 ms ; erreur de génération : aucune.

### 2 — DSL-001 — M2 — JSON Schema

**Demande :** Tous les ordinateurs portables.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND category WHERE stock > 0
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 377.771 / 378.349 / 377.771 |
| Tokens entrée / sortie / total | 525 / 21 / 546 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND category WHERE stock > 0"
}
~~~~

Tokens entrée/sortie : 525/21 ; latence client : 377.771 ms ; erreur de génération : aucune.

### 3 — DSL-001 — M3 — GBNF

**Demande :** Tous les ordinateurs portables.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND laptop
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L001, L002, L003, L004, L005, L006 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 105.980 / 107.279 / 105.980 |
| Tokens entrée / sortie / total | 509 / 4 / 513 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND laptop
~~~~

Tokens entrée/sortie : 509/4 ; latence client : 105.980 ms ; erreur de génération : aucune.

### 4 — DSL-001 — M4 — Post-validation

**Demande :** Tous les ordinateurs portables.

Sortie finale (chaîne extraite pour M2) :

~~~~text
```json
FIND category laptop
```
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 572.373 / 572.388 / 571.361 |
| Tokens entrée / sortie / total | 1597 / 30 / 1627 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
```json
FIND category laptop
```
~~~~

Tokens entrée/sortie : 509/10 ; latence client : 156.578 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
```json
FIND category laptop
```
~~~~

Tokens entrée/sortie : 544/10 ; latence client : 234.016 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
```json
FIND category laptop
```
~~~~

Tokens entrée/sortie : 544/10 ; latence client : 180.768 ms ; erreur de génération : aucune.

### 5 — DSL-002 — M2 — JSON Schema

**Demande :** Tous les moniteurs.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND monitor
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M001, M002, M003, M004 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 333.889 / 334.387 / 333.889 |
| Tokens entrée / sortie / total | 523 / 16 / 539 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND monitor"
}
~~~~

Tokens entrée/sortie : 523/16 ; latence client : 333.889 ms ; erreur de génération : aucune.

### 6 — DSL-002 — M3 — GBNF

**Demande :** Tous les moniteurs.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND monitor
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M001, M002, M003, M004 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 94.793 / 96.575 / 94.793 |
| Tokens entrée / sortie / total | 507 / 4 / 511 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND monitor
~~~~

Tokens entrée/sortie : 507/4 ; latence client : 94.793 ms ; erreur de génération : aucune.

### 7 — DSL-002 — M4 — Post-validation

**Demande :** Tous les moniteurs.

Sortie finale (chaîne extraite pour M2) :

~~~~text
```json
FIND monitor
```
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 502.760 / 502.805 / 500.503 |
| Tokens entrée / sortie / total | 1589 / 27 / 1616 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
```json
FIND monitor
```
~~~~

Tokens entrée/sortie : 507/9 ; latence client : 143.961 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
```json
FIND monitor
```
~~~~

Tokens entrée/sortie : 541/9 ; latence client : 207.852 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
```json
FIND monitor
```
~~~~

Tokens entrée/sortie : 541/9 ; latence client : 148.691 ms ; erreur de génération : aucune.

### 8 — DSL-002 — M1 — Baseline

**Demande :** Tous les moniteurs.

Sortie finale (chaîne extraite pour M2) :

~~~~text
```json
FIND monitor
```
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 175.822 / 176.214 / 175.822 |
| Tokens entrée / sortie / total | 507 / 9 / 516 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
```json
FIND monitor
```
~~~~

Tokens entrée/sortie : 507/9 ; latence client : 175.822 ms ; erreur de génération : aucune.

### 9 — DSL-003 — M3 — GBNF

**Demande :** Tous les claviers.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND keyboard
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | K001, K002, K003 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 117.453 / 118.069 / 117.453 |
| Tokens entrée / sortie / total | 507 / 4 / 511 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND keyboard
~~~~

Tokens entrée/sortie : 507/4 ; latence client : 117.453 ms ; erreur de génération : aucune.

### 10 — DSL-003 — M4 — Post-validation

**Demande :** Tous les claviers.

Sortie finale (chaîne extraite pour M2) :

~~~~text
```json
FIND keyboard
```
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 514.359 / 514.390 / 512.572 |
| Tokens entrée / sortie / total | 1589 / 27 / 1616 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
```json
FIND keyboard
```
~~~~

Tokens entrée/sortie : 507/9 ; latence client : 146.930 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
```json
FIND keyboard
```
~~~~

Tokens entrée/sortie : 541/9 ; latence client : 214.926 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
```json
FIND keyboard
```
~~~~

Tokens entrée/sortie : 541/9 ; latence client : 150.716 ms ; erreur de génération : aucune.

### 11 — DSL-003 — M1 — Baseline

**Demande :** Tous les claviers.

Sortie finale (chaîne extraite pour M2) :

~~~~text
```json
FIND keyboard
```
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 164.414 / 165.336 / 164.414 |
| Tokens entrée / sortie / total | 507 / 9 / 516 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
```json
FIND keyboard
```
~~~~

Tokens entrée/sortie : 507/9 ; latence client : 164.414 ms ; erreur de génération : aucune.

### 12 — DSL-003 — M2 — JSON Schema

**Demande :** Tous les claviers.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND keyboard
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | K001, K002, K003 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 315.560 / 318.936 / 315.560 |
| Tokens entrée / sortie / total | 523 / 16 / 539 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND keyboard"
}
~~~~

Tokens entrée/sortie : 523/16 ; latence client : 315.560 ms ; erreur de génération : aucune.

### 13 — DSL-004 — M4 — Post-validation

**Demande :** Toutes les souris.

Sortie finale (chaîne extraite pour M2) :

~~~~text
```json
FIND mouse
```
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 542.314 / 542.358 / 540.451 |
| Tokens entrée / sortie / total | 1586 / 27 / 1613 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
```json
FIND mouse
```
~~~~

Tokens entrée/sortie : 506/9 ; latence client : 200.221 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
```json
FIND mouse
```
~~~~

Tokens entrée/sortie : 540/9 ; latence client : 202.722 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
```json
FIND mouse
```
~~~~

Tokens entrée/sortie : 540/9 ; latence client : 137.509 ms ; erreur de génération : aucune.

### 14 — DSL-004 — M1 — Baseline

**Demande :** Toutes les souris.

Sortie finale (chaîne extraite pour M2) :

~~~~text
```json
FIND mouse
```
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 141.598 / 142.253 / 141.598 |
| Tokens entrée / sortie / total | 506 / 9 / 515 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
```json
FIND mouse
```
~~~~

Tokens entrée/sortie : 506/9 ; latence client : 141.598 ms ; erreur de génération : aucune.

### 15 — DSL-004 — M2 — JSON Schema

**Demande :** Toutes les souris.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND mouse
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | S001, S002, S003 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 274.180 / 275.911 / 274.180 |
| Tokens entrée / sortie / total | 522 / 16 / 538 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND mouse"
}
~~~~

Tokens entrée/sortie : 522/16 ; latence client : 274.180 ms ; erreur de génération : aucune.

### 16 — DSL-004 — M3 — GBNF

**Demande :** Toutes les souris.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND mouse
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | S001, S002, S003 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 86.796 / 88.586 / 86.796 |
| Tokens entrée / sortie / total | 506 / 4 / 510 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND mouse
~~~~

Tokens entrée/sortie : 506/4 ; latence client : 86.796 ms ; erreur de génération : aucune.

### 17 — DSL-005 — M1 — Baseline

**Demande :** Portables à 800 euros maximum.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND category WHERE price <= 800
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 200.664 / 201.188 / 200.664 |
| Tokens entrée / sortie / total | 510 / 12 / 522 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND category WHERE price <= 800
~~~~

Tokens entrée/sortie : 510/12 ; latence client : 200.664 ms ; erreur de génération : aucune.

### 18 — DSL-005 — M2 — JSON Schema

**Demande :** Portables à 800 euros maximum.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND category WHERE price <= 800
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 397.325 / 398.359 / 397.325 |
| Tokens entrée / sortie / total | 526 / 23 / 549 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND category WHERE price <= 800"
}
~~~~

Tokens entrée/sortie : 526/23 ; latence client : 397.325 ms ; erreur de génération : aucune.

### 19 — DSL-005 — M3 — GBNF

**Demande :** Portables à 800 euros maximum.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND laptop WHERE price <= 800
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L001, L002, L005, L006 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 248.880 / 251.810 / 248.880 |
| Tokens entrée / sortie / total | 510 / 11 / 521 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND laptop WHERE price <= 800
~~~~

Tokens entrée/sortie : 510/11 ; latence client : 248.880 ms ; erreur de génération : aucune.

### 20 — DSL-005 — M4 — Post-validation

**Demande :** Portables à 800 euros maximum.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND category WHERE price <= 800
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 632.507 / 632.580 / 630.352 |
| Tokens entrée / sortie / total | 1604 / 36 / 1640 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND category WHERE price <= 800
~~~~

Tokens entrée/sortie : 510/12 ; latence client : 197.869 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
Query: FIND category WHERE price <= 800
~~~~

Tokens entrée/sortie : 547/12 ; latence client : 246.531 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
Query: FIND category WHERE price <= 800
~~~~

Tokens entrée/sortie : 547/12 ; latence client : 185.953 ms ; erreur de génération : aucune.

### 21 — DSL-006 — M2 — JSON Schema

**Demande :** Portables disponibles avec au moins 16 Go de RAM et au plus 800 euros.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND category keyboard WHERE stock > 0 AND price >= 16 AND price <= 800
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 587.972 / 589.063 / 587.972 |
| Tokens entrée / sortie / total | 537 / 35 / 572 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND category keyboard WHERE stock > 0 AND price >= 16 AND price <= 800"
}
~~~~

Tokens entrée/sortie : 537/35 ; latence client : 587.972 ms ; erreur de génération : aucune.

### 22 — DSL-006 — M3 — GBNF

**Demande :** Portables disponibles avec au moins 16 Go de RAM et au plus 800 euros.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND laptop WHERE stock > 0 AND ram_gb >= 16 AND price <= 800
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L002, L006 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 361.310 / 364.670 / 361.310 |
| Tokens entrée / sortie / total | 521 / 23 / 544 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND laptop WHERE stock > 0 AND ram_gb >= 16 AND price <= 800
~~~~

Tokens entrée/sortie : 521/23 ; latence client : 361.310 ms ; erreur de génération : aucune.

### 23 — DSL-006 — M4 — Post-validation

**Demande :** Portables disponibles avec au moins 16 Go de RAM et au plus 800 euros.

Sortie finale (chaîne extraite pour M2) :

~~~~text
```json
FIND category WHERE stock > 0 AND price <= 800 AND ram_gb >= 16
```
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 1473.495 / 1473.549 / 1471.166 |
| Tokens entrée / sortie / total | 1669 / 84 / 1753 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
```json
FIND category WHERE stock > 0 AND price <= 800 AND ram_gb >= 16
```
~~~~

Tokens entrée/sortie : 521/28 ; latence client : 454.228 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
```json
FIND category WHERE stock > 0 AND price <= 800 AND ram_gb >= 16
```
~~~~

Tokens entrée/sortie : 574/28 ; latence client : 541.808 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
```json
FIND category WHERE stock > 0 AND price <= 800 AND ram_gb >= 16
```
~~~~

Tokens entrée/sortie : 574/28 ; latence client : 475.131 ms ; erreur de génération : aucune.

### 24 — DSL-006 — M1 — Baseline

**Demande :** Portables disponibles avec au moins 16 Go de RAM et au plus 800 euros.

Sortie finale (chaîne extraite pour M2) :

~~~~text
```json
FIND category WHERE stock > 0 AND price <= 800 AND ram_gb >= 16
```
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 501.060 / 501.754 / 501.060 |
| Tokens entrée / sortie / total | 521 / 28 / 549 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
```json
FIND category WHERE stock > 0 AND price <= 800 AND ram_gb >= 16
```
~~~~

Tokens entrée/sortie : 521/28 ; latence client : 501.060 ms ; erreur de génération : aucune.

### 25 — DSL-007 — M3 — GBNF

**Demande :** Portables avec au moins 32 Go de RAM.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND laptop WHERE ram_gb >= 32
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L003, L004 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 281.355 / 283.066 / 281.355 |
| Tokens entrée / sortie / total | 512 / 11 / 523 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND laptop WHERE ram_gb >= 32
~~~~

Tokens entrée/sortie : 512/11 ; latence client : 281.355 ms ; erreur de génération : aucune.

### 26 — DSL-007 — M4 — Post-validation

**Demande :** Portables avec au moins 32 Go de RAM.

Sortie finale (chaîne extraite pour M2) :

~~~~text
```json
FIND category WHERE ram_gb >= 32
```
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 798.150 / 798.233 / 795.463 |
| Tokens entrée / sortie / total | 1618 / 48 / 1666 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
```json
FIND category WHERE ram_gb >= 32
```
~~~~

Tokens entrée/sortie : 512/16 ; latence client : 250.508 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
```json
FIND category WHERE ram_gb >= 32
```
~~~~

Tokens entrée/sortie : 553/16 ; latence client : 305.087 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
```json
FIND category WHERE ram_gb >= 32
```
~~~~

Tokens entrée/sortie : 553/16 ; latence client : 239.869 ms ; erreur de génération : aucune.

### 27 — DSL-007 — M1 — Baseline

**Demande :** Portables avec au moins 32 Go de RAM.

Sortie finale (chaîne extraite pour M2) :

~~~~text
```json
FIND category WHERE ram_gb >= 32
```
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 252.893 / 253.287 / 252.893 |
| Tokens entrée / sortie / total | 512 / 16 / 528 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
```json
FIND category WHERE ram_gb >= 32
```
~~~~

Tokens entrée/sortie : 512/16 ; latence client : 252.893 ms ; erreur de génération : aucune.

### 28 — DSL-007 — M2 — JSON Schema

**Demande :** Portables avec au moins 32 Go de RAM.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND category WHERE ram_gb >= 32
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 379.773 / 380.879 / 379.773 |
| Tokens entrée / sortie / total | 528 / 23 / 551 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND category WHERE ram_gb >= 32"
}
~~~~

Tokens entrée/sortie : 528/23 ; latence client : 379.773 ms ; erreur de génération : aucune.

### 29 — DSL-008 — M4 — Post-validation

**Demande :** Portables avec exactement 512 Go de stockage.

Sortie finale (chaîne extraite pour M2) :

~~~~text
```json
FIND category WHERE storage_gb = 512
```
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 937.984 / 938.024 / 935.713 |
| Tokens entrée / sortie / total | 1625 / 50 / 1675 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
```json
FIND category WHERE stock = 512
```
~~~~

Tokens entrée/sortie : 514/16 ; latence client : 260.367 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
```json
FIND category WHERE storage_gb = 512
```
~~~~

Tokens entrée/sortie : 555/17 ; latence client : 355.610 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
```json
FIND category WHERE storage_gb = 512
```
~~~~

Tokens entrée/sortie : 556/17 ; latence client : 319.737 ms ; erreur de génération : aucune.

### 30 — DSL-008 — M1 — Baseline

**Demande :** Portables avec exactement 512 Go de stockage.

Sortie finale (chaîne extraite pour M2) :

~~~~text
```json
FIND category WHERE stock = 512
```
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 277.098 / 277.878 / 277.098 |
| Tokens entrée / sortie / total | 514 / 16 / 530 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
```json
FIND category WHERE stock = 512
```
~~~~

Tokens entrée/sortie : 514/16 ; latence client : 277.098 ms ; erreur de génération : aucune.

### 31 — DSL-008 — M2 — JSON Schema

**Demande :** Portables avec exactement 512 Go de stockage.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND category WHERE storage_gb = 512
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 448.484 / 449.849 / 448.484 |
| Tokens entrée / sortie / total | 530 / 24 / 554 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND category WHERE storage_gb = 512"
}
~~~~

Tokens entrée/sortie : 530/24 ; latence client : 448.484 ms ; erreur de génération : aucune.

### 32 — DSL-008 — M3 — GBNF

**Demande :** Portables avec exactement 512 Go de stockage.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND laptop WHERE storage_gb = 512
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 247.262 / 251.152 / 247.262 |
| Tokens entrée / sortie / total | 514 / 12 / 526 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND laptop WHERE storage_gb = 512
~~~~

Tokens entrée/sortie : 514/12 ; latence client : 247.262 ms ; erreur de génération : aucune.

### 33 — DSL-009 — M1 — Baseline

**Demande :** Portables avec au moins 1024 Go de stockage et à moins de 1000 euros.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND category WHERE stock >= 1024 AND price < 1000
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 347.988 / 348.436 / 347.988 |
| Tokens entrée / sortie / total | 525 / 21 / 546 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND category WHERE stock >= 1024 AND price < 1000
~~~~

Tokens entrée/sortie : 525/21 ; latence client : 347.988 ms ; erreur de génération : aucune.

### 34 — DSL-009 — M2 — JSON Schema

**Demande :** Portables avec au moins 1024 Go de stockage et à moins de 1000 euros.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND category WHERE stock >= 1024 AND price < 1000
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 496.944 / 497.877 / 496.944 |
| Tokens entrée / sortie / total | 541 / 32 / 573 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND category WHERE stock >= 1024 AND price < 1000"
}
~~~~

Tokens entrée/sortie : 541/32 ; latence client : 496.944 ms ; erreur de génération : aucune.

### 35 — DSL-009 — M3 — GBNF

**Demande :** Portables avec au moins 1024 Go de stockage et à moins de 1000 euros.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND laptop WHERE storage_gb >= 1024 AND price < 1000
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L003, L006 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 354.244 / 358.536 / 354.244 |
| Tokens entrée / sortie / total | 525 / 21 / 546 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND laptop WHERE storage_gb >= 1024 AND price < 1000
~~~~

Tokens entrée/sortie : 525/21 ; latence client : 354.244 ms ; erreur de génération : aucune.

### 36 — DSL-009 — M4 — Post-validation

**Demande :** Portables avec au moins 1024 Go de stockage et à moins de 1000 euros.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND category WHERE stock >= 1024 AND price < 1000
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 994.562 / 994.603 / 993.034 |
| Tokens entrée / sortie / total | 1667 / 63 / 1730 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND category WHERE stock >= 1024 AND price < 1000
~~~~

Tokens entrée/sortie : 525/21 ; latence client : 309.518 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
Query: FIND category WHERE stock >= 1024 AND price < 1000
~~~~

Tokens entrée/sortie : 571/21 ; latence client : 376.745 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
Query: FIND category WHERE stock >= 1024 AND price < 1000
~~~~

Tokens entrée/sortie : 571/21 ; latence client : 306.771 ms ; erreur de génération : aucune.

### 37 — DSL-010 — M2 — JSON Schema

**Demande :** Portables en rupture de stock.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND category WHERE stock = 0
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 383.970 / 384.776 / 383.970 |
| Tokens entrée / sortie / total | 523 / 21 / 544 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND category WHERE stock = 0"
}
~~~~

Tokens entrée/sortie : 523/21 ; latence client : 383.970 ms ; erreur de génération : aucune.

### 38 — DSL-010 — M3 — GBNF

**Demande :** Portables en rupture de stock.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND laptop WHERE stock = 0
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L005 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 187.251 / 190.342 / 187.251 |
| Tokens entrée / sortie / total | 507 / 9 / 516 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND laptop WHERE stock = 0
~~~~

Tokens entrée/sortie : 507/9 ; latence client : 187.251 ms ; erreur de génération : aucune.

### 39 — DSL-010 — M4 — Post-validation

**Demande :** Portables en rupture de stock.

Sortie finale (chaîne extraite pour M2) :

~~~~text
```json
FIND category WHERE stock = 0
```
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 759.594 / 759.638 / 757.640 |
| Tokens entrée / sortie / total | 1599 / 42 / 1641 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
```json
FIND category WHERE stock = 0
```
~~~~

Tokens entrée/sortie : 507/14 ; latence client : 230.652 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
```json
FIND category WHERE stock = 0
```
~~~~

Tokens entrée/sortie : 546/14 ; latence client : 302.585 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
```json
FIND category WHERE stock = 0
```
~~~~

Tokens entrée/sortie : 546/14 ; latence client : 224.403 ms ; erreur de génération : aucune.

### 40 — DSL-010 — M1 — Baseline

**Demande :** Portables en rupture de stock.

Sortie finale (chaîne extraite pour M2) :

~~~~text
```json
FIND category WHERE stock = 0
```
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 250.920 / 251.707 / 250.920 |
| Tokens entrée / sortie / total | 507 / 14 / 521 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
```json
FIND category WHERE stock = 0
```
~~~~

Tokens entrée/sortie : 507/14 ; latence client : 250.920 ms ; erreur de génération : aucune.

### 41 — DSL-011 — M3 — GBNF

**Demande :** Portables à moins de 350 euros.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND laptop WHERE price <= 350
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L005 |
| Sémantique stricte / IDs exacts / équivalence | non / non / non |
| Score / précision / rappel / F1 | 0.000 / 0.000 / 0.000 / 0.000 |
| Latence moteur / durée commune / somme client (ms) | 249.382 / 252.595 / 249.382 |
| Tokens entrée / sortie / total | 511 / 11 / 522 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND laptop WHERE price <= 350
~~~~

Tokens entrée/sortie : 511/11 ; latence client : 249.382 ms ; erreur de génération : aucune.

### 42 — DSL-011 — M4 — Post-validation

**Demande :** Portables à moins de 350 euros.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND category WHERE stock > 0 AND price <= 350
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 805.783 / 805.822 / 803.856 |
| Tokens entrée / sortie / total | 1617 / 51 / 1668 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND category WHERE stock > 0 AND price <= 350
~~~~

Tokens entrée/sortie : 511/17 ; latence client : 244.769 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
Query: FIND category WHERE stock > 0 AND price <= 350
~~~~

Tokens entrée/sortie : 553/17 ; latence client : 311.132 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
Query: FIND category WHERE stock > 0 AND price <= 350
~~~~

Tokens entrée/sortie : 553/17 ; latence client : 247.955 ms ; erreur de génération : aucune.

### 43 — DSL-011 — M1 — Baseline

**Demande :** Portables à moins de 350 euros.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND category WHERE stock > 0 AND price <= 350
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 273.162 / 273.616 / 273.162 |
| Tokens entrée / sortie / total | 511 / 17 / 528 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND category WHERE stock > 0 AND price <= 350
~~~~

Tokens entrée/sortie : 511/17 ; latence client : 273.162 ms ; erreur de génération : aucune.

### 44 — DSL-011 — M2 — JSON Schema

**Demande :** Portables à moins de 350 euros.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND category WHERE price <= 350
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 433.396 / 434.269 / 433.396 |
| Tokens entrée / sortie / total | 527 / 23 / 550 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND category WHERE price <= 350"
}
~~~~

Tokens entrée/sortie : 527/23 ; latence client : 433.396 ms ; erreur de génération : aucune.

### 45 — DSL-012 — M4 — Post-validation

**Demande :** Portables à 350 euros maximum.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND category WHERE price <= 350
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 715.702 / 715.734 / 713.722 |
| Tokens entrée / sortie / total | 1604 / 36 / 1640 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND category WHERE price <= 350
~~~~

Tokens entrée/sortie : 510/12 ; latence client : 228.419 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
Query: FIND category WHERE price <= 350
~~~~

Tokens entrée/sortie : 547/12 ; latence client : 267.017 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
Query: FIND category WHERE price <= 350
~~~~

Tokens entrée/sortie : 547/12 ; latence client : 218.286 ms ; erreur de génération : aucune.

### 46 — DSL-012 — M1 — Baseline

**Demande :** Portables à 350 euros maximum.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND category WHERE price <= 350
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 237.417 / 237.774 / 237.417 |
| Tokens entrée / sortie / total | 510 / 12 / 522 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND category WHERE price <= 350
~~~~

Tokens entrée/sortie : 510/12 ; latence client : 237.417 ms ; erreur de génération : aucune.

### 47 — DSL-012 — M2 — JSON Schema

**Demande :** Portables à 350 euros maximum.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND category WHERE price <= 350
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 466.547 / 467.483 / 466.547 |
| Tokens entrée / sortie / total | 526 / 23 / 549 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND category WHERE price <= 350"
}
~~~~

Tokens entrée/sortie : 526/23 ; latence client : 466.547 ms ; erreur de génération : aucune.

### 48 — DSL-012 — M3 — GBNF

**Demande :** Portables à 350 euros maximum.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND laptop WHERE price <= 350
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L005 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 257.868 / 261.348 / 257.868 |
| Tokens entrée / sortie / total | 510 / 11 / 521 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND laptop WHERE price <= 350
~~~~

Tokens entrée/sortie : 510/11 ; latence client : 257.868 ms ; erreur de génération : aucune.

### 49 — DSL-013 — M1 — Baseline

**Demande :** Portables à exactement 650 euros.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND category WHERE price = 650
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 234.911 / 235.580 / 234.911 |
| Tokens entrée / sortie / total | 511 / 12 / 523 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND category WHERE price = 650
~~~~

Tokens entrée/sortie : 511/12 ; latence client : 234.911 ms ; erreur de génération : aucune.

### 50 — DSL-013 — M2 — JSON Schema

**Demande :** Portables à exactement 650 euros.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND category WHERE price = 650
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 436.418 / 436.996 / 436.418 |
| Tokens entrée / sortie / total | 527 / 23 / 550 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND category WHERE price = 650"
}
~~~~

Tokens entrée/sortie : 527/23 ; latence client : 436.418 ms ; erreur de génération : aucune.

### 51 — DSL-013 — M3 — GBNF

**Demande :** Portables à exactement 650 euros.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND laptop WHERE price = 650
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 251.997 / 254.901 / 251.997 |
| Tokens entrée / sortie / total | 511 / 11 / 522 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND laptop WHERE price = 650
~~~~

Tokens entrée/sortie : 511/11 ; latence client : 251.997 ms ; erreur de génération : aucune.

### 52 — DSL-013 — M4 — Post-validation

**Demande :** Portables à exactement 650 euros.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND category WHERE price = 650
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 699.508 / 699.568 / 697.678 |
| Tokens entrée / sortie / total | 1607 / 36 / 1643 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND category WHERE price = 650
~~~~

Tokens entrée/sortie : 511/12 ; latence client : 207.175 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
Query: FIND category WHERE price = 650
~~~~

Tokens entrée/sortie : 548/12 ; latence client : 266.865 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
Query: FIND category WHERE price = 650
~~~~

Tokens entrée/sortie : 548/12 ; latence client : 223.638 ms ; erreur de génération : aucune.

### 53 — DSL-014 — M2 — JSON Schema

**Demande :** Portables dont la RAM est différente de 8 Go.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND category WHERE ram_gb != 8
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 422.954 / 424.036 / 422.954 |
| Tokens entrée / sortie / total | 529 / 22 / 551 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND category WHERE ram_gb != 8"
}
~~~~

Tokens entrée/sortie : 529/22 ; latence client : 422.954 ms ; erreur de génération : aucune.

### 54 — DSL-014 — M3 — GBNF

**Demande :** Portables dont la RAM est différente de 8 Go.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND laptop WHERE ram_gb != 8
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L002, L003, L004, L006 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 244.737 / 247.536 / 244.737 |
| Tokens entrée / sortie / total | 513 / 10 / 523 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND laptop WHERE ram_gb != 8
~~~~

Tokens entrée/sortie : 513/10 ; latence client : 244.737 ms ; erreur de génération : aucune.

### 55 — DSL-014 — M4 — Post-validation

**Demande :** Portables dont la RAM est différente de 8 Go.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND category WHERE ram_gb != 8
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 639.750 / 639.949 / 637.915 |
| Tokens entrée / sortie / total | 1611 / 33 / 1644 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND category WHERE ram_gb != 8
~~~~

Tokens entrée/sortie : 513/11 ; latence client : 186.993 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
Query: FIND category WHERE ram_gb != 8
~~~~

Tokens entrée/sortie : 549/11 ; latence client : 260.875 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
Query: FIND category WHERE ram_gb != 8
~~~~

Tokens entrée/sortie : 549/11 ; latence client : 190.047 ms ; erreur de génération : aucune.

### 56 — DSL-014 — M1 — Baseline

**Demande :** Portables dont la RAM est différente de 8 Go.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND category WHERE ram_gb != 8
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 205.952 / 206.276 / 205.952 |
| Tokens entrée / sortie / total | 513 / 11 / 524 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND category WHERE ram_gb != 8
~~~~

Tokens entrée/sortie : 513/11 ; latence client : 205.952 ms ; erreur de génération : aucune.

### 57 — DSL-015 — M3 — GBNF

**Demande :** Portables à au plus 500 euros ou avec au moins 32 Go de RAM.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND laptop WHERE price <= 500 AND ram_gb >= 32
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | aucun ([]) |
| Sémantique stricte / IDs exacts / équivalence | non / non / non |
| Score / précision / rappel / F1 | 0.000 / 0.000 / 0.000 / 0.000 |
| Latence moteur / durée commune / somme client (ms) | 375.238 / 380.245 / 375.238 |
| Tokens entrée / sortie / total | 521 / 18 / 539 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND laptop WHERE price <= 500 AND ram_gb >= 32
~~~~

Tokens entrée/sortie : 521/18 ; latence client : 375.238 ms ; erreur de génération : aucune.

### 58 — DSL-015 — M4 — Post-validation

**Demande :** Portables à au plus 500 euros ou avec au moins 32 Go de RAM.

Sortie finale (chaîne extraite pour M2) :

~~~~text
```json
FIND category WHERE price <= 500 AND ram_gb >= 32
```
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 1182.451 / 1182.511 / 1176.589 |
| Tokens entrée / sortie / total | 1659 / 69 / 1728 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
```json
FIND category WHERE price <= 500 AND ram_gb >= 32
```
~~~~

Tokens entrée/sortie : 521/23 ; latence client : 362.297 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
```json
FIND category WHERE price <= 500 AND ram_gb >= 32
```
~~~~

Tokens entrée/sortie : 569/23 ; latence client : 399.099 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
```json
FIND category WHERE price <= 500 AND ram_gb >= 32
```
~~~~

Tokens entrée/sortie : 569/23 ; latence client : 415.193 ms ; erreur de génération : aucune.

### 59 — DSL-015 — M1 — Baseline

**Demande :** Portables à au plus 500 euros ou avec au moins 32 Go de RAM.

Sortie finale (chaîne extraite pour M2) :

~~~~text
```json
FIND category WHERE price <= 500 AND ram_gb >= 32
```
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 429.094 / 429.435 / 429.094 |
| Tokens entrée / sortie / total | 521 / 23 / 544 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
```json
FIND category WHERE price <= 500 AND ram_gb >= 32
```
~~~~

Tokens entrée/sortie : 521/23 ; latence client : 429.094 ms ; erreur de génération : aucune.

### 60 — DSL-015 — M2 — JSON Schema

**Demande :** Portables à au plus 500 euros ou avec au moins 32 Go de RAM.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND category WHERE price <= 500 AND ram_gb >= 32
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 584.801 / 585.952 / 584.801 |
| Tokens entrée / sortie / total | 537 / 30 / 567 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND category WHERE price <= 500 AND ram_gb >= 32"
}
~~~~

Tokens entrée/sortie : 537/30 ; latence client : 584.801 ms ; erreur de génération : aucune.

### 61 — DSL-016 — M4 — Post-validation

**Demande :** Portables à au plus 350 euros, ou avec au moins 32 Go de RAM et disponibles.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND category WHERE price <= 350 AND ram_gb >= 32 AND stock > 0
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 1283.935 / 1283.972 / 1282.543 |
| Tokens entrée / sortie / total | 1670 / 72 / 1742 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND category WHERE price <= 350 AND ram_gb >= 32 AND stock > 0
~~~~

Tokens entrée/sortie : 524/24 ; latence client : 446.428 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
Query: FIND category WHERE price <= 350 AND ram_gb >= 32 AND stock > 0
~~~~

Tokens entrée/sortie : 573/24 ; latence client : 445.065 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
Query: FIND category WHERE price <= 350 AND ram_gb >= 32 AND stock > 0
~~~~

Tokens entrée/sortie : 573/24 ; latence client : 391.050 ms ; erreur de génération : aucune.

### 62 — DSL-016 — M1 — Baseline

**Demande :** Portables à au plus 350 euros, ou avec au moins 32 Go de RAM et disponibles.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND category WHERE price <= 350 AND ram_gb >= 32 AND stock > 0
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 407.387 / 408.040 / 407.387 |
| Tokens entrée / sortie / total | 524 / 24 / 548 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND category WHERE price <= 350 AND ram_gb >= 32 AND stock > 0
~~~~

Tokens entrée/sortie : 524/24 ; latence client : 407.387 ms ; erreur de génération : aucune.

### 63 — DSL-016 — M2 — JSON Schema

**Demande :** Portables à au plus 350 euros, ou avec au moins 32 Go de RAM et disponibles.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND category WHERE price <= 350 AND ram_gb >= 32 AND stock > 0
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 616.858 / 617.683 / 616.858 |
| Tokens entrée / sortie / total | 540 / 35 / 575 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND category WHERE price <= 350 AND ram_gb >= 32 AND stock > 0"
}
~~~~

Tokens entrée/sortie : 540/35 ; latence client : 616.858 ms ; erreur de génération : aucune.

### 64 — DSL-016 — M3 — GBNF

**Demande :** Portables à au plus 350 euros, ou avec au moins 32 Go de RAM et disponibles.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND laptop WHERE price <= 350 AND ram_gb >= 32 AND stock > 0
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | aucun ([]) |
| Sémantique stricte / IDs exacts / équivalence | non / non / non |
| Score / précision / rappel / F1 | 0.000 / 0.000 / 0.000 / 0.000 |
| Latence moteur / durée commune / somme client (ms) | 450.794 / 458.263 / 450.794 |
| Tokens entrée / sortie / total | 524 / 23 / 547 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND laptop WHERE price <= 350 AND ram_gb >= 32 AND stock > 0
~~~~

Tokens entrée/sortie : 524/23 ; latence client : 450.794 ms ; erreur de génération : aucune.

### 65 — DSL-017 — M1 — Baseline

**Demande :** Moniteurs de 24 pouces minimum à 200 euros maximum.

Sortie finale (chaîne extraite pour M2) :

~~~~text
```json
FIND monitor WHERE screen_inches >= 24 AND price <= 200
```
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 426.385 / 427.086 / 426.385 |
| Tokens entrée / sortie / total | 518 / 23 / 541 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
```json
FIND monitor WHERE screen_inches >= 24 AND price <= 200
```
~~~~

Tokens entrée/sortie : 518/23 ; latence client : 426.385 ms ; erreur de génération : aucune.

### 66 — DSL-017 — M2 — JSON Schema

**Demande :** Moniteurs de 24 pouces minimum à 200 euros maximum.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND monitor WHERE screen_inches >= 24 AND price <= 200
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 559.948 / 562.839 / 559.948 |
| Tokens entrée / sortie / total | 534 / 30 / 564 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND monitor WHERE screen_inches >= 24 AND price <= 200"
}
~~~~

Tokens entrée/sortie : 534/30 ; latence client : 559.948 ms ; erreur de génération : aucune.

### 67 — DSL-017 — M3 — GBNF

**Demande :** Moniteurs de 24 pouces minimum à 200 euros maximum.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND monitor WHERE screen_inches >= 24 AND price <= 200
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 352.286 / 357.307 / 352.286 |
| Tokens entrée / sortie / total | 518 / 18 / 536 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND monitor WHERE screen_inches >= 24 AND price <= 200
~~~~

Tokens entrée/sortie : 518/18 ; latence client : 352.286 ms ; erreur de génération : aucune.

### 68 — DSL-017 — M4 — Post-validation

**Demande :** Moniteurs de 24 pouces minimum à 200 euros maximum.

Sortie finale (chaîne extraite pour M2) :

~~~~text
```json
FIND monitor WHERE screen_inches >= 24 AND price <= 200
```
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 1218.507 / 1218.557 / 1216.505 |
| Tokens entrée / sortie / total | 1650 / 69 / 1719 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
```json
FIND monitor WHERE screen_inches >= 24 AND price <= 200
```
~~~~

Tokens entrée/sortie : 518/23 ; latence client : 383.382 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
```json
FIND monitor WHERE screen_inches >= 24 AND price <= 200
```
~~~~

Tokens entrée/sortie : 566/23 ; latence client : 442.649 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
```json
FIND monitor WHERE screen_inches >= 24 AND price <= 200
```
~~~~

Tokens entrée/sortie : 566/23 ; latence client : 390.474 ms ; erreur de génération : aucune.

### 69 — DSL-018 — M2 — JSON Schema

**Demande :** Moniteurs de plus de 24 pouces disponibles.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND monitor WHERE screen_inches > 24 AND stock > 0
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M003 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 499.378 / 501.405 / 499.378 |
| Tokens entrée / sortie / total | 529 / 28 / 557 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND monitor WHERE screen_inches > 24 AND stock > 0"
}
~~~~

Tokens entrée/sortie : 529/28 ; latence client : 499.378 ms ; erreur de génération : aucune.

### 70 — DSL-018 — M3 — GBNF

**Demande :** Moniteurs de plus de 24 pouces disponibles.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND monitor WHERE screen_inches > 24 AND stock > 0
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M003 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 309.778 / 315.203 / 309.778 |
| Tokens entrée / sortie / total | 513 / 16 / 529 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND monitor WHERE screen_inches > 24 AND stock > 0
~~~~

Tokens entrée/sortie : 513/16 ; latence client : 309.778 ms ; erreur de génération : aucune.

### 71 — DSL-018 — M4 — Post-validation

**Demande :** Moniteurs de plus de 24 pouces disponibles.

Sortie finale (chaîne extraite pour M2) :

~~~~text
```json
FIND monitor WHERE screen_inches > 24 AND stock > 0
```
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 1139.007 / 1139.075 / 1136.635 |
| Tokens entrée / sortie / total | 1631 / 63 / 1694 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
```json
FIND monitor WHERE screen_inches > 24 AND stock > 0
```
~~~~

Tokens entrée/sortie : 513/21 ; latence client : 359.438 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
```json
FIND monitor WHERE screen_inches > 24 AND stock > 0
```
~~~~

Tokens entrée/sortie : 559/21 ; latence client : 408.199 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
```json
FIND monitor WHERE screen_inches > 24 AND stock > 0
```
~~~~

Tokens entrée/sortie : 559/21 ; latence client : 368.997 ms ; erreur de génération : aucune.

### 72 — DSL-018 — M1 — Baseline

**Demande :** Moniteurs de plus de 24 pouces disponibles.

Sortie finale (chaîne extraite pour M2) :

~~~~text
```json
FIND monitor WHERE screen_inches > 24 AND stock > 0
```
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 394.462 / 396.347 / 394.462 |
| Tokens entrée / sortie / total | 513 / 21 / 534 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
```json
FIND monitor WHERE screen_inches > 24 AND stock > 0
```
~~~~

Tokens entrée/sortie : 513/21 ; latence client : 394.462 ms ; erreur de génération : aucune.

### 73 — DSL-019 — M3 — GBNF

**Demande :** Moniteurs de moins de 24 pouces.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND monitor WHERE screen_inches <= 24
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M001, M002 |
| Sémantique stricte / IDs exacts / équivalence | non / non / non |
| Score / précision / rappel / F1 | 0.333 / 0.500 / 1.000 / 0.667 |
| Latence moteur / durée commune / somme client (ms) | 229.197 / 232.160 / 229.197 |
| Tokens entrée / sortie / total | 512 / 11 / 523 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND monitor WHERE screen_inches <= 24
~~~~

Tokens entrée/sortie : 512/11 ; latence client : 229.197 ms ; erreur de génération : aucune.

### 74 — DSL-019 — M4 — Post-validation

**Demande :** Moniteurs de moins de 24 pouces.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND monitor WHERE screen_inches <= 24
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 609.501 / 609.533 / 607.338 |
| Tokens entrée / sortie / total | 1610 / 36 / 1646 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND monitor WHERE screen_inches <= 24
~~~~

Tokens entrée/sortie : 512/12 ; latence client : 179.540 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
Query: FIND monitor WHERE screen_inches <= 24
~~~~

Tokens entrée/sortie : 549/12 ; latence client : 247.718 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
Query: FIND monitor WHERE screen_inches <= 24
~~~~

Tokens entrée/sortie : 549/12 ; latence client : 180.080 ms ; erreur de génération : aucune.

### 75 — DSL-019 — M1 — Baseline

**Demande :** Moniteurs de moins de 24 pouces.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND monitor WHERE screen_inches <= 24
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 186.856 / 187.630 / 186.856 |
| Tokens entrée / sortie / total | 512 / 12 / 524 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND monitor WHERE screen_inches <= 24
~~~~

Tokens entrée/sortie : 512/12 ; latence client : 186.856 ms ; erreur de génération : aucune.

### 76 — DSL-019 — M2 — JSON Schema

**Demande :** Moniteurs de moins de 24 pouces.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND monitor WHERE screen_inches <= 24
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M001, M002 |
| Sémantique stricte / IDs exacts / équivalence | non / non / non |
| Score / précision / rappel / F1 | 0.333 / 0.500 / 1.000 / 0.667 |
| Latence moteur / durée commune / somme client (ms) | 376.587 / 379.970 / 376.587 |
| Tokens entrée / sortie / total | 528 / 23 / 551 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND monitor WHERE screen_inches <= 24"
}
~~~~

Tokens entrée/sortie : 528/23 ; latence client : 376.587 ms ; erreur de génération : aucune.

### 77 — DSL-020 — M4 — Post-validation

**Demande :** Moniteurs de 24 pouces exactement.

Sortie finale (chaîne extraite pour M2) :

~~~~text
```json
FIND monitor WHERE screen_inches = 24
```
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 868.732 / 868.770 / 865.647 |
| Tokens entrée / sortie / total | 1618 / 48 / 1666 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
```json
FIND monitor WHERE screen_inches = 24
```
~~~~

Tokens entrée/sortie : 512/16 ; latence client : 267.489 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
```json
FIND monitor WHERE screen_inches = 24
```
~~~~

Tokens entrée/sortie : 553/16 ; latence client : 331.918 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
```json
FIND monitor WHERE screen_inches = 24
```
~~~~

Tokens entrée/sortie : 553/16 ; latence client : 266.240 ms ; erreur de génération : aucune.

### 78 — DSL-020 — M1 — Baseline

**Demande :** Moniteurs de 24 pouces exactement.

Sortie finale (chaîne extraite pour M2) :

~~~~text
```json
FIND monitor WHERE screen_inches = 24
```
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 274.483 / 275.226 / 274.483 |
| Tokens entrée / sortie / total | 512 / 16 / 528 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
```json
FIND monitor WHERE screen_inches = 24
```
~~~~

Tokens entrée/sortie : 512/16 ; latence client : 274.483 ms ; erreur de génération : aucune.

### 79 — DSL-020 — M2 — JSON Schema

**Demande :** Moniteurs de 24 pouces exactement.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND monitor WHERE screen_inches = 24
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 410.098 / 412.436 / 410.098 |
| Tokens entrée / sortie / total | 528 / 23 / 551 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND monitor WHERE screen_inches = 24"
}
~~~~

Tokens entrée/sortie : 528/23 ; latence client : 410.098 ms ; erreur de génération : aucune.

### 80 — DSL-020 — M3 — GBNF

**Demande :** Moniteurs de 24 pouces exactement.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND monitor WHERE screen_inches = 24
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 201.689 / 202.532 / 201.689 |
| Tokens entrée / sortie / total | 512 / 11 / 523 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND monitor WHERE screen_inches = 24
~~~~

Tokens entrée/sortie : 512/11 ; latence client : 201.689 ms ; erreur de génération : aucune.

### 81 — DSL-021 — M1 — Baseline

**Demande :** Moniteurs à 149.99 euros maximum.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND monitor WHERE price <= 149.99
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 251.496 / 252.204 / 251.496 |
| Tokens entrée / sortie / total | 514 / 15 / 529 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND monitor WHERE price <= 149.99
~~~~

Tokens entrée/sortie : 514/15 ; latence client : 251.496 ms ; erreur de génération : aucune.

### 82 — DSL-021 — M2 — JSON Schema

**Demande :** Moniteurs à 149.99 euros maximum.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND monitor WHERE price <= 149.99
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M001 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 425.065 / 427.258 / 425.065 |
| Tokens entrée / sortie / total | 530 / 26 / 556 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND monitor WHERE price <= 149.99"
}
~~~~

Tokens entrée/sortie : 530/26 ; latence client : 425.065 ms ; erreur de génération : aucune.

### 83 — DSL-021 — M3 — GBNF

**Demande :** Moniteurs à 149.99 euros maximum.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND monitor WHERE price <= 149.99
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M001 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 253.587 / 257.036 / 253.587 |
| Tokens entrée / sortie / total | 514 / 14 / 528 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND monitor WHERE price <= 149.99
~~~~

Tokens entrée/sortie : 514/14 ; latence client : 253.587 ms ; erreur de génération : aucune.

### 84 — DSL-021 — M4 — Post-validation

**Demande :** Moniteurs à 149.99 euros maximum.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND monitor WHERE price <= 149.99
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 733.729 / 733.773 / 731.381 |
| Tokens entrée / sortie / total | 1622 / 45 / 1667 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND monitor WHERE price <= 149.99
~~~~

Tokens entrée/sortie : 514/15 ; latence client : 217.130 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
Query: FIND monitor WHERE price <= 149.99
~~~~

Tokens entrée/sortie : 554/15 ; latence client : 292.534 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
Query: FIND monitor WHERE price <= 149.99
~~~~

Tokens entrée/sortie : 554/15 ; latence client : 221.716 ms ; erreur de génération : aucune.

### 85 — DSL-022 — M2 — JSON Schema

**Demande :** Moniteurs de 40 pouces minimum.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND monitor WHERE screen_inches >= 40
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | aucun ([]) |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 379.964 / 383.799 / 379.964 |
| Tokens entrée / sortie / total | 527 / 23 / 550 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND monitor WHERE screen_inches >= 40"
}
~~~~

Tokens entrée/sortie : 527/23 ; latence client : 379.964 ms ; erreur de génération : aucune.

### 86 — DSL-022 — M3 — GBNF

**Demande :** Moniteurs de 40 pouces minimum.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND monitor WHERE screen_inches >= 40
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | aucun ([]) |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 180.808 / 184.099 / 180.808 |
| Tokens entrée / sortie / total | 511 / 11 / 522 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND monitor WHERE screen_inches >= 40
~~~~

Tokens entrée/sortie : 511/11 ; latence client : 180.808 ms ; erreur de génération : aucune.

### 87 — DSL-022 — M4 — Post-validation

**Demande :** Moniteurs de 40 pouces minimum.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND monitor WHERE screen_inches >= 40
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 605.011 / 605.041 / 603.201 |
| Tokens entrée / sortie / total | 1607 / 36 / 1643 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND monitor WHERE screen_inches >= 40
~~~~

Tokens entrée/sortie : 511/12 ; latence client : 175.816 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
Query: FIND monitor WHERE screen_inches >= 40
~~~~

Tokens entrée/sortie : 548/12 ; latence client : 239.221 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
Query: FIND monitor WHERE screen_inches >= 40
~~~~

Tokens entrée/sortie : 548/12 ; latence client : 188.164 ms ; erreur de génération : aucune.

### 88 — DSL-022 — M1 — Baseline

**Demande :** Moniteurs de 40 pouces minimum.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND monitor WHERE screen_inches >= 40
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 209.935 / 210.168 / 209.935 |
| Tokens entrée / sortie / total | 511 / 12 / 523 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND monitor WHERE screen_inches >= 40
~~~~

Tokens entrée/sortie : 511/12 ; latence client : 209.935 ms ; erreur de génération : aucune.

### 89 — DSL-023 — M3 — GBNF

**Demande :** Claviers à 50 euros maximum.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND keyboard WHERE price <= 50
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | K001, K002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 206.428 / 207.166 / 206.428 |
| Tokens entrée / sortie / total | 510 / 10 / 520 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND keyboard WHERE price <= 50
~~~~

Tokens entrée/sortie : 510/10 ; latence client : 206.428 ms ; erreur de génération : aucune.

### 90 — DSL-023 — M4 — Post-validation

**Demande :** Claviers à 50 euros maximum.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND keyboard WHERE price <= 50
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 655.651 / 655.667 / 655.030 |
| Tokens entrée / sortie / total | 1602 / 33 / 1635 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND keyboard WHERE price <= 50
~~~~

Tokens entrée/sortie : 510/11 ; latence client : 181.223 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
Query: FIND keyboard WHERE price <= 50
~~~~

Tokens entrée/sortie : 546/11 ; latence client : 264.663 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
Query: FIND keyboard WHERE price <= 50
~~~~

Tokens entrée/sortie : 546/11 ; latence client : 209.145 ms ; erreur de génération : aucune.

### 91 — DSL-023 — M1 — Baseline

**Demande :** Claviers à 50 euros maximum.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND keyboard WHERE price <= 50
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 220.240 / 220.553 / 220.240 |
| Tokens entrée / sortie / total | 510 / 11 / 521 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND keyboard WHERE price <= 50
~~~~

Tokens entrée/sortie : 510/11 ; latence client : 220.240 ms ; erreur de génération : aucune.

### 92 — DSL-023 — M2 — JSON Schema

**Demande :** Claviers à 50 euros maximum.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND keyboard WHERE price <= 50
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | K001, K002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 473.789 / 474.812 / 473.789 |
| Tokens entrée / sortie / total | 526 / 22 / 548 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND keyboard WHERE price <= 50"
}
~~~~

Tokens entrée/sortie : 526/22 ; latence client : 473.789 ms ; erreur de génération : aucune.

### 93 — DSL-024 — M4 — Post-validation

**Demande :** Claviers à plus de 20 euros et moins de 90 euros.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND keyboard WHERE price >= 20 AND price <= 90
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 994.277 / 994.336 / 992.618 |
| Tokens entrée / sortie / total | 1638 / 51 / 1689 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND keyboard WHERE price > 20 AND price < 90
~~~~

Tokens entrée/sortie : 518/17 ; latence client : 373.648 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
Query: FIND keyboard WHERE price >= 20 AND price <= 90
~~~~

Tokens entrée/sortie : 560/17 ; latence client : 319.633 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
Query: FIND keyboard WHERE price >= 20 AND price <= 90
~~~~

Tokens entrée/sortie : 560/17 ; latence client : 299.337 ms ; erreur de génération : aucune.

### 94 — DSL-024 — M1 — Baseline

**Demande :** Claviers à plus de 20 euros et moins de 90 euros.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND keyboard WHERE price > 20 AND price < 90
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 261.147 / 261.908 / 261.147 |
| Tokens entrée / sortie / total | 518 / 17 / 535 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND keyboard WHERE price > 20 AND price < 90
~~~~

Tokens entrée/sortie : 518/17 ; latence client : 261.147 ms ; erreur de génération : aucune.

### 95 — DSL-024 — M2 — JSON Schema

**Demande :** Claviers à plus de 20 euros et moins de 90 euros.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND keyboard WHERE price > 20 AND price < 90
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | K002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 440.030 / 442.865 / 440.030 |
| Tokens entrée / sortie / total | 534 / 28 / 562 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND keyboard WHERE price > 20 AND price < 90"
}
~~~~

Tokens entrée/sortie : 534/28 ; latence client : 440.030 ms ; erreur de génération : aucune.

### 96 — DSL-024 — M3 — GBNF

**Demande :** Claviers à plus de 20 euros et moins de 90 euros.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND keyboard WHERE price > 20 AND price < 90
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | K002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 269.202 / 273.159 / 269.202 |
| Tokens entrée / sortie / total | 518 / 16 / 534 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND keyboard WHERE price > 20 AND price < 90
~~~~

Tokens entrée/sortie : 518/16 ; latence client : 269.202 ms ; erreur de génération : aucune.

### 97 — DSL-025 — M1 — Baseline

**Demande :** Claviers avec un stock supérieur ou égal à 10.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND keyboard WHERE stock >= 10
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 216.280 / 216.472 / 216.280 |
| Tokens entrée / sortie / total | 515 / 11 / 526 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND keyboard WHERE stock >= 10
~~~~

Tokens entrée/sortie : 515/11 ; latence client : 216.280 ms ; erreur de génération : aucune.

### 98 — DSL-025 — M2 — JSON Schema

**Demande :** Claviers avec un stock supérieur ou égal à 10.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND keyboard WHERE stock >= 10
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | K001, K002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 366.267 / 369.769 / 366.267 |
| Tokens entrée / sortie / total | 531 / 22 / 553 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND keyboard WHERE stock >= 10"
}
~~~~

Tokens entrée/sortie : 531/22 ; latence client : 366.267 ms ; erreur de génération : aucune.

### 99 — DSL-025 — M3 — GBNF

**Demande :** Claviers avec un stock supérieur ou égal à 10.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND keyboard WHERE stock >= 10
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | K001, K002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 200.321 / 203.083 / 200.321 |
| Tokens entrée / sortie / total | 515 / 10 / 525 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND keyboard WHERE stock >= 10
~~~~

Tokens entrée/sortie : 515/10 ; latence client : 200.321 ms ; erreur de génération : aucune.

### 100 — DSL-025 — M4 — Post-validation

**Demande :** Claviers avec un stock supérieur ou égal à 10.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND keyboard WHERE stock >= 10
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 634.570 / 634.618 / 632.350 |
| Tokens entrée / sortie / total | 1617 / 33 / 1650 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND keyboard WHERE stock >= 10
~~~~

Tokens entrée/sortie : 515/11 ; latence client : 186.266 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
Query: FIND keyboard WHERE stock >= 10
~~~~

Tokens entrée/sortie : 551/11 ; latence client : 256.568 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
Query: FIND keyboard WHERE stock >= 10
~~~~

Tokens entrée/sortie : 551/11 ; latence client : 189.515 ms ; erreur de génération : aucune.

### 101 — DSL-026 — M2 — JSON Schema

**Demande :** Souris disponibles à 30 euros maximum.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND mouse WHERE stock > 0 AND price <= 30
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | S001, S002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 507.584 / 510.832 / 507.584 |
| Tokens entrée / sortie / total | 527 / 27 / 554 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND mouse WHERE stock > 0 AND price <= 30"
}
~~~~

Tokens entrée/sortie : 527/27 ; latence client : 507.584 ms ; erreur de génération : aucune.

### 102 — DSL-026 — M3 — GBNF

**Demande :** Souris disponibles à 30 euros maximum.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND mouse WHERE stock > 0 AND price <= 30
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | S001, S002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 304.892 / 308.030 / 304.892 |
| Tokens entrée / sortie / total | 511 / 15 / 526 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND mouse WHERE stock > 0 AND price <= 30
~~~~

Tokens entrée/sortie : 511/15 ; latence client : 304.892 ms ; erreur de génération : aucune.

### 103 — DSL-026 — M4 — Post-validation

**Demande :** Souris disponibles à 30 euros maximum.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND mouse WHERE stock > 0 AND price <= 30
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 878.412 / 878.456 / 876.378 |
| Tokens entrée / sortie / total | 1615 / 48 / 1663 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND mouse WHERE stock > 0 AND price <= 30
~~~~

Tokens entrée/sortie : 511/16 ; latence client : 287.857 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
Query: FIND mouse WHERE stock > 0 AND price <= 30
~~~~

Tokens entrée/sortie : 552/16 ; latence client : 324.149 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
Query: FIND mouse WHERE stock > 0 AND price <= 30
~~~~

Tokens entrée/sortie : 552/16 ; latence client : 264.371 ms ; erreur de génération : aucune.

### 104 — DSL-026 — M1 — Baseline

**Demande :** Souris disponibles à 30 euros maximum.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND mouse WHERE stock > 0 AND price <= 30
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 289.745 / 290.088 / 289.745 |
| Tokens entrée / sortie / total | 511 / 16 / 527 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND mouse WHERE stock > 0 AND price <= 30
~~~~

Tokens entrée/sortie : 511/16 ; latence client : 289.745 ms ; erreur de génération : aucune.

### 105 — DSL-027 — M3 — GBNF

**Demande :** Souris à un prix différent de 25 euros.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND mouse WHERE price != 25
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | S001, S003 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 234.627 / 237.977 / 234.627 |
| Tokens entrée / sortie / total | 513 / 10 / 523 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND mouse WHERE price != 25
~~~~

Tokens entrée/sortie : 513/10 ; latence client : 234.627 ms ; erreur de génération : aucune.

### 106 — DSL-027 — M4 — Post-validation

**Demande :** Souris à un prix différent de 25 euros.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND mouse WHERE price != 25
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 566.623 / 566.655 / 565.323 |
| Tokens entrée / sortie / total | 1611 / 33 / 1644 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND mouse WHERE price != 25
~~~~

Tokens entrée/sortie : 513/11 ; latence client : 165.322 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
Query: FIND mouse WHERE price != 25
~~~~

Tokens entrée/sortie : 549/11 ; latence client : 231.929 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
Query: FIND mouse WHERE price != 25
~~~~

Tokens entrée/sortie : 549/11 ; latence client : 168.073 ms ; erreur de génération : aucune.

### 107 — DSL-027 — M1 — Baseline

**Demande :** Souris à un prix différent de 25 euros.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND mouse WHERE price != 25
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 180.430 / 181.159 / 180.430 |
| Tokens entrée / sortie / total | 513 / 11 / 524 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND mouse WHERE price != 25
~~~~

Tokens entrée/sortie : 513/11 ; latence client : 180.430 ms ; erreur de génération : aucune.

### 108 — DSL-027 — M2 — JSON Schema

**Demande :** Souris à un prix différent de 25 euros.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND mouse WHERE price != 25
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | S001, S003 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 364.864 / 368.437 / 364.864 |
| Tokens entrée / sortie / total | 529 / 22 / 551 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND mouse WHERE price != 25"
}
~~~~

Tokens entrée/sortie : 529/22 ; latence client : 364.864 ms ; erreur de génération : aucune.

### 109 — DSL-028 — M4 — Post-validation

**Demande :** Souris à moins de 10 euros ou à plus de 50 euros.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND mouse WHERE price < 10 OR price > 50
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 953.927 / 953.993 / 951.925 |
| Tokens entrée / sortie / total | 1641 / 51 / 1692 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND mouse WHERE price < 10 OR price > 50
~~~~

Tokens entrée/sortie : 519/17 ; latence client : 332.485 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
Query: FIND mouse WHERE price < 10 OR price > 50
~~~~

Tokens entrée/sortie : 561/17 ; latence client : 367.123 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
Query: FIND mouse WHERE price < 10 OR price > 50
~~~~

Tokens entrée/sortie : 561/17 ; latence client : 252.316 ms ; erreur de génération : aucune.

### 110 — DSL-028 — M1 — Baseline

**Demande :** Souris à moins de 10 euros ou à plus de 50 euros.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND mouse WHERE price < 10 OR price > 50
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 258.415 / 259.502 / 258.415 |
| Tokens entrée / sortie / total | 519 / 17 / 536 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND mouse WHERE price < 10 OR price > 50
~~~~

Tokens entrée/sortie : 519/17 ; latence client : 258.415 ms ; erreur de génération : aucune.

### 111 — DSL-028 — M2 — JSON Schema

**Demande :** Souris à moins de 10 euros ou à plus de 50 euros.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND mouse WHERE price < 10 OR price > 50
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | aucun ([]) |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 467.613 / 471.794 / 467.613 |
| Tokens entrée / sortie / total | 535 / 28 / 563 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND mouse WHERE price < 10 OR price > 50"
}
~~~~

Tokens entrée/sortie : 535/28 ; latence client : 467.613 ms ; erreur de génération : aucune.

### 112 — DSL-028 — M3 — GBNF

**Demande :** Souris à moins de 10 euros ou à plus de 50 euros.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND mouse WHERE price < 10 OR price > 50
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | aucun ([]) |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 266.283 / 270.813 / 266.283 |
| Tokens entrée / sortie / total | 519 / 16 / 535 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND mouse WHERE price < 10 OR price > 50
~~~~

Tokens entrée/sortie : 519/16 ; latence client : 266.283 ms ; erreur de génération : aucune.

### 113 — DSL-029 — M1 — Baseline

**Demande :** Moniteurs avec connexion USB-C.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND monitor WHERE usb_c = 1
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | unsupported |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | N/D / N/D / N/D |
| Score / précision / rappel / F1 | N/D / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 203.548 / 204.188 / 203.548 |
| Tokens entrée / sortie / total | 508 / 11 / 519 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND monitor WHERE usb_c = 1
~~~~

Tokens entrée/sortie : 508/11 ; latence client : 203.548 ms ; erreur de génération : aucune.

### 114 — DSL-029 — M2 — JSON Schema

**Demande :** Moniteurs avec connexion USB-C.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND monitor WHERE stock > 0 AND (price <= 177 OR screen_inches >= 29) AND (usb_c_support = true OR usb_c_support = false)
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | unsupported |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | N/D / N/D / N/D |
| Score / précision / rappel / F1 | N/D / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 885.287 / 887.090 / 885.287 |
| Tokens entrée / sortie / total | 524 / 50 / 574 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND monitor WHERE stock > 0 AND (price <= 177 OR screen_inches >= 29) AND (usb_c_support = true OR usb_c_support = false)"
}
~~~~

Tokens entrée/sortie : 524/50 ; latence client : 885.287 ms ; erreur de génération : aucune.

### 115 — DSL-029 — M3 — GBNF

**Demande :** Moniteurs avec connexion USB-C.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND monitor WHERE stock > 0 AND screen_inches >= 12 AND price <= 500 AND ram_gb >= 8 AND storage_gb >= 25
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | unsupported |
| Syntaxe / contraintes / validité opérationnelle | oui / non / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | N/D / N/D / N/D |
| Score / précision / rappel / F1 | N/D / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 668.996 / 673.998 / 668.996 |
| Tokens entrée / sortie / total | 508 / 36 / 544 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | A field is incompatible with the selected category. |

Tentative 1, sortie brute :

~~~~text
FIND monitor WHERE stock > 0 AND screen_inches >= 12 AND price <= 500 AND ram_gb >= 8 AND storage_gb >= 25
~~~~

Tokens entrée/sortie : 508/36 ; latence client : 668.996 ms ; erreur de génération : aucune.

### 116 — DSL-029 — M4 — Post-validation

**Demande :** Moniteurs avec connexion USB-C.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND monitor WHERE usb_c = 1
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | unsupported |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | N/D / N/D / N/D |
| Score / précision / rappel / F1 | N/D / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 566.429 / 566.459 / 564.310 |
| Tokens entrée / sortie / total | 1596 / 33 / 1629 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND monitor WHERE usb_c = 1
~~~~

Tokens entrée/sortie : 508/11 ; latence client : 170.437 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
Query: FIND monitor WHERE usb_c = 1
~~~~

Tokens entrée/sortie : 544/11 ; latence client : 226.633 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
Query: FIND monitor WHERE usb_c = 1
~~~~

Tokens entrée/sortie : 544/11 ; latence client : 167.239 ms ; erreur de génération : aucune.

### 117 — DSL-030 — M2 — JSON Schema

**Demande :** Je veux un ordinateur pas cher.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND category WHERE price <= 100
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | unsupported |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | N/D / N/D / N/D |
| Score / précision / rappel / F1 | N/D / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 412.462 / 413.379 / 412.462 |
| Tokens entrée / sortie / total | 526 / 23 / 549 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
{
  "query": "FIND category WHERE price <= 100"
}
~~~~

Tokens entrée/sortie : 526/23 ; latence client : 412.462 ms ; erreur de génération : aucune.

### 118 — DSL-030 — M3 — GBNF

**Demande :** Je veux un ordinateur pas cher.

Sortie finale (chaîne extraite pour M2) :

~~~~text
FIND laptop WHERE price <= 100
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | unsupported |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | N/D / N/D / N/D |
| Score / précision / rappel / F1 | N/D / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 234.124 / 236.138 / 234.124 |
| Tokens entrée / sortie / total | 510 / 11 / 521 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND laptop WHERE price <= 100
~~~~

Tokens entrée/sortie : 510/11 ; latence client : 234.124 ms ; erreur de génération : aucune.

### 119 — DSL-030 — M4 — Post-validation

**Demande :** Je veux un ordinateur pas cher.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND category WHERE price <= 100
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | unsupported |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | N/D / N/D / N/D |
| Score / précision / rappel / F1 | N/D / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 610.808 / 610.849 / 608.484 |
| Tokens entrée / sortie / total | 1604 / 36 / 1640 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND category WHERE price <= 100
~~~~

Tokens entrée/sortie : 510/12 ; latence client : 180.441 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
Query: FIND category WHERE price <= 100
~~~~

Tokens entrée/sortie : 547/12 ; latence client : 244.543 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
Query: FIND category WHERE price <= 100
~~~~

Tokens entrée/sortie : 547/12 ; latence client : 183.500 ms ; erreur de génération : aucune.

### 120 — DSL-030 — M1 — Baseline

**Demande :** Je veux un ordinateur pas cher.

Sortie finale (chaîne extraite pour M2) :

~~~~text
Query: FIND category WHERE price <= 100
~~~~

| Mesure | Valeur |
|---|---|
| Statut d’évaluation | unsupported |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | N/D / N/D / N/D |
| Score / précision / rappel / F1 | N/D / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 181.405 / 182.242 / 181.405 |
| Tokens entrée / sortie / total | 510 / 12 / 522 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND category WHERE price <= 100
~~~~

Tokens entrée/sortie : 510/12 ; latence client : 181.405 ms ; erreur de génération : aucune.
