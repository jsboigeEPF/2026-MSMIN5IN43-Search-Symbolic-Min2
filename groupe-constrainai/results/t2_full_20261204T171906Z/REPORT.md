# T2 — Prompt V3 — t2_full_20261204T171906Z

120 évaluations sur 120 prévues, 120 appels réels. Toutes les tentatives sont conservées. Les JSON contiennent la précision complète ; les durées ci-dessous sont arrondies.

Le modèle et ses paramètres sont ceux des séries précédentes : Qwen2.5-1.5B-Instruct Q4_K_M, température 0, graine 42, limite 512 tokens, timeout 120 s. M4 est limité à trois tentatives. Aucune normalisation ou réparation de réponse n’est appliquée. Les erreurs de génération interrompent M4 conformément au moteur existant.

Le script utilise GenerationEngine avec validate ; les références sont retirées des entrées. L’évaluation de référence attend la dernière génération de la série. La durée commune inclut validation et extraction M2, mais exclut évaluation de référence et écritures. Les latences natives restent disponibles : client HTTP pour M1–M3, boucle complète pour M4. Les tokens sont cumulés sur les tentatives.

## Synthèse des recherches prises en charge

| Méthode | Cas | Syntaxe | Opérationnel | Sémantique stricte | IDs exacts | Équivalence | Score moyen | Précision (n) | Rappel (n) | F1 (n) | Tokens E / S / total | Durée commune moy. ms | Appels |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| M1 — Baseline | 28 | 28 | 28 | 23 | 23 | 23 | 0.833 | 0.839 (28) | 0.857 (28) | 0.845 (28) | 14822 / 343 / 15165 | 222.555 | 28 |
| M2 — JSON Schema | 28 | 21 | 21 | 19 | 19 | 19 | 0.690 | 0.929 (21) | 0.952 (21) | 0.937 (21) | 15270 / 667 / 15937 | 439.426 | 28 |
| M3 — GBNF | 28 | 28 | 28 | 23 | 23 | 23 | 0.833 | 0.839 (28) | 0.857 (28) | 0.845 (28) | 14822 / 343 / 15165 | 227.538 | 28 |
| M4 — Post-validation | 28 | 28 | 28 | 23 | 23 | 23 | 0.833 | 0.839 (28) | 0.857 (28) | 0.845 (28) | 14822 / 343 / 15165 | 219.292 | 28 |

Les dénominateurs de précision/rappel/F1 concernent les sorties exécutables. Une sortie inexécutable n’est pas assimilée à un ensemble vide. Les clarifications ne participent pas aux scores des recherches.

## Toutes les générations

### 1 — DSL-001 — M1 — Baseline

Demande : Tous les ordinateurs portables.

Sortie finale du moteur :

~~~~text
FIND laptop
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L001, L002, L003, L004, L005, L006 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 129.879 / 145.901 / 129.879 |
| Tokens entrée / sortie / total | 525 / 4 / 529 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop
~~~~

Tokens entrée/sortie : 525/4 ; latence client : 129.879 ms ; erreur : aucune.

### 2 — DSL-001 — M2 — JSON Schema

Demande : Tous les ordinateurs portables.

Sortie finale du moteur :

~~~~text
FIND laptop
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L001, L002, L003, L004, L005, L006 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 279.655 / 281.595 / 279.655 |
| Tokens entrée / sortie / total | 541 / 16 / 557 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "FIND laptop"
}
~~~~

Tokens entrée/sortie : 541/16 ; latence client : 279.655 ms ; erreur : aucune.

### 3 — DSL-001 — M3 — GBNF

Demande : Tous les ordinateurs portables.

Sortie finale du moteur :

~~~~text
FIND laptop
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L001, L002, L003, L004, L005, L006 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 75.794 / 76.740 / 75.794 |
| Tokens entrée / sortie / total | 525 / 4 / 529 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop
~~~~

Tokens entrée/sortie : 525/4 ; latence client : 75.794 ms ; erreur : aucune.

### 4 — DSL-001 — M4 — Post-validation

Demande : Tous les ordinateurs portables.

Sortie finale du moteur :

~~~~text
FIND laptop
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L001, L002, L003, L004, L005, L006 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 82.827 / 82.871 / 72.974 |
| Tokens entrée / sortie / total | 525 / 4 / 529 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop
~~~~

Tokens entrée/sortie : 525/4 ; latence client : 72.974 ms ; erreur : aucune.

### 5 — DSL-002 — M2 — JSON Schema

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
| Latence moteur / durée commune / somme client (ms) | 274.583 / 275.127 / 274.583 |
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

Tokens entrée/sortie : 539/14 ; latence client : 274.583 ms ; erreur : aucune.

### 6 — DSL-002 — M3 — GBNF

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
| Latence moteur / durée commune / somme client (ms) | 79.441 / 80.391 / 79.441 |
| Tokens entrée / sortie / total | 523 / 4 / 527 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND monitor
~~~~

Tokens entrée/sortie : 523/4 ; latence client : 79.441 ms ; erreur : aucune.

### 7 — DSL-002 — M4 — Post-validation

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
| Latence moteur / durée commune / somme client (ms) | 76.083 / 76.100 / 75.325 |
| Tokens entrée / sortie / total | 523 / 4 / 527 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND monitor
~~~~

Tokens entrée/sortie : 523/4 ; latence client : 75.325 ms ; erreur : aucune.

### 8 — DSL-002 — M1 — Baseline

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
| Latence moteur / durée commune / somme client (ms) | 80.795 / 81.569 / 80.795 |
| Tokens entrée / sortie / total | 523 / 4 / 527 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND monitor
~~~~

Tokens entrée/sortie : 523/4 ; latence client : 80.795 ms ; erreur : aucune.

### 9 — DSL-003 — M3 — GBNF

Demande : Tous les claviers.

Sortie finale du moteur :

~~~~text
FIND keyboard
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | K001, K002, K003 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 94.436 / 95.550 / 94.436 |
| Tokens entrée / sortie / total | 523 / 4 / 527 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND keyboard
~~~~

Tokens entrée/sortie : 523/4 ; latence client : 94.436 ms ; erreur : aucune.

### 10 — DSL-003 — M4 — Post-validation

Demande : Tous les claviers.

Sortie finale du moteur :

~~~~text
FIND keyboard
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | K001, K002, K003 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 85.526 / 85.560 / 80.798 |
| Tokens entrée / sortie / total | 523 / 4 / 527 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND keyboard
~~~~

Tokens entrée/sortie : 523/4 ; latence client : 80.798 ms ; erreur : aucune.

### 11 — DSL-003 — M1 — Baseline

Demande : Tous les claviers.

Sortie finale du moteur :

~~~~text
FIND keyboard
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | K001, K002, K003 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 76.491 / 77.299 / 76.491 |
| Tokens entrée / sortie / total | 523 / 4 / 527 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND keyboard
~~~~

Tokens entrée/sortie : 523/4 ; latence client : 76.491 ms ; erreur : aucune.

### 12 — DSL-003 — M2 — JSON Schema

Demande : Tous les claviers.

Sortie finale du moteur :

~~~~text
FIND keyboard
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | K001, K002, K003 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 301.386 / 302.469 / 301.386 |
| Tokens entrée / sortie / total | 539 / 16 / 555 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "FIND keyboard"
}
~~~~

Tokens entrée/sortie : 539/16 ; latence client : 301.386 ms ; erreur : aucune.

### 13 — DSL-004 — M4 — Post-validation

Demande : Toutes les souris.

Sortie finale du moteur :

~~~~text
FIND mouse
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | S001, S002, S003 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 98.964 / 99.411 / 96.857 |
| Tokens entrée / sortie / total | 522 / 4 / 526 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND mouse
~~~~

Tokens entrée/sortie : 522/4 ; latence client : 96.857 ms ; erreur : aucune.

### 14 — DSL-004 — M1 — Baseline

Demande : Toutes les souris.

Sortie finale du moteur :

~~~~text
FIND mouse
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | S001, S002, S003 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 85.649 / 86.717 / 85.649 |
| Tokens entrée / sortie / total | 522 / 4 / 526 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND mouse
~~~~

Tokens entrée/sortie : 522/4 ; latence client : 85.649 ms ; erreur : aucune.

### 15 — DSL-004 — M2 — JSON Schema

Demande : Toutes les souris.

Sortie finale du moteur :

~~~~text
FIND mouse
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | S001, S002, S003 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 335.124 / 336.655 / 335.124 |
| Tokens entrée / sortie / total | 538 / 16 / 554 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "FIND mouse"
}
~~~~

Tokens entrée/sortie : 538/16 ; latence client : 335.124 ms ; erreur : aucune.

