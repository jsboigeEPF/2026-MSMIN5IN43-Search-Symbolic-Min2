# Plan de correction du notebook global après intégration de T1

Statut : implémenté lors de l'intégration globale. Voir [BENCHMARK.md](BENCHMARK.md) et
le notebook exécuté pour l'état livré. Le plan ci-dessous conserve les décisions
méthodologiques ; les quinze archives sont inchangées.

## 1. Sélection explicite des expériences

Épingler une seule série Full par tâche, afficher le chemin et la version :

| Tâche | Série retenue | Politique |
|---|---|---|
| T1 JSON | `json_full_20261206T133044Z` | V3 finale retenue (`json-extract-v3`), pas le nom technique initial json-v3. |
| T2 DSL | `t2_full_20261204T171906Z` | V3 finale retenue. |
| T3 configuration | `t3_full_20261205T235341Z` | V1 finale retenue, pas le Full V3 plus récent. |

Le mode principal ne choisit pas automatiquement le dernier dossier. Un identifiant
absent/incomplet déclenche un diagnostic, sans substitution silencieuse. Les Smoke
et versions alternatives sont consultables dans une vue de développement distincte,
jamais fusionnés avec le Full ni comptés comme observations indépendantes.

## 2. Adaptateurs de formats, sans modification des fichiers sources

- T1 : manifest + evaluations.json, avec runs.jsonl et summary.json pour contrôles.
- T2 : manifest + evaluations.json ; préserver les métriques et groupes exportés.
- T3 : manifest + runs.jsonl + summary.json ; reconnaître `real_local_T3_check`,
  les marqueurs `t3`, `config`, `z3` et le champ task lorsqu'il existe.
- Contrôler fin de série (`status=completed` pour T1), complétude, unicité des
  couples cas/méthode, ordre attendu et audits disponibles. Les anciennes archives
  sans status sont vérifiées par nombre de lignes et planned/completed_runs disponibles.
- Ne pas cacher un doublon avec drop_duplicates(keep='first') : signaler l'anomalie.
- Chaque adaptateur sélectionne explicitement ses champs. Éviter les collisions
  d'un aplatissement générique entre validation, opérationnel et évaluation.

## 3. Périmètres et dénominateurs

| Tâche | Métriques principales | Groupes séparés |
|---|---|---|
| T1 | Les 30 références valides | Smoke 6 fixé ; champ complémentaire non-null indéfini pour json-26 uniquement. |
| T2 | 28 recherches, filtre `include_in_supported_metrics` | Deux clarifications ; six cas de développement / 22 complémentaires. |
| T3 | 28 évaluables, filtre `evaluable` | 18 faisables / 10 infaisables ; deux exigences invalides. |

Afficher n et scored_runs pour chaque moyenne. Sorties invalides : score zéro.
Erreurs de génération/évaluation : score absent selon le protocole de chaque
archive ; elles ne sont jamais des réussites. UNKNOWN T3 reste non accepté et
compté à part, sans le transformer en UNSAT ou en succès.

Les coûts des cas exclus des taux principaux restent visibles séparément, ainsi
que les coûts tous cas. Ne pas comparer un coût sur 30 cas à un coût sur 28 cas
sans indiquer clairement le périmètre et présenter les moyennes par demande.

## 4. Définitions distinctes des métriques

- T1 : syntaxe ; conformité schéma ; score historique d'accord aux dix champs ;
  fully_correct = dix champs corrects ET génération sans erreur et opérationnelle.
  Ajouter le score macro sur champs non-null avec son nombre de cas définis.
- T2 : syntaxe/champs opérationnels ; fidélité sémantique stricte
  (`semantic_valid`) ; exactitude des IDs, équivalence des conditions, F1 distincts.
- T3 : syntaxe/structure ; validité globale incluant refus justifié ; configurations
  valides et refus justifiés/injustifiés séparés ; score partiel d'exigences.

Ces scores sémantiques ont des définitions différentes : pas de classement commun
comme s'ils mesuraient la même capacité. Graphiques par tâche, légendes explicites.
Le score T1 peut être élevé grâce aux nombreux nulls ; ne pas le présenter seul.

## 5. Coûts, audits et nouvelles tentatives

Privilégier engine_wall_ms (durée autour du moteur). Distinguer latence client,
latence renvoyée par le moteur et durée commune ; ne pas les additionner. M4 inclut
ses validations et nouvelles tentatives. Présenter tokens entrée/sortie/total,
appels réels, cas retentés, récupérations opérationnelles et échecs après nouvelle tentative.
Une récupération opérationnelle T1/T2 n'est pas forcément sémantiquement correcte.

Conserver les valeurs inconnues, jamais remplacées par zéro. Une visualisation de
compromis qualité/coût reste descriptive ; elle n'établit pas de causalité de
vitesse. Rappeler cache, échauffement, charge et absence de répétitions indépendantes.

## 6. Tests avant livraison du notebook

Extraire ultérieurement les adaptateurs dans une petite fonction/module d'analyse
avec fixtures réelles réduites en mémoire : T1, T2, T3, erreur serveur, UNKNOWN,
clarification, exigences invalides, source incomplète, doublon et token inconnu.

Vérifier notamment :

- T2 V3 : M1 28/28 opérationnels sur recherches, pas 29/30 tous cas.
- T3 V1 : M3 8/28 réponses correctes = deux configurations + six refus.
- La présence du Full T3 V3 ne remplace jamais V1.
- T1 : erreur serveur avec JSON exact non comptée correcte ; JSON invalide score 0.
- Aucune perte de métrique sémantique par collision avec un semantic_score=None opérationnel.
- Agrégats recalculés identiques aux exports retenus ; mêmes unités/dénominateurs.

Validation d’intégration : exécuter le notebook de bout en bout avec les trois séries
explicitement choisies, inspecter tableaux et figures et vérifier les valeurs
contre les rapports. Les tests/unités simulées ne sont pas des mesures LLM.


Mettre également à jour `notebooks/README.md` et `results/README.md` lors de cette
phase globale pour décrire les formats réels des trois tâches, sans réécrire leurs
archives. Ces documents globaux et le notebook sont désormais actualisés dans la phase
d’intégration, après fusion des trois tâches.
