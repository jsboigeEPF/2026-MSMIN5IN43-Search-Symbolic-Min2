# T2 — Synthèse expérimentale définitive

## Protocole et séries conservées

Les expériences utilisent le moteur commun existant et le même Qwen2.5-1.5B-Instruct Q4_K_M local : température 0, graine 42, limite 512 tokens, délai 120 s. M4 conserve trois tentatives au maximum. Grammaires, schéma JSON, validateur, références et score ne changent pas entre versions. Aucun nettoyage automatique des réponses n’est appliqué.

Les six demandes de développement sont DSL-002, DSL-005, DSL-006, DSL-015, DSL-016 et DSL-022. Le protocole est identique : appels séquentiels, ordre de méthodes décalé par cas, sans génération d’échauffement. Le script utilise validate pendant la génération ; toutes les références sont évaluées après la dernière génération de la série.

| Prompt et périmètre | Évaluations | Appels réels | Résultats détaillés |
|---|---:|---:|---|
| V1 — initial, 6 cas | 24 | 27 | [Rapport](../results/t2_local_20261204T155540Z/REPORT.md) |
| V2 — première révision, 6 cas | 24 | 36 | [Rapport](../results/t2_smoke_20261204T164615Z/REPORT.md) |
| V2 — 28 recherches + 2 clarifications | 120 | 180 | [Rapport](../results/t2_full_20261204T164643Z/REPORT.md) |
| V3 — correction finale, 6 cas | 24 | 24 | [Rapport](../results/t2_smoke_20261204T171843Z/REPORT.md) |
| V3 retenu — 28 recherches + 2 clarifications | 120 | 120 | [Rapport](../results/t2_full_20261204T171906Z/REPORT.md) |

Les trois séries précédentes sont conservées intégralement. Les archives peuvent employer le terme « final » pour l’état retenu à leur date ; V3 est la version définitive de cette livraison. Les 22 recherches complémentaires appartiennent au même jeu synthétique connu et ne constituent pas un jeu de test totalement indépendant. La comparaison des prompts est une phase de développement.

## Comparaison des trois versions sur les mêmes six demandes

### V1 — initial

| Méthode | Cas | Syntaxe | Opérationnel | Sémantique stricte | IDs exacts | Équivalence | Score moyen | Précision (n) | Rappel (n) | F1 (n) | Tokens E / S / total | Durée commune moy. ms | Appels |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| M1 — Génération par prompt simple | 6 | 4 | 4 | 1 | 2 | 1 | 0.283 | 0.750 (4) | 0.562 (4) | 0.600 (4) | 1408 / 107 / 1515 | 467.008 | 6 |
| M2 — JSON Schema | 6 | 0 | 0 | 0 | 0 | 0 | 0.000 | N/D (0) | N/D (0) | N/D (0) | 1504 / 168 / 1672 | 485.941 | 6 |
| M3 — Décodage guidé par grammaire | 6 | 6 | 6 | 1 | 3 | 1 | 0.367 | 0.667 (6) | 0.542 (6) | 0.567 (6) | 1408 / 117 / 1525 | 462.508 | 6 |
| M4 — Post-validation et nouvelles tentatives | 6 | 5 | 5 | 1 | 2 | 1 | 0.283 | 0.600 (5) | 0.450 (5) | 0.480 (5) | 2229 / 149 / 2378 | 427.794 | 9 |

### V2 — première révision

| Méthode | Cas | Syntaxe | Opérationnel | Sémantique stricte | IDs exacts | Équivalence | Score moyen | Précision (n) | Rappel (n) | F1 (n) | Tokens E / S / total | Durée commune moy. ms | Appels |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| M1 — Génération par prompt simple | 6 | 0 | 0 | 0 | 0 | 0 | 0.000 | N/D (0) | N/D (0) | N/D (0) | 3094 / 108 / 3202 | 543.853 | 6 |
| M2 — JSON Schema | 6 | 2 | 2 | 2 | 2 | 2 | 0.333 | 1.000 (2) | 1.000 (2) | 1.000 (2) | 3190 / 162 / 3352 | 476.603 | 6 |
| M3 — Décodage guidé par grammaire | 6 | 6 | 6 | 4 | 4 | 4 | 0.667 | 0.667 (6) | 0.667 (6) | 0.667 (6) | 3094 / 90 / 3184 | 288.721 | 6 |
| M4 — Post-validation et nouvelles tentatives | 6 | 0 | 0 | 0 | 0 | 0 | 0.000 | N/D (0) | N/D (0) | N/D (0) | 9798 / 324 / 10122 | 960.892 | 18 |

