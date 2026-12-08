# T2 — Prompt V3 — t2_smoke_20261204T171843Z

24 évaluations sur 24 prévues, 24 appels réels. Toutes les tentatives sont conservées. Les JSON contiennent la précision complète ; les durées ci-dessous sont arrondies.

Le modèle et ses paramètres sont ceux des séries précédentes : Qwen2.5-1.5B-Instruct Q4_K_M, température 0, graine 42, limite 512 tokens, timeout 120 s. M4 est limité à trois tentatives. Aucune normalisation ou réparation de réponse n’est appliquée. Les erreurs de génération interrompent M4 conformément au moteur existant.

Le script utilise GenerationEngine avec validate ; les références sont retirées des entrées. L’évaluation de référence attend la dernière génération de la série. La durée commune inclut validation et extraction M2, mais exclut évaluation de référence et écritures. Les latences natives restent disponibles : client HTTP pour M1–M3, boucle complète pour M4. Les tokens sont cumulés sur les tentatives.

## Synthèse des recherches prises en charge

| Méthode | Cas | Syntaxe | Opérationnel | Sémantique stricte | IDs exacts | Équivalence | Score moyen | Précision (n) | Rappel (n) | F1 (n) | Tokens E / S / total | Durée commune moy. ms | Appels |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| M1 — Baseline | 6 | 6 | 6 | 5 | 5 | 5 | 0.833 | 0.833 (6) | 0.833 (6) | 0.833 (6) | 3190 / 90 / 3280 | 501.757 | 6 |
| M2 — JSON Schema | 6 | 4 | 4 | 4 | 4 | 4 | 0.667 | 1.000 (4) | 1.000 (4) | 1.000 (4) | 3286 / 158 / 3444 | 500.501 | 6 |
| M3 — GBNF | 6 | 6 | 6 | 5 | 5 | 5 | 0.833 | 0.833 (6) | 0.833 (6) | 0.833 (6) | 3190 / 90 / 3280 | 272.833 | 6 |
| M4 — Post-validation | 6 | 6 | 6 | 5 | 5 | 5 | 0.833 | 0.833 (6) | 0.833 (6) | 0.833 (6) | 3190 / 90 / 3280 | 272.519 | 6 |

Les dénominateurs de précision/rappel/F1 concernent les sorties exécutables. Une sortie inexécutable n’est pas assimilée à un ensemble vide. Les clarifications ne participent pas aux scores des recherches.

## Toutes les générations

### 1 — DSL-002 — M1 — Baseline

Demande : Tous les moniteurs.

Sortie finale du moteur :

~~~~text
FIND monitor
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M001, M002, M003, M004 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 1457.600 / 1488.585 / 1457.600 |
| Tokens entrée / sortie / total | 523 / 4 / 527 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND monitor
~~~~

Tokens entrée/sortie : 523/4 ; latence client : 1457.600 ms ; erreur : aucune.

### 2 — DSL-002 — M2 — JSON Schema

Demande : Tous les moniteurs.

Sortie finale du moteur :

~~~~text
monitor
~~~~

| Mesure | Valeur |
|---|---|
| Statut | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 334.688 / 335.098 / 334.688 |
| Tokens entrée / sortie / total | 539 / 14 / 553 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "monitor"
}
~~~~

Tokens entrée/sortie : 539/14 ; latence client : 334.688 ms ; erreur : aucune.

### 3 — DSL-002 — M3 — GBNF

Demande : Tous les moniteurs.

Sortie finale du moteur :

~~~~text
FIND monitor
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M001, M002, M003, M004 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 83.016 / 83.382 / 83.016 |
| Tokens entrée / sortie / total | 523 / 4 / 527 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND monitor
~~~~

Tokens entrée/sortie : 523/4 ; latence client : 83.016 ms ; erreur : aucune.

### 4 — DSL-002 — M4 — Post-validation

Demande : Tous les moniteurs.

Sortie finale du moteur :