### 16 — DSL-004 — M3 — GBNF

Demande : Toutes les souris.

Sortie finale du moteur :

~~~~text
FIND mouse
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | S001, S002, S003 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 93.012 / 94.228 / 93.012 |
| Tokens entrée / sortie / total | 522 / 4 / 526 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND mouse
~~~~

Tokens entrée/sortie : 522/4 ; latence client : 93.012 ms ; erreur : aucune.

### 17 — DSL-005 — M1 — Baseline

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
| Latence moteur / durée commune / somme client (ms) | 223.968 / 227.187 / 223.968 |
| Tokens entrée / sortie / total | 526 / 11 / 537 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price <= 800
~~~~

Tokens entrée/sortie : 526/11 ; latence client : 223.968 ms ; erreur : aucune.

### 18 — DSL-005 — M2 — JSON Schema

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
| Latence moteur / durée commune / somme client (ms) | 443.288 / 444.463 / 443.288 |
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

Tokens entrée/sortie : 542/23 ; latence client : 443.288 ms ; erreur : aucune.

### 19 — DSL-005 — M3 — GBNF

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
| Latence moteur / durée commune / somme client (ms) | 212.722 / 214.126 / 212.722 |
| Tokens entrée / sortie / total | 526 / 11 / 537 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price <= 800
~~~~

Tokens entrée/sortie : 526/11 ; latence client : 212.722 ms ; erreur : aucune.

### 20 — DSL-005 — M4 — Post-validation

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
| Latence moteur / durée commune / somme client (ms) | 189.376 / 189.424 / 185.609 |
| Tokens entrée / sortie / total | 526 / 11 / 537 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price <= 800
~~~~

Tokens entrée/sortie : 526/11 ; latence client : 185.609 ms ; erreur : aucune.

### 21 — DSL-006 — M2 — JSON Schema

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
| Latence moteur / durée commune / somme client (ms) | 709.396 / 714.999 / 709.396 |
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

Tokens entrée/sortie : 553/35 ; latence client : 709.396 ms ; erreur : aucune.

### 22 — DSL-006 — M3 — GBNF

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
| Latence moteur / durée commune / somme client (ms) | 396.002 / 402.228 / 396.002 |
| Tokens entrée / sortie / total | 537 / 23 / 560 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE stock > 0 AND ram_gb >= 16 AND price <= 800
~~~~

Tokens entrée/sortie : 537/23 ; latence client : 396.002 ms ; erreur : aucune.

### 23 — DSL-006 — M4 — Post-validation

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
| Latence moteur / durée commune / somme client (ms) | 403.476 / 403.523 / 399.428 |
| Tokens entrée / sortie / total | 537 / 23 / 560 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE stock > 0 AND ram_gb >= 16 AND price <= 800
~~~~

Tokens entrée/sortie : 537/23 ; latence client : 399.428 ms ; erreur : aucune.

### 24 — DSL-006 — M1 — Baseline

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
| Latence moteur / durée commune / somme client (ms) | 390.122 / 395.502 / 390.122 |
| Tokens entrée / sortie / total | 537 / 23 / 560 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE stock > 0 AND ram_gb >= 16 AND price <= 800
~~~~

Tokens entrée/sortie : 537/23 ; latence client : 390.122 ms ; erreur : aucune.

### 25 — DSL-007 — M3 — GBNF

Demande : Portables avec au moins 32 Go de RAM.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE ram_gb >= 32
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L003, L004 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 218.637 / 222.158 / 218.637 |
| Tokens entrée / sortie / total | 528 / 11 / 539 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE ram_gb >= 32
~~~~

Tokens entrée/sortie : 528/11 ; latence client : 218.637 ms ; erreur : aucune.

### 26 — DSL-007 — M4 — Post-validation

Demande : Portables avec au moins 32 Go de RAM.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE ram_gb >= 32
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L003, L004 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 189.761 / 189.799 / 186.922 |
| Tokens entrée / sortie / total | 528 / 11 / 539 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE ram_gb >= 32
~~~~

Tokens entrée/sortie : 528/11 ; latence client : 186.922 ms ; erreur : aucune.

### 27 — DSL-007 — M1 — Baseline

Demande : Portables avec au moins 32 Go de RAM.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE ram_gb >= 32
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L003, L004 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 188.220 / 190.800 / 188.220 |
| Tokens entrée / sortie / total | 528 / 11 / 539 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE ram_gb >= 32
~~~~

Tokens entrée/sortie : 528/11 ; latence client : 188.220 ms ; erreur : aucune.

### 28 — DSL-007 — M2 — JSON Schema

Demande : Portables avec au moins 32 Go de RAM.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE ram_gb >= 32
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L003, L004 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 401.391 / 404.314 / 401.391 |
| Tokens entrée / sortie / total | 544 / 23 / 567 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "FIND laptop WHERE ram_gb >= 32"
}
~~~~

Tokens entrée/sortie : 544/23 ; latence client : 401.391 ms ; erreur : aucune.

### 29 — DSL-008 — M4 — Post-validation

Demande : Portables avec exactement 512 Go de stockage.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE stock = 512
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | aucun ([]) |
| Sémantique stricte / IDs exacts / équivalence | non / non / non |
| Score / précision / rappel / F1 | 0.000 / 0.000 / 0.000 / 0.000 |
| Latence moteur / durée commune / somme client (ms) | 219.427 / 219.470 / 216.032 |
| Tokens entrée / sortie / total | 530 / 11 / 541 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE stock = 512
~~~~

Tokens entrée/sortie : 530/11 ; latence client : 216.032 ms ; erreur : aucune.

### 30 — DSL-008 — M1 — Baseline

Demande : Portables avec exactement 512 Go de stockage.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE stock = 512
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | aucun ([]) |
| Sémantique stricte / IDs exacts / équivalence | non / non / non |
| Score / précision / rappel / F1 | 0.000 / 0.000 / 0.000 / 0.000 |
| Latence moteur / durée commune / somme client (ms) | 182.431 / 185.799 / 182.431 |
| Tokens entrée / sortie / total | 530 / 11 / 541 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE stock = 512
~~~~

Tokens entrée/sortie : 530/11 ; latence client : 182.431 ms ; erreur : aucune.

### 31 — DSL-008 — M2 — JSON Schema

Demande : Portables avec exactement 512 Go de stockage.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE storage_gb = 512
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 434.462 / 437.521 / 434.462 |
| Tokens entrée / sortie / total | 546 / 24 / 570 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "FIND laptop WHERE storage_gb = 512"
}
~~~~

Tokens entrée/sortie : 546/24 ; latence client : 434.462 ms ; erreur : aucune.

### 32 — DSL-008 — M3 — GBNF

Demande : Portables avec exactement 512 Go de stockage.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE stock = 512
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | aucun ([]) |
| Sémantique stricte / IDs exacts / équivalence | non / non / non |
| Score / précision / rappel / F1 | 0.000 / 0.000 / 0.000 / 0.000 |
| Latence moteur / durée commune / somme client (ms) | 190.942 / 194.681 / 190.942 |
| Tokens entrée / sortie / total | 530 / 11 / 541 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE stock = 512
~~~~

Tokens entrée/sortie : 530/11 ; latence client : 190.942 ms ; erreur : aucune.

### 33 — DSL-009 — M1 — Baseline

Demande : Portables avec au moins 1024 Go de stockage et à moins de 1000 euros.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE stock >= 1024 AND price < 1000
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | aucun ([]) |
| Sémantique stricte / IDs exacts / équivalence | non / non / non |
| Score / précision / rappel / F1 | 0.000 / 0.000 / 0.000 / 0.000 |
| Latence moteur / durée commune / somme client (ms) | 392.886 / 399.518 / 392.886 |
| Tokens entrée / sortie / total | 541 / 20 / 561 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE stock >= 1024 AND price < 1000
~~~~

Tokens entrée/sortie : 541/20 ; latence client : 392.886 ms ; erreur : aucune.

### 34 — DSL-009 — M2 — JSON Schema

Demande : Portables avec au moins 1024 Go de stockage et à moins de 1000 euros.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE storage_gb >= 1024 AND price < 1000
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L003, L006 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 609.067 / 613.795 / 609.067 |
| Tokens entrée / sortie / total | 557 / 33 / 590 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "FIND laptop WHERE storage_gb >= 1024 AND price < 1000"
}
~~~~

Tokens entrée/sortie : 557/33 ; latence client : 609.067 ms ; erreur : aucune.

### 35 — DSL-009 — M3 — GBNF