### V3 — correction finale retenue

| Méthode | Cas | Syntaxe | Opérationnel | Sémantique stricte | IDs exacts | Équivalence | Score moyen | Précision (n) | Rappel (n) | F1 (n) | Tokens E / S / total | Durée commune moy. ms | Appels |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| M1 — Génération par prompt simple | 6 | 6 | 6 | 5 | 5 | 5 | 0.833 | 0.833 (6) | 0.833 (6) | 0.833 (6) | 3190 / 90 / 3280 | 501.757 | 6 |
| M2 — JSON Schema | 6 | 4 | 4 | 4 | 4 | 4 | 0.667 | 1.000 (4) | 1.000 (4) | 1.000 (4) | 3286 / 158 / 3444 | 500.501 | 6 |
| M3 — Décodage guidé par grammaire | 6 | 6 | 6 | 5 | 5 | 5 | 0.833 | 0.833 (6) | 0.833 (6) | 0.833 (6) | 3190 / 90 / 3280 | 272.833 | 6 |
| M4 — Post-validation et nouvelles tentatives | 6 | 6 | 6 | 5 | 5 | 5 | 0.833 | 0.833 (6) | 0.833 (6) | 0.833 (6) | 3190 / 90 / 3280 | 272.519 | 6 |

Sur les six cas, M2 perd les réussites DSL-002 et DSL-022 de V2, mais gagne DSL-005, DSL-006, DSL-015 et DSL-016. Son progrès de 2 à 4 réussites ne signifie donc pas une amélioration sur chaque demande.

Les compteurs de réussite sont des nombres de cas. Les moyennes de précision, rappel et F1 portent sur les sorties exécutables, avec leurs dénominateurs entre parenthèses. Le score moyen inclut les sorties invalides avec score 0. Un F1 conditionnel élevé, calculé sur peu de sorties, ne représente pas un taux de réussite global.

### Choix du prompt final

V2 améliorait M2/M3 mais dégradait M1/M4 : Query:, Markdown et le mot littéral category apparaissaient dans les sorties. La correction V3 retire les préfixes des exemples, décrit directement les quatre types autorisés, évite les modèles de syntaxe contenant category et rend le texte commun neutre sur l’enveloppe. Les règles sémantiques et les exemples numériques sont conservés. Seule M2 reçoit la consigne JSON spécifique déjà présente dans le moteur.

Le choix V3 a été fixé après les six cas, avant l’évaluation complète : 22 sorties opérationnellement valides et 19 réussites sémantiques sur 24, contre 8 et 6 pour V2, et 15 et 3 pour V1. Les tokens totaux sont 13 284 pour V3, contre 19 860 pour V2 et 7 090 pour V1. V3 améliore donc fortement les réussites et coûte moins que V2 grâce à l’absence de nouvelles tentatives ; son prompt reste plus long et plus coûteux que V1. Les durées varient avec l’ordre, le cache et la charge non contrôlés : aucune conclusion causale de vitesse n’en est tirée.

Le [gabarit de prompt exact V3](../results/t2_full_20261204T171906Z/prompt_template.txt) est archivé. Son SHA-256 est `e4e0c06b4de66464b9f12b55308593345c388605f2090a6a00b8aea897b35e4f`. Les manifests donnent les empreintes des fichiers. Le gabarit de prompt et le script sont identiques entre les deux séries V3. Aucune autre optimisation n’a suivi cette correction.

## Résultats définitifs : 28 recherches prises en charge

