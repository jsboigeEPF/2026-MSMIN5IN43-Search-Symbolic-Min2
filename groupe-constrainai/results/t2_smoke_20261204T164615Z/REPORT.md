# Résultats réels T2 — t2_smoke_20261204T164615Z

24 évaluations terminées sur 24 prévues ; 36 appels au modèle en incluant les retries. Toutes les sorties sont conservées. Les mesures exactes et les prompts transmis sont dans les journaux JSON ; les valeurs de ce document sont arrondies.

Le serveur annonce Qwen2.5-1.5B-Instruct Q4_K_M. Température 0, graine 42, limite 512 tokens, timeout 120 s. M4 est limité à trois tentatives. Aucun échauffement ni réglage de cache, aucune modification des interfaces communes, grammaires, schéma, validateur ou références. Le prompt est archivé dans `prompt_template.txt`, et la version du script exécutée dans `runner_source.py` (archive de traçabilité, pas un second moteur).

La durée commune est mesurée autour de `GenerationEngine.run`, validation opérationnelle comprise. La latence propre au moteur est différente : M1–M3 mesurent le client HTTP ; M4 mesure sa boucle complète. L’évaluation de référence et les écritures des journaux sont exclues de la durée commune. Les tokens M4 cumulent toutes les tentatives. Les erreurs et métriques indisponibles restent explicites.

## Recherches prises en charge

| Méthode | Cas | Syntaxe | Opérationnel | Sémantique stricte | IDs exacts | Équivalence | Score moyen | Précision (n) | Rappel (n) | F1 (n) | Tokens E / S / total | Durée commune moy. ms | Appels |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| M1 — Baseline | 6 | 0 | 0 | 0 | 0 | 0 | 0.000 | N/D (0) | N/D (0) | N/D (0) | 3094 / 108 / 3202 | 543.853 | 6 |
| M2 — JSON Schema | 6 | 2 | 2 | 2 | 2 | 2 | 0.333 | 1.000 (2) | 1.000 (2) | 1.000 (2) | 3190 / 162 / 3352 | 476.603 | 6 |
| M3 — GBNF | 6 | 6 | 6 | 4 | 4 | 4 | 0.667 | 0.667 (6) | 0.667 (6) | 0.667 (6) | 3094 / 90 / 3184 | 288.721 | 6 |
| M4 — Post-validation | 6 | 0 | 0 | 0 | 0 | 0 | 0.000 | N/D (0) | N/D (0) | N/D (0) | 9798 / 324 / 10122 | 960.892 | 18 |

Les moyennes de précision, rappel et F1 portent uniquement sur les sorties exécutables ; leur dénominateur est indiqué entre parenthèses. Le score moyen inclut les sorties invalides avec score 0. Une sortie invalide n’est pas assimilée à une recherche donnant zéro produit.

## Détail de toutes les générations

### 1 — DSL-002 — M1 — Baseline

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
| Latence moteur / durée commune / somme client (ms) | 1529.731 / 1567.022 / 1529.731 |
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

Tokens entrée/sortie : 507/9 ; latence client : 1529.731 ms ; erreur de génération : aucune.

### 2 — DSL-002 — M2 — JSON Schema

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
| Latence moteur / durée commune / somme client (ms) | 342.178 / 342.928 / 342.178 |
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

Tokens entrée/sortie : 523/16 ; latence client : 342.178 ms ; erreur de génération : aucune.

### 3 — DSL-002 — M3 — GBNF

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
| Latence moteur / durée commune / somme client (ms) | 91.320 / 92.589 / 91.320 |
| Tokens entrée / sortie / total | 507 / 4 / 511 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND monitor
~~~~

Tokens entrée/sortie : 507/4 ; latence client : 91.320 ms ; erreur de génération : aucune.

### 4 — DSL-002 — M4 — Post-validation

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
| Latence moteur / durée commune / somme client (ms) | 509.763 / 509.779 / 508.074 |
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

Tokens entrée/sortie : 507/9 ; latence client : 142.461 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
```json
FIND monitor
```
~~~~

Tokens entrée/sortie : 541/9 ; latence client : 208.717 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
```json
FIND monitor
```
~~~~

Tokens entrée/sortie : 541/9 ; latence client : 156.896 ms ; erreur de génération : aucune.

### 5 — DSL-005 — M2 — JSON Schema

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
| Latence moteur / durée commune / somme client (ms) | 419.147 / 420.799 / 419.147 |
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