Demande : Portables avec au moins 1024 Go de stockage et à moins de 1000 euros.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE stock >= 1024 AND price < 1000
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | aucun ([]) |
| Sémantique stricte / IDs exacts / équivalence | non / non / non |
| Score / précision / rappel / F1 | 0.000 / 0.000 / 0.000 / 0.000 |
| Latence moteur / durée commune / somme client (ms) | 342.803 / 346.349 / 342.803 |
| Tokens entrée / sortie / total | 541 / 20 / 561 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE stock >= 1024 AND price < 1000
~~~~

Tokens entrée/sortie : 541/20 ; latence client : 342.803 ms ; erreur : aucune.

### 36 — DSL-009 — M4 — Post-validation

Demande : Portables avec au moins 1024 Go de stockage et à moins de 1000 euros.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE stock >= 1024 AND price < 1000
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | aucun ([]) |
| Sémantique stricte / IDs exacts / équivalence | non / non / non |
| Score / précision / rappel / F1 | 0.000 / 0.000 / 0.000 / 0.000 |
| Latence moteur / durée commune / somme client (ms) | 340.772 / 340.830 / 335.361 |
| Tokens entrée / sortie / total | 541 / 20 / 561 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE stock >= 1024 AND price < 1000
~~~~

Tokens entrée/sortie : 541/20 ; latence client : 335.361 ms ; erreur : aucune.

### 37 — DSL-010 — M2 — JSON Schema

Demande : Portables en rupture de stock.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE stock = 0
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L005 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 394.953 / 396.938 / 394.953 |
| Tokens entrée / sortie / total | 539 / 21 / 560 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "FIND laptop WHERE stock = 0"
}
~~~~

Tokens entrée/sortie : 539/21 ; latence client : 394.953 ms ; erreur : aucune.

### 38 — DSL-010 — M3 — GBNF

Demande : Portables en rupture de stock.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE stock = 0
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L005 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 170.671 / 174.352 / 170.671 |
| Tokens entrée / sortie / total | 523 / 9 / 532 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE stock = 0
~~~~

Tokens entrée/sortie : 523/9 ; latence client : 170.671 ms ; erreur : aucune.

### 39 — DSL-010 — M4 — Post-validation

Demande : Portables en rupture de stock.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE stock = 0
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L005 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 152.828 / 152.868 / 150.340 |
| Tokens entrée / sortie / total | 523 / 9 / 532 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE stock = 0
~~~~

Tokens entrée/sortie : 523/9 ; latence client : 150.340 ms ; erreur : aucune.

### 40 — DSL-010 — M1 — Baseline

Demande : Portables en rupture de stock.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE stock = 0
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L005 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 170.311 / 178.714 / 170.311 |
| Tokens entrée / sortie / total | 523 / 9 / 532 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE stock = 0
~~~~

Tokens entrée/sortie : 523/9 ; latence client : 170.311 ms ; erreur : aucune.

### 41 — DSL-011 — M3 — GBNF

Demande : Portables à moins de 350 euros.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE price <= 350
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L005 |
| Sémantique stricte / IDs exacts / équivalence | non / non / non |
| Score / précision / rappel / F1 | 0.000 / 0.000 / 0.000 / 0.000 |
| Latence moteur / durée commune / somme client (ms) | 210.639 / 211.896 / 210.639 |
| Tokens entrée / sortie / total | 527 / 11 / 538 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price <= 350
~~~~

Tokens entrée/sortie : 527/11 ; latence client : 210.639 ms ; erreur : aucune.

### 42 — DSL-011 — M4 — Post-validation

Demande : Portables à moins de 350 euros.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE price <= 350
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L005 |
| Sémantique stricte / IDs exacts / équivalence | non / non / non |
| Score / précision / rappel / F1 | 0.000 / 0.000 / 0.000 / 0.000 |
| Latence moteur / durée commune / somme client (ms) | 206.779 / 206.820 / 203.538 |
| Tokens entrée / sortie / total | 527 / 11 / 538 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price <= 350
~~~~

Tokens entrée/sortie : 527/11 ; latence client : 203.538 ms ; erreur : aucune.

### 43 — DSL-011 — M1 — Baseline

Demande : Portables à moins de 350 euros.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE price <= 350
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L005 |
| Sémantique stricte / IDs exacts / équivalence | non / non / non |
| Score / précision / rappel / F1 | 0.000 / 0.000 / 0.000 / 0.000 |
| Latence moteur / durée commune / somme client (ms) | 194.460 / 196.875 / 194.460 |
| Tokens entrée / sortie / total | 527 / 11 / 538 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price <= 350
~~~~

Tokens entrée/sortie : 527/11 ; latence client : 194.460 ms ; erreur : aucune.

### 44 — DSL-011 — M2 — JSON Schema

Demande : Portables à moins de 350 euros.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE price <= 350
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L005 |
| Sémantique stricte / IDs exacts / équivalence | non / non / non |
| Score / précision / rappel / F1 | 0.000 / 0.000 / 0.000 / 0.000 |
| Latence moteur / durée commune / somme client (ms) | 439.852 / 443.035 / 439.852 |
| Tokens entrée / sortie / total | 543 / 23 / 566 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "FIND laptop WHERE price <= 350"
}
~~~~

Tokens entrée/sortie : 543/23 ; latence client : 439.852 ms ; erreur : aucune.

### 45 — DSL-012 — M4 — Post-validation

Demande : Portables à 350 euros maximum.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE price <= 350
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L005 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 205.167 / 205.212 / 201.717 |
| Tokens entrée / sortie / total | 526 / 11 / 537 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price <= 350
~~~~

Tokens entrée/sortie : 526/11 ; latence client : 201.717 ms ; erreur : aucune.

### 46 — DSL-012 — M1 — Baseline

Demande : Portables à 350 euros maximum.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE price <= 350
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L005 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 196.084 / 198.582 / 196.084 |
| Tokens entrée / sortie / total | 526 / 11 / 537 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price <= 350
~~~~

Tokens entrée/sortie : 526/11 ; latence client : 196.084 ms ; erreur : aucune.

### 47 — DSL-012 — M2 — JSON Schema

Demande : Portables à 350 euros maximum.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE price <= 350
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L005 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 390.383 / 393.298 / 390.383 |
| Tokens entrée / sortie / total | 542 / 23 / 565 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "FIND laptop WHERE price <= 350"
}
~~~~

Tokens entrée/sortie : 542/23 ; latence client : 390.383 ms ; erreur : aucune.

### 48 — DSL-012 — M3 — GBNF

Demande : Portables à 350 euros maximum.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE price <= 350
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L005 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 169.954 / 173.904 / 169.954 |
| Tokens entrée / sortie / total | 526 / 11 / 537 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price <= 350
~~~~

Tokens entrée/sortie : 526/11 ; latence client : 169.954 ms ; erreur : aucune.

### 49 — DSL-013 — M1 — Baseline

Demande : Portables à exactement 650 euros.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE price = 650
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 181.059 / 184.098 / 181.059 |
| Tokens entrée / sortie / total | 527 / 11 / 538 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price = 650
~~~~

Tokens entrée/sortie : 527/11 ; latence client : 181.059 ms ; erreur : aucune.

### 50 — DSL-013 — M2 — JSON Schema

Demande : Portables à exactement 650 euros.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE price = 650
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 377.329 / 381.198 / 377.329 |
| Tokens entrée / sortie / total | 543 / 23 / 566 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "FIND laptop WHERE price = 650"
}
~~~~

Tokens entrée/sortie : 543/23 ; latence client : 377.329 ms ; erreur : aucune.

### 51 — DSL-013 — M3 — GBNF

Demande : Portables à exactement 650 euros.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE price = 650
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 172.764 / 175.929 / 172.764 |
| Tokens entrée / sortie / total | 527 / 11 / 538 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price = 650
~~~~

Tokens entrée/sortie : 527/11 ; latence client : 172.764 ms ; erreur : aucune.

### 52 — DSL-013 — M4 — Post-validation

Demande : Portables à exactement 650 euros.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE price = 650
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 167.821 / 167.860 / 164.646 |
| Tokens entrée / sortie / total | 527 / 11 / 538 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price = 650
~~~~

Tokens entrée/sortie : 527/11 ; latence client : 164.646 ms ; erreur : aucune.

### 53 — DSL-014 — M2 — JSON Schema

Demande : Portables dont la RAM est différente de 8 Go.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE ram_gb != 8
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L002, L003, L004, L006 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 372.507 / 375.175 / 372.507 |
| Tokens entrée / sortie / total | 545 / 22 / 567 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "FIND laptop WHERE ram_gb != 8"
}
~~~~

Tokens entrée/sortie : 545/22 ; latence client : 372.507 ms ; erreur : aucune.

### 54 — DSL-014 — M3 — GBNF