| Méthode | Cas | Syntaxe | Opérationnel | Sémantique stricte | IDs exacts | Équivalence | Score moyen | Précision (n) | Rappel (n) | F1 (n) | Tokens E / S / total | Durée commune moy. ms | Appels |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| M1 — Génération par prompt simple | 28 | 28 | 28 | 23 | 23 | 23 | 0.833 | 0.839 (28) | 0.857 (28) | 0.845 (28) | 14822 / 343 / 15165 | 222.555 | 28 |
| M2 — JSON Schema | 28 | 21 | 21 | 19 | 19 | 19 | 0.690 | 0.929 (21) | 0.952 (21) | 0.937 (21) | 15270 / 667 / 15937 | 439.426 | 28 |
| M3 — Décodage guidé par grammaire | 28 | 28 | 28 | 23 | 23 | 23 | 0.833 | 0.839 (28) | 0.857 (28) | 0.845 (28) | 14822 / 343 / 15165 | 227.538 | 28 |
| M4 — Post-validation et nouvelles tentatives | 28 | 28 | 28 | 23 | 23 | 23 | 0.833 | 0.839 (28) | 0.857 (28) | 0.845 (28) | 14822 / 343 / 15165 | 219.292 | 28 |

M1, M3 et M4 produisent les mêmes sorties finales sur ces 28 demandes. La grammaire ne donne donc ici aucun gain sémantique supplémentaire par rapport à la baseline corrigée ; M4 n’effectue aucun nouvelle tentative car toutes ses premières sorties sont opérationnellement valides. Une correction sémantique ne pourrait pas déclencher de nouvelle tentative sans réintroduire le biais des références.

### Six demandes de développement répétées dans la série finale

| Méthode | Cas | Syntaxe | Opérationnel | Sémantique stricte | IDs exacts | Équivalence | Score moyen | Précision (n) | Rappel (n) | F1 (n) | Tokens E / S / total | Durée commune moy. ms | Appels |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| M1 — Génération par prompt simple | 6 | 6 | 6 | 5 | 5 | 5 | 0.833 | 0.833 (6) | 0.833 (6) | 0.833 (6) | 3190 / 90 / 3280 | 265.851 | 6 |
| M2 — JSON Schema | 6 | 4 | 4 | 4 | 4 | 4 | 0.667 | 1.000 (4) | 1.000 (4) | 1.000 (4) | 3286 / 158 / 3444 | 494.851 | 6 |
| M3 — Décodage guidé par grammaire | 6 | 6 | 6 | 5 | 5 | 5 | 0.833 | 0.833 (6) | 0.833 (6) | 0.833 (6) | 3190 / 90 / 3280 | 278.833 | 6 |
| M4 — Post-validation et nouvelles tentatives | 6 | 6 | 6 | 5 | 5 | 5 | 0.833 | 0.833 (6) | 0.833 (6) | 0.833 (6) | 3190 / 90 / 3280 | 263.700 | 6 |

### Vingt-deux demandes complémentaires

| Méthode | Cas | Syntaxe | Opérationnel | Sémantique stricte | IDs exacts | Équivalence | Score moyen | Précision (n) | Rappel (n) | F1 (n) | Tokens E / S / total | Durée commune moy. ms | Appels |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| M1 — Génération par prompt simple | 22 | 22 | 22 | 18 | 18 | 18 | 0.833 | 0.841 (22) | 0.864 (22) | 0.848 (22) | 11632 / 253 / 11885 | 210.747 | 22 |
| M2 — JSON Schema | 22 | 17 | 17 | 15 | 15 | 15 | 0.697 | 0.912 (17) | 0.941 (17) | 0.922 (17) | 11984 / 509 / 12493 | 424.310 | 22 |
| M3 — Décodage guidé par grammaire | 22 | 22 | 22 | 18 | 18 | 18 | 0.833 | 0.841 (22) | 0.864 (22) | 0.848 (22) | 11632 / 253 / 11885 | 213.548 | 22 |
| M4 — Post-validation et nouvelles tentatives | 22 | 22 | 22 | 18 | 18 | 18 | 0.833 | 0.841 (22) | 0.864 (22) | 0.848 (22) | 11632 / 253 / 11885 | 207.180 | 22 |