Tokens entrée/sortie : 526/23 ; latence client : 419.147 ms ; erreur de génération : aucune.

### 6 — DSL-005 — M3 — GBNF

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
| Latence moteur / durée commune / somme client (ms) | 242.450 / 246.344 / 242.450 |
| Tokens entrée / sortie / total | 510 / 11 / 521 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND laptop WHERE price <= 800
~~~~

Tokens entrée/sortie : 510/11 ; latence client : 242.450 ms ; erreur de génération : aucune.

### 7 — DSL-005 — M4 — Post-validation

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
| Latence moteur / durée commune / somme client (ms) | 675.742 / 675.781 / 673.799 |
| Tokens entrée / sortie / total | 1604 / 36 / 1640 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND category WHERE price <= 800
~~~~

Tokens entrée/sortie : 510/12 ; latence client : 198.026 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
Query: FIND category WHERE price <= 800
~~~~

Tokens entrée/sortie : 547/12 ; latence client : 270.348 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
Query: FIND category WHERE price <= 800
~~~~

Tokens entrée/sortie : 547/12 ; latence client : 205.426 ms ; erreur de génération : aucune.

### 8 — DSL-005 — M1 — Baseline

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
| Latence moteur / durée commune / somme client (ms) | 223.741 / 224.337 / 223.741 |
| Tokens entrée / sortie / total | 510 / 12 / 522 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND category WHERE price <= 800
~~~~

Tokens entrée/sortie : 510/12 ; latence client : 223.741 ms ; erreur de génération : aucune.

### 9 — DSL-006 — M3 — GBNF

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
| Latence moteur / durée commune / somme client (ms) | 436.135 / 442.512 / 436.135 |
| Tokens entrée / sortie / total | 521 / 23 / 544 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND laptop WHERE stock > 0 AND ram_gb >= 16 AND price <= 800
~~~~

Tokens entrée/sortie : 521/23 ; latence client : 436.135 ms ; erreur de génération : aucune.

### 10 — DSL-006 — M4 — Post-validation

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
| Latence moteur / durée commune / somme client (ms) | 1464.140 / 1464.173 / 1461.719 |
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

Tokens entrée/sortie : 521/28 ; latence client : 453.518 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
```json
FIND category WHERE stock > 0 AND price <= 800 AND ram_gb >= 16
```
~~~~

Tokens entrée/sortie : 574/28 ; latence client : 534.482 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
```json
FIND category WHERE stock > 0 AND price <= 800 AND ram_gb >= 16
```
~~~~

Tokens entrée/sortie : 574/28 ; latence client : 473.720 ms ; erreur de génération : aucune.

### 11 — DSL-006 — M1 — Baseline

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
| Latence moteur / durée commune / somme client (ms) | 450.147 / 450.861 / 450.147 |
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

Tokens entrée/sortie : 521/28 ; latence client : 450.147 ms ; erreur de génération : aucune.

### 12 — DSL-006 — M2 — JSON Schema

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
| Latence moteur / durée commune / somme client (ms) | 618.484 / 619.179 / 618.484 |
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

Tokens entrée/sortie : 537/35 ; latence client : 618.484 ms ; erreur de génération : aucune.

### 13 — DSL-015 — M4 — Post-validation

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
| Latence moteur / durée commune / somme client (ms) | 1268.710 / 1268.761 / 1266.404 |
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

Tokens entrée/sortie : 521/23 ; latence client : 432.277 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
```json
FIND category WHERE price <= 500 AND ram_gb >= 32
```
~~~~

Tokens entrée/sortie : 569/23 ; latence client : 463.030 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
```json
FIND category WHERE price <= 500 AND ram_gb >= 32
```
~~~~

Tokens entrée/sortie : 569/23 ; latence client : 371.098 ms ; erreur de génération : aucune.

### 14 — DSL-015 — M1 — Baseline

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
| Latence moteur / durée commune / somme client (ms) | 385.858 / 386.529 / 385.858 |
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

Tokens entrée/sortie : 521/23 ; latence client : 385.858 ms ; erreur de génération : aucune.

### 15 — DSL-015 — M2 — JSON Schema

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
| Latence moteur / durée commune / somme client (ms) | 554.816 / 555.539 / 554.816 |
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

Tokens entrée/sortie : 537/30 ; latence client : 554.816 ms ; erreur de génération : aucune.