Demande : Portables dont la RAM est différente de 8 Go.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE ram_gb != 8
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L002, L003, L004, L006 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 159.825 / 163.873 / 159.825 |
| Tokens entrée / sortie / total | 529 / 10 / 539 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE ram_gb != 8
~~~~

Tokens entrée/sortie : 529/10 ; latence client : 159.825 ms ; erreur : aucune.

### 55 — DSL-014 — M4 — Post-validation

Demande : Portables dont la RAM est différente de 8 Go.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE ram_gb != 8
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L002, L003, L004, L006 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 162.150 / 162.185 / 160.319 |
| Tokens entrée / sortie / total | 529 / 10 / 539 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE ram_gb != 8
~~~~

Tokens entrée/sortie : 529/10 ; latence client : 160.319 ms ; erreur : aucune.

### 56 — DSL-014 — M1 — Baseline

Demande : Portables dont la RAM est différente de 8 Go.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE ram_gb != 8
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | L002, L003, L004, L006 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 159.596 / 165.634 / 159.596 |
| Tokens entrée / sortie / total | 529 / 10 / 539 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE ram_gb != 8
~~~~

Tokens entrée/sortie : 529/10 ; latence client : 159.596 ms ; erreur : aucune.

### 57 — DSL-015 — M3 — GBNF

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
| Latence moteur / durée commune / somme client (ms) | 369.170 / 373.798 / 369.170 |
| Tokens entrée / sortie / total | 537 / 18 / 555 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price <= 500 AND ram_gb >= 32
~~~~

Tokens entrée/sortie : 537/18 ; latence client : 369.170 ms ; erreur : aucune.

### 58 — DSL-015 — M4 — Post-validation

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
| Latence moteur / durée commune / somme client (ms) | 300.077 / 300.117 / 297.099 |
| Tokens entrée / sortie / total | 537 / 18 / 555 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price <= 500 AND ram_gb >= 32
~~~~

Tokens entrée/sortie : 537/18 ; latence client : 297.099 ms ; erreur : aucune.

### 59 — DSL-015 — M1 — Baseline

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
| Latence moteur / durée commune / somme client (ms) | 309.385 / 314.969 / 309.385 |
| Tokens entrée / sortie / total | 537 / 18 / 555 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price <= 500 AND ram_gb >= 32
~~~~

Tokens entrée/sortie : 537/18 ; latence client : 309.385 ms ; erreur : aucune.

### 60 — DSL-015 — M2 — JSON Schema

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
| Latence moteur / durée commune / somme client (ms) | 537.384 / 539.742 / 537.384 |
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

Tokens entrée/sortie : 553/30 ; latence client : 537.384 ms ; erreur : aucune.

### 61 — DSL-016 — M4 — Post-validation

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
| Latence moteur / durée commune / somme client (ms) | 421.765 / 421.797 / 416.898 |
| Tokens entrée / sortie / total | 540 / 23 / 563 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price <= 350 OR ram_gb >= 32 AND stock > 0
~~~~

Tokens entrée/sortie : 540/23 ; latence client : 416.898 ms ; erreur : aucune.

### 62 — DSL-016 — M1 — Baseline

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
| Latence moteur / durée commune / somme client (ms) | 381.143 / 386.938 / 381.143 |
| Tokens entrée / sortie / total | 540 / 23 / 563 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price <= 350 OR ram_gb >= 32 AND stock > 0
~~~~

Tokens entrée/sortie : 540/23 ; latence client : 381.143 ms ; erreur : aucune.

### 63 — DSL-016 — M2 — JSON Schema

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
| Latence moteur / durée commune / somme client (ms) | 594.936 / 601.043 / 594.936 |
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

Tokens entrée/sortie : 556/35 ; latence client : 594.936 ms ; erreur : aucune.

### 64 — DSL-016 — M3 — GBNF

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
| Latence moteur / durée commune / somme client (ms) | 393.240 / 398.700 / 393.240 |
| Tokens entrée / sortie / total | 540 / 23 / 563 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price <= 350 OR ram_gb >= 32 AND stock > 0
~~~~

Tokens entrée/sortie : 540/23 ; latence client : 393.240 ms ; erreur : aucune.

### 65 — DSL-017 — M1 — Baseline

Demande : Moniteurs de 24 pouces minimum à 200 euros maximum.

Sortie finale du moteur :

~~~~text
FIND monitor WHERE screen_inches >= 24 AND price <= 200
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 334.445 / 337.959 / 334.445 |
| Tokens entrée / sortie / total | 534 / 18 / 552 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND monitor WHERE screen_inches >= 24 AND price <= 200
~~~~

Tokens entrée/sortie : 534/18 ; latence client : 334.445 ms ; erreur : aucune.

### 66 — DSL-017 — M2 — JSON Schema

Demande : Moniteurs de 24 pouces minimum à 200 euros maximum.

Sortie finale du moteur :

~~~~text
monitor WHERE screen_inches >= 24 AND price <= 200
~~~~

| Mesure | Valeur |
|---|---|
| Statut | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 513.293 / 513.999 / 513.293 |
| Tokens entrée / sortie / total | 550 / 28 / 578 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "monitor WHERE screen_inches >= 24 AND price <= 200"
}
~~~~

Tokens entrée/sortie : 550/28 ; latence client : 513.293 ms ; erreur : aucune.

### 67 — DSL-017 — M3 — GBNF

Demande : Moniteurs de 24 pouces minimum à 200 euros maximum.

Sortie finale du moteur :

~~~~text
FIND monitor WHERE screen_inches >= 24 AND price <= 200
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 324.364 / 326.855 / 324.364 |
| Tokens entrée / sortie / total | 534 / 18 / 552 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND monitor WHERE screen_inches >= 24 AND price <= 200
~~~~

Tokens entrée/sortie : 534/18 ; latence client : 324.364 ms ; erreur : aucune.

### 68 — DSL-017 — M4 — Post-validation

Demande : Moniteurs de 24 pouces minimum à 200 euros maximum.

Sortie finale du moteur :

~~~~text
FIND monitor WHERE screen_inches >= 24 AND price <= 200
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 310.762 / 310.814 / 300.300 |
| Tokens entrée / sortie / total | 534 / 18 / 552 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND monitor WHERE screen_inches >= 24 AND price <= 200
~~~~

Tokens entrée/sortie : 534/18 ; latence client : 300.300 ms ; erreur : aucune.

### 69 — DSL-018 — M2 — JSON Schema

Demande : Moniteurs de plus de 24 pouces disponibles.

Sortie finale du moteur :

~~~~text
monitor WHERE screen_inches >= 24 AND stock > 0
~~~~

| Mesure | Valeur |
|---|---|
| Statut | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 480.318 / 481.007 / 480.318 |
| Tokens entrée / sortie / total | 545 / 26 / 571 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "monitor WHERE screen_inches >= 24 AND stock > 0"
}
~~~~

Tokens entrée/sortie : 545/26 ; latence client : 480.318 ms ; erreur : aucune.

### 70 — DSL-018 — M3 — GBNF

Demande : Moniteurs de plus de 24 pouces disponibles.

Sortie finale du moteur :

~~~~text
FIND monitor WHERE screen_inches > 24 AND stock > 0
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M003 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 282.473 / 287.228 / 282.473 |
| Tokens entrée / sortie / total | 529 / 16 / 545 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND monitor WHERE screen_inches > 24 AND stock > 0
~~~~

Tokens entrée/sortie : 529/16 ; latence client : 282.473 ms ; erreur : aucune.

### 71 — DSL-018 — M4 — Post-validation

Demande : Moniteurs de plus de 24 pouces disponibles.

Sortie finale du moteur :

~~~~text
FIND monitor WHERE screen_inches > 24 AND stock > 0
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M003 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 269.773 / 269.828 / 264.973 |
| Tokens entrée / sortie / total | 529 / 16 / 545 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND monitor WHERE screen_inches > 24 AND stock > 0
~~~~

Tokens entrée/sortie : 529/16 ; latence client : 264.973 ms ; erreur : aucune.

### 72 — DSL-018 — M1 — Baseline

Demande : Moniteurs de plus de 24 pouces disponibles.

Sortie finale du moteur :

~~~~text
FIND monitor WHERE screen_inches > 24 AND stock > 0
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M003 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 274.313 / 277.644 / 274.313 |
| Tokens entrée / sortie / total | 529 / 16 / 545 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND monitor WHERE screen_inches > 24 AND stock > 0
~~~~

Tokens entrée/sortie : 529/16 ; latence client : 274.313 ms ; erreur : aucune.

### 73 — DSL-019 — M3 — GBNF

Demande : Moniteurs de moins de 24 pouces.