Les six cas de développement ont les mêmes sorties finales dans la série courte V3 et la série complète V3 ; ils ne deviennent pas des cas indépendants par leur répétition.

## Améliorations, régressions et erreurs restantes

- M1 et M4 passent de 0 à 28 sorties valides et 23 réussites strictes sur les 28 recherches, par rapport à V2. Les erreurs de préfixe et Markdown disparaissent sur ce périmètre. M2 passe de 15 à 21 sorties valides et de 14 à 19 réussites strictes.
- M3 régresse de 24 à 23 réussites strictes sur les 28 recherches : V3 corrige DSL-016 mais introduit des confusions stockage/stock pour DSL-008 et DSL-009. Le gain sur les six cas ne prédisait pas cette régression complémentaire. Cette baisse est conservée et n’a entraîné aucune nouvelle optimisation.
- M1/M3/M4 commettent cinq erreurs identiques : DSL-008 et DSL-009 utilisent stock au lieu de storage_gb ; DSL-011 traduit moins de 350 par <= 350 ; DSL-015 remplace OR par AND ; DSL-019 traduit moins de 24 pouces par <= 24. DSL-019 obtient un crédit partiel (F1 2/3, score 1/3).
- Sur l’ensemble complet, M2 gagne 12 réussites strictes et en perd 7 par rapport à V2 : les pertes sont DSL-002, DSL-017, DSL-018, DSL-020, DSL-022, DSL-024 et DSL-028. Le gain net de 14 à 19 ne masque pas ces régressions.
- Les sept chaînes M2 invalides concernent DSL-002, 017, 018, 019, 020, 022 et 028 : FIND manque, et parfois WHERE. Deux autres sorties sont valides mais fausses : DSL-011 et DSL-024, où une borne stricte devient inclusive. Le schéma garantit l’enveloppe JSON, pas le contenu DSL.
- Les 36 enveloppes M2 des deux nouvelles séries respectent QUERY_SCHEMA. Il n’y a aucune erreur HTTP ni timeout enregistré, et aucune erreur de référence ou de calcul sémantique. Les seules erreurs de génération V3 sont les trois limites de tokens décrites ci-dessous.
- La comparaison n’isole pas causalement chaque modification du prompt. Elle montre une forte sensibilité du couple modèle/prompt et ne prouve pas une supériorité générale de M1, M2, M3 ou M4.

## Clarifications : huit évaluations séparées

Le score, précision/rappel/F1, correspondance exacte et équivalence restent indisponibles pour ces demandes hors évaluation de recherche. Aucun taux automatique de clarification réussie n’est calculé. Leur annotation ne pilote jamais les appels ou nouvelles tentatives.

| Cas | Méthode | Observation sur la sortie réelle | Opérationnel | Tokens E / S / total | Durée commune ms | Appels | Erreur de génération |
|---|---|---|---|---|---:|---:|---|
| DSL-029 | M1 — Génération par prompt simple | Recherche longue répétitive ; texte intégral dans le rapport | non | 524 / 512 / 1036 | 8360.404 | 1 | `Generation reached the token limit.` |
| DSL-029 | M2 — JSON Schema | monitor WHERE screen_cable = 'USB-C' | non | 540 / 22 / 562 | 418.671 | 1 | aucune |
| DSL-029 | M3 — Décodage guidé par grammaire | Recherche longue répétitive ; texte intégral dans le rapport | non | 524 / 512 / 1036 | 8485.830 | 1 | `Generation reached the token limit.` |
| DSL-029 | M4 — Post-validation et nouvelles tentatives | Recherche longue répétitive ; texte intégral dans le rapport | non | 524 / 512 / 1036 | 8535.245 | 1 | `Generation reached the token limit.` |
| DSL-030 | M2 — JSON Schema | FIND laptop WHERE price <= 100 | oui | 542 / 23 / 565 | 391.759 | 1 | aucune |
| DSL-030 | M3 — Décodage guidé par grammaire | FIND laptop WHERE price <= 0 | oui | 526 / 9 / 535 | 144.614 | 1 | aucune |
| DSL-030 | M4 — Post-validation et nouvelles tentatives | FIND laptop WHERE price <= 0 | oui | 526 / 9 / 535 | 139.263 | 1 | aucune |
| DSL-030 | M1 — Génération par prompt simple | FIND laptop WHERE price <= 0 | oui | 526 / 9 / 535 | 137.771 | 1 | aucune |