~~~~text
FIND monitor
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M001, M002, M003, M004 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 65.990 / 66.001 / 65.666 |
| Tokens entrée / sortie / total | 523 / 4 / 527 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND monitor
~~~~

Tokens entrée/sortie : 523/4 ; latence client : 65.666 ms ; erreur : aucune.

### 5 — DSL-005 — M2 — JSON Schema

Demande : Portables à 800 euros maximum.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE price <= 800
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L001, L002, L005, L006 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 430.437 / 432.043 / 430.437 |
| Tokens entrée / sortie / total | 542 / 23 / 565 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "FIND laptop WHERE price <= 800"
}
~~~~

Tokens entrée/sortie : 542/23 ; latence client : 430.437 ms ; erreur : aucune.

### 6 — DSL-005 — M3 — GBNF

Demande : Portables à 800 euros maximum.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE price <= 800
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L001, L002, L005, L006 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 187.511 / 190.463 / 187.511 |
| Tokens entrée / sortie / total | 526 / 11 / 537 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price <= 800
~~~~

Tokens entrée/sortie : 526/11 ; latence client : 187.511 ms ; erreur : aucune.

### 7 — DSL-005 — M4 — Post-validation

Demande : Portables à 800 euros maximum.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE price <= 800
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L001, L002, L005, L006 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 192.915 / 192.951 / 190.397 |
| Tokens entrée / sortie / total | 526 / 11 / 537 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price <= 800
~~~~

Tokens entrée/sortie : 526/11 ; latence client : 190.397 ms ; erreur : aucune.

### 8 — DSL-005 — M1 — Baseline

Demande : Portables à 800 euros maximum.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE price <= 800
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L001, L002, L005, L006 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 196.937 / 199.331 / 196.937 |
| Tokens entrée / sortie / total | 526 / 11 / 537 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price <= 800
~~~~

Tokens entrée/sortie : 526/11 ; latence client : 196.937 ms ; erreur : aucune.

### 9 — DSL-006 — M3 — GBNF

Demande : Portables disponibles avec au moins 16 Go de RAM et au plus 800 euros.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE stock > 0 AND ram_gb >= 16 AND price <= 800
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L002, L006 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 446.043 / 458.178 / 446.043 |
| Tokens entrée / sortie / total | 537 / 23 / 560 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE stock > 0 AND ram_gb >= 16 AND price <= 800
~~~~

Tokens entrée/sortie : 537/23 ; latence client : 446.043 ms ; erreur : aucune.

### 10 — DSL-006 — M4 — Post-validation

Demande : Portables disponibles avec au moins 16 Go de RAM et au plus 800 euros.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE stock > 0 AND ram_gb >= 16 AND price <= 800
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L002, L006 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 423.005 / 423.378 / 418.398 |
| Tokens entrée / sortie / total | 537 / 23 / 560 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE stock > 0 AND ram_gb >= 16 AND price <= 800
~~~~

Tokens entrée/sortie : 537/23 ; latence client : 418.398 ms ; erreur : aucune.

### 11 — DSL-006 — M1 — Baseline

Demande : Portables disponibles avec au moins 16 Go de RAM et au plus 800 euros.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE stock > 0 AND ram_gb >= 16 AND price <= 800
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L002, L006 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 369.613 / 376.351 / 369.613 |
| Tokens entrée / sortie / total | 537 / 23 / 560 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE stock > 0 AND ram_gb >= 16 AND price <= 800
~~~~

Tokens entrée/sortie : 537/23 ; latence client : 369.613 ms ; erreur : aucune.

### 12 — DSL-006 — M2 — JSON Schema

Demande : Portables disponibles avec au moins 16 Go de RAM et au plus 800 euros.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE stock > 0 AND ram_gb >= 16 AND price <= 800
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L002, L006 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 642.313 / 648.816 / 642.313 |
| Tokens entrée / sortie / total | 553 / 35 / 588 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "FIND laptop WHERE stock > 0 AND ram_gb >= 16 AND price <= 800"
}
~~~~