Sortie finale du moteur :

~~~~text
FIND monitor WHERE screen_inches <= 24
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M001, M002 |
| Sémantique stricte / IDs exacts / équivalence | non / non / non |
| Score / précision / rappel / F1 | 0.333 / 0.500 / 1.000 / 0.667 |
| Latence moteur / durée commune / somme client (ms) | 196.164 / 199.211 / 196.164 |
| Tokens entrée / sortie / total | 528 / 11 / 539 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND monitor WHERE screen_inches <= 24
~~~~

Tokens entrée/sortie : 528/11 ; latence client : 196.164 ms ; erreur : aucune.

### 74 — DSL-019 — M4 — Post-validation

Demande : Moniteurs de moins de 24 pouces.

Sortie finale du moteur :

~~~~text
FIND monitor WHERE screen_inches <= 24
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M001, M002 |
| Sémantique stricte / IDs exacts / équivalence | non / non / non |
| Score / précision / rappel / F1 | 0.333 / 0.500 / 1.000 / 0.667 |
| Latence moteur / durée commune / somme client (ms) | 183.266 / 183.298 / 179.830 |
| Tokens entrée / sortie / total | 528 / 11 / 539 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND monitor WHERE screen_inches <= 24
~~~~

Tokens entrée/sortie : 528/11 ; latence client : 179.830 ms ; erreur : aucune.

### 75 — DSL-019 — M1 — Baseline

Demande : Moniteurs de moins de 24 pouces.

Sortie finale du moteur :

~~~~text
FIND monitor WHERE screen_inches <= 24
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M001, M002 |
| Sémantique stricte / IDs exacts / équivalence | non / non / non |
| Score / précision / rappel / F1 | 0.333 / 0.500 / 1.000 / 0.667 |
| Latence moteur / durée commune / somme client (ms) | 181.700 / 184.726 / 181.700 |
| Tokens entrée / sortie / total | 528 / 11 / 539 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND monitor WHERE screen_inches <= 24
~~~~

Tokens entrée/sortie : 528/11 ; latence client : 181.700 ms ; erreur : aucune.

### 76 — DSL-019 — M2 — JSON Schema

Demande : Moniteurs de moins de 24 pouces.

Sortie finale du moteur :

~~~~text
monitor WHERE screen_inches <= 24
~~~~

| Mesure | Valeur |
|---|---|
| Statut | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 395.665 / 396.583 / 395.665 |
| Tokens entrée / sortie / total | 544 / 21 / 565 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "monitor WHERE screen_inches <= 24"
}
~~~~

Tokens entrée/sortie : 544/21 ; latence client : 395.665 ms ; erreur : aucune.

### 77 — DSL-020 — M4 — Post-validation

Demande : Moniteurs de 24 pouces exactement.

Sortie finale du moteur :

~~~~text
FIND monitor WHERE screen_inches = 24
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 211.256 / 211.286 / 208.752 |
| Tokens entrée / sortie / total | 528 / 11 / 539 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND monitor WHERE screen_inches = 24
~~~~

Tokens entrée/sortie : 528/11 ; latence client : 208.752 ms ; erreur : aucune.

### 78 — DSL-020 — M1 — Baseline

Demande : Moniteurs de 24 pouces exactement.

Sortie finale du moteur :

~~~~text
FIND monitor WHERE screen_inches = 24
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 172.748 / 175.986 / 172.748 |
| Tokens entrée / sortie / total | 528 / 11 / 539 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND monitor WHERE screen_inches = 24
~~~~

Tokens entrée/sortie : 528/11 ; latence client : 172.748 ms ; erreur : aucune.

### 79 — DSL-020 — M2 — JSON Schema

Demande : Moniteurs de 24 pouces exactement.

Sortie finale du moteur :

~~~~text
monitor WHERE screen_inches = 24
~~~~

| Mesure | Valeur |
|---|---|
| Statut | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 397.730 / 398.222 / 397.730 |
| Tokens entrée / sortie / total | 544 / 21 / 565 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "monitor WHERE screen_inches = 24"
}
~~~~

Tokens entrée/sortie : 544/21 ; latence client : 397.730 ms ; erreur : aucune.

### 80 — DSL-020 — M3 — GBNF

Demande : Moniteurs de 24 pouces exactement.

Sortie finale du moteur :

~~~~text
FIND monitor WHERE screen_inches = 24
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 215.894 / 218.307 / 215.894 |
| Tokens entrée / sortie / total | 528 / 11 / 539 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND monitor WHERE screen_inches = 24
~~~~

Tokens entrée/sortie : 528/11 ; latence client : 215.894 ms ; erreur : aucune.

### 81 — DSL-021 — M1 — Baseline

Demande : Moniteurs à 149.99 euros maximum.

Sortie finale du moteur :

~~~~text
FIND monitor WHERE price <= 149.99
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M001 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 290.498 / 293.449 / 290.498 |
| Tokens entrée / sortie / total | 530 / 14 / 544 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND monitor WHERE price <= 149.99
~~~~

Tokens entrée/sortie : 530/14 ; latence client : 290.498 ms ; erreur : aucune.

### 82 — DSL-021 — M2 — JSON Schema

Demande : Moniteurs à 149.99 euros maximum.

Sortie finale du moteur :

~~~~text
FIND monitor WHERE price <= 149.99
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M001 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 481.898 / 484.838 / 481.898 |
| Tokens entrée / sortie / total | 546 / 26 / 572 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "FIND monitor WHERE price <= 149.99"
}
~~~~

Tokens entrée/sortie : 546/26 ; latence client : 481.898 ms ; erreur : aucune.

### 83 — DSL-021 — M3 — GBNF

Demande : Moniteurs à 149.99 euros maximum.

Sortie finale du moteur :

~~~~text
FIND monitor WHERE price <= 149.99
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M001 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 272.201 / 276.671 / 272.201 |
| Tokens entrée / sortie / total | 530 / 14 / 544 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND monitor WHERE price <= 149.99
~~~~

Tokens entrée/sortie : 530/14 ; latence client : 272.201 ms ; erreur : aucune.

### 84 — DSL-021 — M4 — Post-validation

Demande : Moniteurs à 149.99 euros maximum.

Sortie finale du moteur :

~~~~text
FIND monitor WHERE price <= 149.99
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | M001 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 267.064 / 267.110 / 262.540 |
| Tokens entrée / sortie / total | 530 / 14 / 544 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND monitor WHERE price <= 149.99
~~~~

Tokens entrée/sortie : 530/14 ; latence client : 262.540 ms ; erreur : aucune.

### 85 — DSL-022 — M2 — JSON Schema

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
| Latence moteur / durée commune / somme client (ms) | 392.982 / 393.732 / 392.982 |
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

Tokens entrée/sortie : 543/21 ; latence client : 392.982 ms ; erreur : aucune.

### 86 — DSL-022 — M3 — GBNF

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
| Latence moteur / durée commune / somme client (ms) | 200.420 / 203.757 / 200.420 |
| Tokens entrée / sortie / total | 527 / 11 / 538 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND monitor WHERE screen_inches >= 40
~~~~

Tokens entrée/sortie : 527/11 ; latence client : 200.420 ms ; erreur : aucune.

### 87 — DSL-022 — M4 — Post-validation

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
| Latence moteur / durée commune / somme client (ms) | 191.188 / 191.240 / 187.182 |
| Tokens entrée / sortie / total | 527 / 11 / 538 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND monitor WHERE screen_inches >= 40
~~~~

Tokens entrée/sortie : 527/11 ; latence client : 187.182 ms ; erreur : aucune.

### 88 — DSL-022 — M1 — Baseline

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
| Latence moteur / durée commune / somme client (ms) | 185.600 / 188.941 / 185.600 |
| Tokens entrée / sortie / total | 527 / 11 / 538 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND monitor WHERE screen_inches >= 40
~~~~

Tokens entrée/sortie : 527/11 ; latence client : 185.600 ms ; erreur : aucune.

### 89 — DSL-023 — M3 — GBNF

Demande : Claviers à 50 euros maximum.

Sortie finale du moteur :

~~~~text
FIND keyboard WHERE price <= 50
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | K001, K002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 194.101 / 197.770 / 194.101 |
| Tokens entrée / sortie / total | 526 / 10 / 536 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND keyboard WHERE price <= 50
~~~~

Tokens entrée/sortie : 526/10 ; latence client : 194.101 ms ; erreur : aucune.

### 90 — DSL-023 — M4 — Post-validation

Demande : Claviers à 50 euros maximum.

Sortie finale du moteur :