### 16 — DSL-015 — M3 — GBNF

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
| Latence moteur / durée commune / somme client (ms) | 335.762 / 340.216 / 335.762 |
| Tokens entrée / sortie / total | 521 / 18 / 539 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND laptop WHERE price <= 500 AND ram_gb >= 32
~~~~

Tokens entrée/sortie : 521/18 ; latence client : 335.762 ms ; erreur de génération : aucune.

### 17 — DSL-016 — M1 — Baseline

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
| Latence moteur / durée commune / somme client (ms) | 395.506 / 396.291 / 395.506 |
| Tokens entrée / sortie / total | 524 / 24 / 548 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND category WHERE price <= 350 AND ram_gb >= 32 AND stock > 0
~~~~

Tokens entrée/sortie : 524/24 ; latence client : 395.506 ms ; erreur de génération : aucune.

### 18 — DSL-016 — M2 — JSON Schema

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
| Latence moteur / durée commune / somme client (ms) | 540.153 / 541.017 / 540.153 |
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

Tokens entrée/sortie : 540/35 ; latence client : 540.153 ms ; erreur de génération : aucune.

### 19 — DSL-016 — M3 — GBNF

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
| Latence moteur / durée commune / somme client (ms) | 375.322 / 383.155 / 375.322 |
| Tokens entrée / sortie / total | 524 / 23 / 547 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND laptop WHERE price <= 350 AND ram_gb >= 32 AND stock > 0
~~~~

Tokens entrée/sortie : 524/23 ; latence client : 375.322 ms ; erreur de génération : aucune.

### 20 — DSL-016 — M4 — Post-validation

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
| Latence moteur / durée commune / somme client (ms) | 1139.303 / 1139.340 / 1137.141 |
| Tokens entrée / sortie / total | 1670 / 72 / 1742 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND category WHERE price <= 350 AND ram_gb >= 32 AND stock > 0
~~~~

Tokens entrée/sortie : 524/24 ; latence client : 374.789 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
Query: FIND category WHERE price <= 350 AND ram_gb >= 32 AND stock > 0
~~~~

Tokens entrée/sortie : 573/24 ; latence client : 415.812 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
Query: FIND category WHERE price <= 350 AND ram_gb >= 32 AND stock > 0
~~~~

Tokens entrée/sortie : 573/24 ; latence client : 346.539 ms ; erreur de génération : aucune.

### 21 — DSL-022 — M2 — JSON Schema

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
| Latence moteur / durée commune / somme client (ms) | 377.835 / 380.154 / 377.835 |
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

Tokens entrée/sortie : 527/23 ; latence client : 377.835 ms ; erreur de génération : aucune.

### 22 — DSL-022 — M3 — GBNF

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
| Latence moteur / durée commune / somme client (ms) | 225.654 / 227.508 / 225.654 |
| Tokens entrée / sortie / total | 511 / 11 / 522 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | aucune |

Tentative 1, sortie brute :

~~~~text
FIND monitor WHERE screen_inches >= 40
~~~~

Tokens entrée/sortie : 511/11 ; latence client : 225.654 ms ; erreur de génération : aucune.

### 23 — DSL-022 — M4 — Post-validation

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
| Latence moteur / durée commune / somme client (ms) | 707.444 / 707.516 / 705.634 |
| Tokens entrée / sortie / total | 1607 / 36 / 1643 |
| Tentatives | 3 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND monitor WHERE screen_inches >= 40
~~~~

Tokens entrée/sortie : 511/12 ; latence client : 212.665 ms ; erreur de génération : aucune.

Tentative 2, sortie brute :

~~~~text
Query: FIND monitor WHERE screen_inches >= 40
~~~~

Tokens entrée/sortie : 548/12 ; latence client : 283.432 ms ; erreur de génération : aucune.

Tentative 3, sortie brute :

~~~~text
Query: FIND monitor WHERE screen_inches >= 40
~~~~

Tokens entrée/sortie : 548/12 ; latence client : 209.537 ms ; erreur de génération : aucune.

### 24 — DSL-022 — M1 — Baseline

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
| Latence moteur / durée commune / somme client (ms) | 237.290 / 238.080 / 237.290 |
| Tokens entrée / sortie / total | 511 / 12 / 523 |
| Tentatives | 1 |
| Audit de mesure | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1, sortie brute :

~~~~text
Query: FIND monitor WHERE screen_inches >= 40
~~~~

Tokens entrée/sortie : 511/12 ; latence client : 237.290 ms ; erreur de génération : aucune.