Tokens entrée/sortie : 553/35 ; latence client : 642.313 ms ; erreur : aucune.

### 13 — DSL-015 — M4 — Post-validation

Demande : Portables à au plus 500 euros ou avec au moins 32 Go de RAM.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE price <= 500 AND ram_gb >= 32
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | aucun ([]) |
| Sémantique stricte / IDs exacts / équivalence | non / non / non |
| Score / précision / rappel / F1 | 0.000 / 0.000 / 0.000 / 0.000 |
| Latence moteur / durée commune / somme client (ms) | 365.148 / 365.186 / 360.859 |
| Tokens entrée / sortie / total | 537 / 18 / 555 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price <= 500 AND ram_gb >= 32
~~~~

Tokens entrée/sortie : 537/18 ; latence client : 360.859 ms ; erreur : aucune.

### 14 — DSL-015 — M1 — Baseline

Demande : Portables à au plus 500 euros ou avec au moins 32 Go de RAM.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE price <= 500 AND ram_gb >= 32
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | aucun ([]) |
| Sémantique stricte / IDs exacts / équivalence | non / non / non |
| Score / précision / rappel / F1 | 0.000 / 0.000 / 0.000 / 0.000 |
| Latence moteur / durée commune / somme client (ms) | 309.439 / 313.990 / 309.439 |
| Tokens entrée / sortie / total | 537 / 18 / 555 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price <= 500 AND ram_gb >= 32
~~~~

Tokens entrée/sortie : 537/18 ; latence client : 309.439 ms ; erreur : aucune.

### 15 — DSL-015 — M2 — JSON Schema

Demande : Portables à au plus 500 euros ou avec au moins 32 Go de RAM.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE price <= 500 OR ram_gb >= 32
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L001, L003, L004, L005 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 540.097 / 544.106 / 540.097 |
| Tokens entrée / sortie / total | 553 / 30 / 583 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "FIND laptop WHERE price <= 500 OR ram_gb >= 32"
}
~~~~

Tokens entrée/sortie : 553/30 ; latence client : 540.097 ms ; erreur : aucune.

### 16 — DSL-015 — M3 — GBNF

Demande : Portables à au plus 500 euros ou avec au moins 32 Go de RAM.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE price <= 500 AND ram_gb >= 32
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | aucun ([]) |
| Sémantique stricte / IDs exacts / équivalence | non / non / non |
| Score / précision / rappel / F1 | 0.000 / 0.000 / 0.000 / 0.000 |
| Latence moteur / durée commune / somme client (ms) | 289.334 / 294.914 / 289.334 |
| Tokens entrée / sortie / total | 537 / 18 / 555 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price <= 500 AND ram_gb >= 32
~~~~

Tokens entrée/sortie : 537/18 ; latence client : 289.334 ms ; erreur : aucune.

### 17 — DSL-016 — M1 — Baseline

Demande : Portables à au plus 350 euros, ou avec au moins 32 Go de RAM et disponibles.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE price <= 350 OR ram_gb >= 32 AND stock > 0
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L003, L004, L005 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 419.497 / 425.299 / 419.497 |
| Tokens entrée / sortie / total | 540 / 23 / 563 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price <= 350 OR ram_gb >= 32 AND stock > 0
~~~~

Tokens entrée/sortie : 540/23 ; latence client : 419.497 ms ; erreur : aucune.

### 18 — DSL-016 — M2 — JSON Schema

Demande : Portables à au plus 350 euros, ou avec au moins 32 Go de RAM et disponibles.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE price <= 350 OR ram_gb >= 32 AND stock > 0
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L003, L004, L005 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 630.775 / 636.667 / 630.775 |
| Tokens entrée / sortie / total | 556 / 35 / 591 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "FIND laptop WHERE price <= 350 OR ram_gb >= 32 AND stock > 0"
}
~~~~