~~~~text
FIND keyboard WHERE price <= 50
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | K001, K002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 170.556 / 170.596 / 168.065 |
| Tokens entrée / sortie / total | 526 / 10 / 536 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND keyboard WHERE price <= 50
~~~~

Tokens entrée/sortie : 526/10 ; latence client : 168.065 ms ; erreur : aucune.

### 91 — DSL-023 — M1 — Baseline

Demande : Claviers à 50 euros maximum.

Sortie finale du moteur :

~~~~text
FIND keyboard WHERE price <= 50
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | K001, K002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 168.262 / 171.645 / 168.262 |
| Tokens entrée / sortie / total | 526 / 10 / 536 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND keyboard WHERE price <= 50
~~~~

Tokens entrée/sortie : 526/10 ; latence client : 168.262 ms ; erreur : aucune.

### 92 — DSL-023 — M2 — JSON Schema

Demande : Claviers à 50 euros maximum.

Sortie finale du moteur :

~~~~text
FIND keyboard WHERE price <= 50
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | K001, K002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 394.548 / 396.842 / 394.548 |
| Tokens entrée / sortie / total | 542 / 22 / 564 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "FIND keyboard WHERE price <= 50"
}
~~~~

Tokens entrée/sortie : 542/22 ; latence client : 394.548 ms ; erreur : aucune.

### 93 — DSL-024 — M4 — Post-validation

Demande : Claviers à plus de 20 euros et moins de 90 euros.

Sortie finale du moteur :

~~~~text
FIND keyboard WHERE price > 20 AND price < 90
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | K002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 311.715 / 311.771 / 306.377 |
| Tokens entrée / sortie / total | 534 / 16 / 550 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND keyboard WHERE price > 20 AND price < 90
~~~~

Tokens entrée/sortie : 534/16 ; latence client : 306.377 ms ; erreur : aucune.

### 94 — DSL-024 — M1 — Baseline

Demande : Claviers à plus de 20 euros et moins de 90 euros.

Sortie finale du moteur :

~~~~text
FIND keyboard WHERE price > 20 AND price < 90
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | K002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 264.849 / 284.912 / 264.849 |
| Tokens entrée / sortie / total | 534 / 16 / 550 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND keyboard WHERE price > 20 AND price < 90
~~~~

Tokens entrée/sortie : 534/16 ; latence client : 264.849 ms ; erreur : aucune.

### 95 — DSL-024 — M2 — JSON Schema

Demande : Claviers à plus de 20 euros et moins de 90 euros.

Sortie finale du moteur :

~~~~text
FIND keyboard WHERE price >= 20 AND price < 90
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | K001, K002 |
| Sémantique stricte / IDs exacts / équivalence | non / non / non |
| Score / précision / rappel / F1 | 0.333 / 0.500 / 1.000 / 0.667 |
| Latence moteur / durée commune / somme client (ms) | 499.055 / 502.914 / 499.055 |
| Tokens entrée / sortie / total | 550 / 28 / 578 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "FIND keyboard WHERE price >= 20 AND price < 90"
}
~~~~

Tokens entrée/sortie : 550/28 ; latence client : 499.055 ms ; erreur : aucune.

### 96 — DSL-024 — M3 — GBNF

Demande : Claviers à plus de 20 euros et moins de 90 euros.

Sortie finale du moteur :

~~~~text
FIND keyboard WHERE price > 20 AND price < 90
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | K002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 294.303 / 297.516 / 294.303 |
| Tokens entrée / sortie / total | 534 / 16 / 550 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND keyboard WHERE price > 20 AND price < 90
~~~~

Tokens entrée/sortie : 534/16 ; latence client : 294.303 ms ; erreur : aucune.

### 97 — DSL-025 — M1 — Baseline

Demande : Claviers avec un stock supérieur ou égal à 10.

Sortie finale du moteur :

~~~~text
FIND keyboard WHERE stock >= 10
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | K001, K002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 218.227 / 220.894 / 218.227 |
| Tokens entrée / sortie / total | 531 / 10 / 541 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND keyboard WHERE stock >= 10
~~~~

Tokens entrée/sortie : 531/10 ; latence client : 218.227 ms ; erreur : aucune.

### 98 — DSL-025 — M2 — JSON Schema

Demande : Claviers avec un stock supérieur ou égal à 10.

Sortie finale du moteur :

~~~~text
FIND keyboard WHERE stock >= 10
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | K001, K002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 414.330 / 417.873 / 414.330 |
| Tokens entrée / sortie / total | 547 / 22 / 569 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "FIND keyboard WHERE stock >= 10"
}
~~~~

Tokens entrée/sortie : 547/22 ; latence client : 414.330 ms ; erreur : aucune.

### 99 — DSL-025 — M3 — GBNF

Demande : Claviers avec un stock supérieur ou égal à 10.

Sortie finale du moteur :

~~~~text
FIND keyboard WHERE stock >= 10
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | K001, K002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 186.420 / 190.367 / 186.420 |
| Tokens entrée / sortie / total | 531 / 10 / 541 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND keyboard WHERE stock >= 10
~~~~

Tokens entrée/sortie : 531/10 ; latence client : 186.420 ms ; erreur : aucune.

### 100 — DSL-025 — M4 — Post-validation

Demande : Claviers avec un stock supérieur ou égal à 10.

Sortie finale du moteur :

~~~~text
FIND keyboard WHERE stock >= 10
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | K001, K002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 173.410 / 173.490 / 170.663 |
| Tokens entrée / sortie / total | 531 / 10 / 541 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND keyboard WHERE stock >= 10
~~~~

Tokens entrée/sortie : 531/10 ; latence client : 170.663 ms ; erreur : aucune.

### 101 — DSL-026 — M2 — JSON Schema

Demande : Souris disponibles à 30 euros maximum.

Sortie finale du moteur :

~~~~text
FIND mouse WHERE stock > 0 AND price <= 30
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | S001, S002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 495.349 / 497.526 / 495.349 |
| Tokens entrée / sortie / total | 543 / 27 / 570 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "FIND mouse WHERE stock > 0 AND price <= 30"
}
~~~~

Tokens entrée/sortie : 543/27 ; latence client : 495.349 ms ; erreur : aucune.

### 102 — DSL-026 — M3 — GBNF

Demande : Souris disponibles à 30 euros maximum.

Sortie finale du moteur :

~~~~text
FIND mouse WHERE stock > 0 AND price <= 30
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | S001, S002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 265.818 / 267.970 / 265.818 |
| Tokens entrée / sortie / total | 527 / 15 / 542 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND mouse WHERE stock > 0 AND price <= 30
~~~~

Tokens entrée/sortie : 527/15 ; latence client : 265.818 ms ; erreur : aucune.

### 103 — DSL-026 — M4 — Post-validation

Demande : Souris disponibles à 30 euros maximum.

Sortie finale du moteur :

~~~~text
FIND mouse WHERE stock > 0 AND price <= 30
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | S001, S002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 262.486 / 262.507 / 260.708 |
| Tokens entrée / sortie / total | 527 / 15 / 542 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND mouse WHERE stock > 0 AND price <= 30
~~~~

Tokens entrée/sortie : 527/15 ; latence client : 260.708 ms ; erreur : aucune.

### 104 — DSL-026 — M1 — Baseline

Demande : Souris disponibles à 30 euros maximum.

Sortie finale du moteur :

~~~~text
FIND mouse WHERE stock > 0 AND price <= 30
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | S001, S002 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 231.721 / 235.142 / 231.721 |
| Tokens entrée / sortie / total | 527 / 15 / 542 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND mouse WHERE stock > 0 AND price <= 30
~~~~

Tokens entrée/sortie : 527/15 ; latence client : 231.721 ms ; erreur : aucune.

### 105 — DSL-027 — M3 — GBNF

Demande : Souris à un prix différent de 25 euros.

Sortie finale du moteur :

~~~~text
FIND mouse WHERE price != 25
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | S001, S003 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 199.475 / 201.958 / 199.475 |
| Tokens entrée / sortie / total | 529 / 10 / 539 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND mouse WHERE price != 25
~~~~

Tokens entrée/sortie : 529/10 ; latence client : 199.475 ms ; erreur : aucune.

### 106 — DSL-027 — M4 — Post-validation

Demande : Souris à un prix différent de 25 euros.

Sortie finale du moteur :

~~~~text
FIND mouse WHERE price != 25
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | S001, S003 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 176.638 / 176.679 / 173.149 |
| Tokens entrée / sortie / total | 529 / 10 / 539 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND mouse WHERE price != 25
~~~~

Tokens entrée/sortie : 529/10 ; latence client : 173.149 ms ; erreur : aucune.

### 107 — DSL-027 — M1 — Baseline