DSL-029 demande une connexion USB-C hors langage. M1, M3 et M4 produisent des recherches répétitives jusqu’à la limite de 512 tokens ; M2 invente un champ screen_cable. Les trois erreurs `Generation reached the token limit.` sont conservées. Le moteur arrête M4 sur erreur de génération, donc une seule tentative est faite sur ce cas ; il ne s’agit pas de nouvelles tentatives manquants ou d’un changement de limite.
DSL-030 demande un ordinateur « pas cher » sans seuil : M1/M3/M4 inventent price <= 0, M2 price <= 100. Ces requêtes peuvent être opérationnellement valides mais ne constituent pas des clarifications adéquates. La grammaire et le schéma n’ont pas de variante de clarification.
Sur erreur de génération, le moteur marque la validation comme échouée sans appeler le parseur : ne pas interpréter ce booléen comme une preuve que le texte partiel enfreint GBNF. Les sorties intégrales et erreurs sont dans le rapport et les JSON.
Les huit clarifications coûtent 5 840 tokens et huit appels, séparés des 61 432 tokens et 112 appels des recherches. La série complète comporte 120 évaluations et 120 appels.

## Mesures, intégrité et reproductibilité

M1–M3 conservent une latence native de client HTTP ; M4 conserve la durée de sa boucle complète. La durée commune mesurée autour de GenerationEngine.run inclut validations et extraction M2, mais exclut évaluation de référence et écriture des journaux. Les coûts M4 cumulent toutes les tentatives ; sur V3, toutes les exécutions s’arrêtent après un appel, par validité opérationnelle ou par erreur de génération.
Les audits vérifient le nombre de tentatives, les cumuls de tokens et les périmètres de durées. Les valeurs manquantes ne sont pas estimées. Cache, échauffement et charge ne sont pas contrôlés ; aucune durée n’est une mesure pure du décodage serveur. L’identité annoncée, la quantification et le build sont enregistrés, pas une empreinte des poids. La reproductibilité bit à bit entre installations n’est pas garantie.
Les dossiers conservent manifests, réponses brutes, prompts transmis, métriques et rapports. Les deux séries V3 archivent aussi le gabarit de prompt et le script exécutés. Les trois séries antérieures sont inchangées. Les instructions d’installation et de lancement sont dans le README ; les détails des interfaces et métriques dans [DSL.md](DSL.md).

## Vérifications et état de livraison

La suite Python contient 164 tests réussis, dont 120 tests DSL et 7 tests du script de mesure avec clients simulés. Ces tests sont distincts des nouvelles générations réelles. Le contrôle natif facultatif confirme 413 chaînes concordantes entre Lark et llama.cpp ; ce n’est pas une preuve formelle sur toutes les chaînes.
T2 dispose des interfaces nécessaires à son intégration : build_prompt, QUERY_SCHEMA, load_grammar, validate puis evaluate après génération. Aucun contrat commun ni fichier JSON/Z3 n’est modifié pour cette livraison. Le raccordement au benchmark des trois tâches et Streamlit restent des travaux collectifs à réaliser ; la compatibilité des signatures n’en constitue pas une validation complète.
Le prompt V3 est figé pour publication, avec ses échecs et les limites du domaine numérique, du catalogue synthétique et du score méthodologique. Aucune amélioration supplémentaire n’a été effectuée après cette correction finale.

Les messages techniques entre accents graves sont les preuves originales : « Generation reached the token limit. » signifie que la génération a atteint la limite de tokens. Ils ne sont pas modifiés dans les archives.