Tokens entrée/sortie : 556/35 ; latence client : 630.775 ms ; erreur : aucune.

### 19 — DSL-016 — M3 — GBNF

Demande : Portables à au plus 350 euros, ou avec au moins 32 Go de RAM et disponibles.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE price <= 350 OR ram_gb >= 32 AND stock > 0
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L003, L004, L005 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 394.726 / 402.239 / 394.726 |
| Tokens entrée / sortie / total | 540 / 23 / 563 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price <= 350 OR ram_gb >= 32 AND stock > 0
~~~~

Tokens entrée/sortie : 540/23 ; latence client : 394.726 ms ; erreur : aucune.

### 20 — DSL-016 — M4 — Post-validation

Demande : Portables à au plus 350 euros, ou avec au moins 32 Go de RAM et disponibles.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE price <= 350 OR ram_gb >= 32 AND stock > 0
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L003, L004, L005 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 393.392 / 393.435 / 389.935 |
| Tokens entrée / sortie / total | 540 / 23 / 563 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price <= 350 OR ram_gb >= 32 AND stock > 0
~~~~

Tokens entrée/sortie : 540/23 ; latence client : 389.935 ms ; erreur : aucune.

### 21 — DSL-022 — M2 — JSON Schema

Demande : Moniteurs de 40 pouces minimum.

Sortie finale du moteur :

~~~~text
monitor WHERE screen_inches >= 40
~~~~

| Mesure | Valeur |
|---|---|
| Statut | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 405.517 / 406.275 / 405.517 |
| Tokens entrée / sortie / total | 543 / 21 / 564 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "monitor WHERE screen_inches >= 40"
}
~~~~

Tokens entrée/sortie : 543/21 ; latence client : 405.517 ms ; erreur : aucune.

### 22 — DSL-022 — M3 — GBNF

Demande : Moniteurs de 40 pouces minimum.

Sortie finale du moteur :

~~~~text
FIND monitor WHERE screen_inches >= 40
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | aucun ([]) |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 204.405 / 207.822 / 204.405 |
| Tokens entrée / sortie / total | 527 / 11 / 538 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND monitor WHERE screen_inches >= 40
~~~~

Tokens entrée/sortie : 527/11 ; latence client : 204.405 ms ; erreur : aucune.

### 23 — DSL-022 — M4 — Post-validation

Demande : Moniteurs de 40 pouces minimum.

Sortie finale du moteur :

~~~~text
FIND monitor WHERE screen_inches >= 40
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | aucun ([]) |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 194.116 / 194.164 / 191.983 |
| Tokens entrée / sortie / total | 527 / 11 / 538 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND monitor WHERE screen_inches >= 40
~~~~

Tokens entrée/sortie : 527/11 ; latence client : 191.983 ms ; erreur : aucune.

### 24 — DSL-022 — M1 — Baseline

Demande : Moniteurs de 40 pouces minimum.

Sortie finale du moteur :

~~~~text
FIND monitor WHERE screen_inches >= 40
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | aucun ([]) |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 204.508 / 206.986 / 204.508 |
| Tokens entrée / sortie / total | 527 / 11 / 538 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND monitor WHERE screen_inches >= 40
~~~~

Tokens entrée/sortie : 527/11 ; latence client : 204.508 ms ; erreur : aucune.

## Fichiers et reproduction

manifest.json conserve les paramètres, métadonnées et empreintes ; generations.jsonl conserve les appels et prompts transmis ; evaluations.json conserve toutes les mesures et métriques. prompt_template.txt et runner_source.py archivent le template et le script exécutés. Cette archive n’est pas un second moteur. Le script refuse tout écrasement.

La synthèse entre versions et les limites sont dans docs/T2_RESULTS.md. Les commandes de reproduction sont python -m src.check_dsl_live --suite smoke ou --suite full depuis groupe-constrainai, avec le serveur local déjà prêt.