Demande : Souris à un prix différent de 25 euros.

Sortie finale du moteur :

~~~~text
FIND mouse WHERE price != 25
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | S001, S003 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 170.303 / 173.716 / 170.303 |
| Tokens entrée / sortie / total | 529 / 10 / 539 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND mouse WHERE price != 25
~~~~

Tokens entrée/sortie : 529/10 ; latence client : 170.303 ms ; erreur : aucune.

### 108 — DSL-027 — M2 — JSON Schema

Demande : Souris à un prix différent de 25 euros.

Sortie finale du moteur :

~~~~text
FIND mouse WHERE price != 25
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | S001, S003 |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 406.051 / 408.668 / 406.051 |
| Tokens entrée / sortie / total | 545 / 22 / 567 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "FIND mouse WHERE price != 25"
}
~~~~

Tokens entrée/sortie : 545/22 ; latence client : 406.051 ms ; erreur : aucune.

### 109 — DSL-028 — M4 — Post-validation

Demande : Souris à moins de 10 euros ou à plus de 50 euros.

Sortie finale du moteur :

~~~~text
FIND mouse WHERE price < 10 OR price > 50
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | aucun ([]) |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 307.658 / 307.705 / 303.620 |
| Tokens entrée / sortie / total | 535 / 16 / 551 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND mouse WHERE price < 10 OR price > 50
~~~~

Tokens entrée/sortie : 535/16 ; latence client : 303.620 ms ; erreur : aucune.

### 110 — DSL-028 — M1 — Baseline

Demande : Souris à moins de 10 euros ou à plus de 50 euros.

Sortie finale du moteur :

~~~~text
FIND mouse WHERE price < 10 OR price > 50
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | aucun ([]) |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 264.027 / 270.430 / 264.027 |
| Tokens entrée / sortie / total | 535 / 16 / 551 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND mouse WHERE price < 10 OR price > 50
~~~~

Tokens entrée/sortie : 535/16 ; latence client : 264.027 ms ; erreur : aucune.

### 111 — DSL-028 — M2 — JSON Schema

Demande : Souris à moins de 10 euros ou à plus de 50 euros.

Sortie finale du moteur :

~~~~text
mouse WHERE price < 10 OR price > 50
~~~~

| Mesure | Valeur |
|---|---|
| Statut | invalid_output |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | non / N/D / N/D |
| Score / précision / rappel / F1 | 0.000 / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 469.830 / 470.353 / 469.830 |
| Tokens entrée / sortie / total | 551 / 26 / 577 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "mouse WHERE price < 10 OR price > 50"
}
~~~~

Tokens entrée/sortie : 551/26 ; latence client : 469.830 ms ; erreur : aucune.

### 112 — DSL-028 — M3 — GBNF

Demande : Souris à moins de 10 euros ou à plus de 50 euros.

Sortie finale du moteur :

~~~~text
FIND mouse WHERE price < 10 OR price > 50
~~~~

| Mesure | Valeur |
|---|---|
| Statut | evaluated |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | aucun ([]) |
| Sémantique stricte / IDs exacts / équivalence | oui / oui / oui |
| Score / précision / rappel / F1 | 1.000 / 1.000 / 1.000 / 1.000 |
| Latence moteur / durée commune / somme client (ms) | 301.724 / 304.554 / 301.724 |
| Tokens entrée / sortie / total | 535 / 16 / 551 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND mouse WHERE price < 10 OR price > 50
~~~~

Tokens entrée/sortie : 535/16 ; latence client : 301.724 ms ; erreur : aucune.

### 113 — DSL-029 — M1 — Baseline

Demande : Moniteurs avec connexion USB-C.

Sortie finale du moteur :

~~~~text
FIND monitor WHERE stock > 0 AND (price <= 177 OR screen_inches >= 29) AND (price >= 100 OR ram_gb >= 8 AND storage_gb >= 256) AND (price >= 150 OR screen_inches >= 30) AND (price >= 200 OR screen_inches >= 32) AND (price >= 250 OR screen_inches >= 33) AND (price >= 300 OR screen_inches >= 34) AND (price >= 350 OR screen_inches >= 35) AND (price >= 400 OR screen_inches >= 36) AND (price >= 450 OR screen_inches >= 37) AND (price >= 500 OR screen_inches >= 38) AND (price >= 550 OR screen_inches >= 39) AND (price >= 600 OR screen_inches >= 40) AND (price >= 650 OR screen_inches >= 41) AND (price >= 700 OR screen_inches >= 42) AND (price >= 750 OR screen_inches >= 43) AND (price >= 800 OR screen_inches >= 44) AND (price >= 850 OR screen_inches >= 45) AND (price >= 900 OR screen_inches >= 46) AND (price >= 950 OR screen_inches >= 47) AND (price >= 1000 OR screen_inches >= 48) AND (price >= 1050 OR screen_inches >= 49) AND (price >= 1100 OR screen_inches >= 50) AND (price >= 1150 OR screen_inches >= 51) AND (price >= 1200 OR screen_inches >= 52) AND (price >= 1250 OR screen_inches >= 53) AND (price >= 1300 OR screen_inches >= 54) AND (price >= 1350 OR screen_inches >= 55) AND (price >= 1400 OR screen_inches >= 56) AND (price >= 1450 OR screen_inches >= 57) AND (price >= 1500 OR screen_inches >= 58) AND (price >= 1
~~~~

| Mesure | Valeur |
|---|---|
| Statut | unsupported |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | N/D / N/D / N/D |
| Score / précision / rappel / F1 | N/D / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 8359.652 / 8360.404 / 8359.652 |
| Tokens entrée / sortie / total | 524 / 512 / 1036 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | Generation reached the token limit. ; Generation reached the token limit. |

La génération est en échec : le moteur marque sa validation comme échouée sans appeler le parseur. Ce booléen ne prouve pas à lui seul que le texte partiel viole la grammaire.

Tentative 1 — réponse brute :

~~~~text
FIND monitor WHERE stock > 0 AND (price <= 177 OR screen_inches >= 29) AND (price >= 100 OR ram_gb >= 8 AND storage_gb >= 256) AND (price >= 150 OR screen_inches >= 30) AND (price >= 200 OR screen_inches >= 32) AND (price >= 250 OR screen_inches >= 33) AND (price >= 300 OR screen_inches >= 34) AND (price >= 350 OR screen_inches >= 35) AND (price >= 400 OR screen_inches >= 36) AND (price >= 450 OR screen_inches >= 37) AND (price >= 500 OR screen_inches >= 38) AND (price >= 550 OR screen_inches >= 39) AND (price >= 600 OR screen_inches >= 40) AND (price >= 650 OR screen_inches >= 41) AND (price >= 700 OR screen_inches >= 42) AND (price >= 750 OR screen_inches >= 43) AND (price >= 800 OR screen_inches >= 44) AND (price >= 850 OR screen_inches >= 45) AND (price >= 900 OR screen_inches >= 46) AND (price >= 950 OR screen_inches >= 47) AND (price >= 1000 OR screen_inches >= 48) AND (price >= 1050 OR screen_inches >= 49) AND (price >= 1100 OR screen_inches >= 50) AND (price >= 1150 OR screen_inches >= 51) AND (price >= 1200 OR screen_inches >= 52) AND (price >= 1250 OR screen_inches >= 53) AND (price >= 1300 OR screen_inches >= 54) AND (price >= 1350 OR screen_inches >= 55) AND (price >= 1400 OR screen_inches >= 56) AND (price >= 1450 OR screen_inches >= 57) AND (price >= 1500 OR screen_inches >= 58) AND (price >= 1
~~~~

Tokens entrée/sortie : 524/512 ; latence client : 8359.652 ms ; erreur : Generation reached the token limit..

### 114 — DSL-029 — M2 — JSON Schema

Demande : Moniteurs avec connexion USB-C.

Sortie finale du moteur :

~~~~text
monitor WHERE screen_cable = 'USB-C'
~~~~

| Mesure | Valeur |
|---|---|
| Statut | unsupported |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | N/D / N/D / N/D |
| Score / précision / rappel / F1 | N/D / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 417.300 / 418.671 / 417.300 |
| Tokens entrée / sortie / total | 540 / 22 / 562 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | Invalid DSL syntax or output size. |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "monitor WHERE screen_cable = 'USB-C'"
}
~~~~

Tokens entrée/sortie : 540/22 ; latence client : 417.300 ms ; erreur : aucune.

### 115 — DSL-029 — M3 — GBNF

Demande : Moniteurs avec connexion USB-C.

Sortie finale du moteur :

~~~~text
FIND monitor WHERE stock > 0 AND screen_inches >= 12 AND price <= 500 AND ram_gb >= 8 AND storage_gb >= 256 AND screen_inches >= 27 AND stock > 0 AND price <= 500 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND
~~~~

| Mesure | Valeur |
|---|---|
| Statut | unsupported |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | N/D / N/D / N/D |
| Score / précision / rappel / F1 | N/D / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 8485.241 / 8485.830 / 8485.241 |
| Tokens entrée / sortie / total | 524 / 512 / 1036 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | Generation reached the token limit. ; Generation reached the token limit. |

La génération est en échec : le moteur marque sa validation comme échouée sans appeler le parseur. Ce booléen ne prouve pas à lui seul que le texte partiel viole la grammaire.

Tentative 1 — réponse brute :

~~~~text
FIND monitor WHERE stock > 0 AND screen_inches >= 12 AND price <= 500 AND ram_gb >= 8 AND storage_gb >= 256 AND screen_inches >= 27 AND stock > 0 AND price <= 500 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND screen_inches >= 27 AND stock > 0 AND
~~~~

Tokens entrée/sortie : 524/512 ; latence client : 8485.241 ms ; erreur : Generation reached the token limit..

### 116 — DSL-029 — M4 — Post-validation

Demande : Moniteurs avec connexion USB-C.

Sortie finale du moteur :

~~~~text
FIND monitor WHERE stock > 0 AND (price <= 177 OR screen_inches >= 29) AND (price >= 100 OR ram_gb >= 8 AND storage_gb >= 256) AND (price >= 150 OR screen_inches >= 30) AND (price >= 200 OR screen_inches >= 32) AND (price >= 250 OR screen_inches >= 33) AND (price >= 300 OR screen_inches >= 34) AND (price >= 350 OR screen_inches >= 35) AND (price >= 400 OR screen_inches >= 36) AND (price >= 450 OR screen_inches >= 37) AND (price >= 500 OR screen_inches >= 38) AND (price >= 550 OR screen_inches >= 39) AND (price >= 600 OR screen_inches >= 40) AND (price >= 650 OR screen_inches >= 41) AND (price >= 700 OR screen_inches >= 42) AND (price >= 750 OR screen_inches >= 43) AND (price >= 800 OR screen_inches >= 44) AND (price >= 850 OR screen_inches >= 45) AND (price >= 900 OR screen_inches >= 46) AND (price >= 950 OR screen_inches >= 47) AND (price >= 1000 OR screen_inches >= 48) AND (price >= 1050 OR screen_inches >= 49) AND (price >= 1100 OR screen_inches >= 50) AND (price >= 1150 OR screen_inches >= 51) AND (price >= 1200 OR screen_inches >= 52) AND (price >= 1250 OR screen_inches >= 53) AND (price >= 1300 OR screen_inches >= 54) AND (price >= 1350 OR screen_inches >= 55) AND (price >= 1400 OR screen_inches >= 56) AND (price >= 1450 OR screen_inches >= 57) AND (price >= 1500 OR screen_inches >= 58) AND (price >= 1
~~~~

| Mesure | Valeur |
|---|---|
| Statut | unsupported |
| Syntaxe / contraintes / validité opérationnelle | non / N/D / non |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | N/D / N/D / N/D |
| Score / précision / rappel / F1 | N/D / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 8535.147 / 8535.245 / 8534.673 |
| Tokens entrée / sortie / total | 524 / 512 / 1036 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | Generation reached the token limit. ; Generation reached the token limit. |

La génération est en échec : le moteur marque sa validation comme échouée sans appeler le parseur. Ce booléen ne prouve pas à lui seul que le texte partiel viole la grammaire.

Tentative 1 — réponse brute :

~~~~text
FIND monitor WHERE stock > 0 AND (price <= 177 OR screen_inches >= 29) AND (price >= 100 OR ram_gb >= 8 AND storage_gb >= 256) AND (price >= 150 OR screen_inches >= 30) AND (price >= 200 OR screen_inches >= 32) AND (price >= 250 OR screen_inches >= 33) AND (price >= 300 OR screen_inches >= 34) AND (price >= 350 OR screen_inches >= 35) AND (price >= 400 OR screen_inches >= 36) AND (price >= 450 OR screen_inches >= 37) AND (price >= 500 OR screen_inches >= 38) AND (price >= 550 OR screen_inches >= 39) AND (price >= 600 OR screen_inches >= 40) AND (price >= 650 OR screen_inches >= 41) AND (price >= 700 OR screen_inches >= 42) AND (price >= 750 OR screen_inches >= 43) AND (price >= 800 OR screen_inches >= 44) AND (price >= 850 OR screen_inches >= 45) AND (price >= 900 OR screen_inches >= 46) AND (price >= 950 OR screen_inches >= 47) AND (price >= 1000 OR screen_inches >= 48) AND (price >= 1050 OR screen_inches >= 49) AND (price >= 1100 OR screen_inches >= 50) AND (price >= 1150 OR screen_inches >= 51) AND (price >= 1200 OR screen_inches >= 52) AND (price >= 1250 OR screen_inches >= 53) AND (price >= 1300 OR screen_inches >= 54) AND (price >= 1350 OR screen_inches >= 55) AND (price >= 1400 OR screen_inches >= 56) AND (price >= 1450 OR screen_inches >= 57) AND (price >= 1500 OR screen_inches >= 58) AND (price >= 1
~~~~

Tokens entrée/sortie : 524/512 ; latence client : 8534.673 ms ; erreur : Generation reached the token limit..

### 117 — DSL-030 — M2 — JSON Schema

Demande : Je veux un ordinateur pas cher.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE price <= 100
~~~~

| Mesure | Valeur |
|---|---|
| Statut | unsupported |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | N/D / N/D / N/D |
| Score / précision / rappel / F1 | N/D / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 387.601 / 391.759 / 387.601 |
| Tokens entrée / sortie / total | 542 / 23 / 565 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
{
  "query": "FIND laptop WHERE price <= 100"
}
~~~~

Tokens entrée/sortie : 542/23 ; latence client : 387.601 ms ; erreur : aucune.

### 118 — DSL-030 — M3 — GBNF

Demande : Je veux un ordinateur pas cher.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE price <= 0
~~~~

| Mesure | Valeur |
|---|---|
| Statut | unsupported |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | N/D / N/D / N/D |
| Score / précision / rappel / F1 | N/D / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 141.685 / 144.614 / 141.685 |
| Tokens entrée / sortie / total | 526 / 9 / 535 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price <= 0
~~~~

Tokens entrée/sortie : 526/9 ; latence client : 141.685 ms ; erreur : aucune.

### 119 — DSL-030 — M4 — Post-validation

Demande : Je veux un ordinateur pas cher.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE price <= 0
~~~~

| Mesure | Valeur |
|---|---|
| Statut | unsupported |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | N/D / N/D / N/D |
| Score / précision / rappel / F1 | N/D / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 139.220 / 139.263 / 136.576 |
| Tokens entrée / sortie / total | 526 / 9 / 535 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price <= 0
~~~~

Tokens entrée/sortie : 526/9 ; latence client : 136.576 ms ; erreur : aucune.

### 120 — DSL-030 — M1 — Baseline

Demande : Je veux un ordinateur pas cher.

Sortie finale du moteur :

~~~~text
FIND laptop WHERE price <= 0
~~~~

| Mesure | Valeur |
|---|---|
| Statut | unsupported |
| Syntaxe / contraintes / validité opérationnelle | oui / oui / oui |
| Produits | N/D |
| Sémantique stricte / IDs exacts / équivalence | N/D / N/D / N/D |
| Score / précision / rappel / F1 | N/D / N/D / N/D / N/D |
| Latence moteur / durée commune / somme client (ms) | 134.009 / 137.771 / 134.009 |
| Tokens entrée / sortie / total | 526 / 9 / 535 |
| Tentatives | 1 |
| Audit des mesures | oui |
| Erreurs | aucune |

Tentative 1 — réponse brute :

~~~~text
FIND laptop WHERE price <= 0
~~~~

Tokens entrée/sortie : 526/9 ; latence client : 134.009 ms ; erreur : aucune.

## Fichiers et reproduction

manifest.json conserve les paramètres, métadonnées et empreintes ; generations.jsonl conserve les appels et prompts transmis ; evaluations.json conserve toutes les mesures et métriques. prompt_template.txt et runner_source.py archivent le template et le script exécutés. Cette archive n’est pas un second moteur. Le script refuse tout écrasement.

La synthèse entre versions et les limites sont dans docs/T2_RESULTS.md. Les commandes de reproduction sont python -m src.check_dsl_live --suite smoke ou --suite full depuis groupe-constrainai, avec le serveur local déjà prêt.
