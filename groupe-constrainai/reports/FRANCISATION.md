# Rapport de francisation de ConstrainAI

## Périmètre et reprise

La reprise a confirmé que les seules modifications présentes étaient celles de l’interface non publiée : aucune traduction n’avait été appliquée avant l’interruption. Le travail est resté dans `groupe-constrainai`, sur la branche `groupe-constrainai`, sans git add, commit, push, merge ni changement de branche.

## Interface

Les pages sont **Vue d'ensemble**, **Démonstration interactive**, **Expérimentations**, **Analyse comparative** et **Méthodologie**. Les titres, descriptions, boutons applicatifs, filtres, formulaires, compteurs, tableaux, explications de validation, légendes, axes et infobulles sont français. Les identifiants internes, URL de navigation, clés de session et formats de données restent inchangés.

Vocabulaire commun à l’interface, aux figures et à la documentation :

- M1 — Génération par prompt simple.
- M2 — Sorties structurées.
- M3 — Décodage guidé par grammaire.
- M4 — Post-validation et nouvelles tentatives.

Le thème, les couleurs, la structure des cinq pages et les fonctionnalités sont conservés. Les diagnostics français sont une présentation : les messages originaux des validateurs sont toujours consultables comme preuves, sans modification de leur contenu ni de leur verdict. Les démonstrations personnalisées restent sans score de référence ; aucune valeur inconnue n’est remplacée par zéro.

## Documentation

L’inventaire exhaustif des Markdown du projet est dans [INVENTAIRE.md](../docs/INVENTAIRE.md), hors environnements, caches et sorties de travail ignorées. Les documents déjà français ont été relus et harmonisés ; architecture, fiches T1/T3, provenance des données, documentation Streamlit, vérification initiale et scénario de soutenance ont été traduits.

Les quinze rapports historiques dans les sous-dossiers de `results/` sont intacts. Le [guide français séparé](../docs/ARCHIVES.md) explique leurs rubriques et renvoie aux synthèses françaises détaillées des trois tâches. Il ne prétend pas traduire les milliers de lignes de preuves originales. Aucun fichier ajouté dans une archive ni aucune empreinte réécrite.

## Notebook et graphiques

Le notebook a été exécuté intégralement hors ligne : neuf cellules de code, onze sections, aucune cellule en erreur. Les textes, commentaires destinés au lecteur et tableaux de présentation sont français. Les quinze figures ont été régénérées en PNG et SVG, avec les appellations M1–M4 harmonisées, les mêmes couleurs, données, axes numériques et dénominateurs. Seules les légendes longues ont nécessité un ajustement de taille de police. Les espaces de fin de ligne des exports SVG sont retirés sans changer leur rendu.

Les formules sont dans les modules scientifiques inchangés. Le notebook ne modifie que les libellés de présentation et n’ajoute aucune mesure. Les courbes de versions non mesurées restent absentes. Aucune moyenne sémantique globale n’est introduite.

## Vérifications numériques et intégrité

La représentation JSON canonique de toutes les données d’analyse des quinze expériences, avant et après traduction, est strictement identique. Elle inclut les agrégats, provenance et empreintes des archives. Son SHA-256 est :

`b2335358e906741af60d36e7bdb82f33671a7599d0cbf212527ba89e7f1fc8de`

La comparaison directe des valeurs avant/après réussit également : 936 évaluations historiques ; 360 finales, 344 principales et 16 particulières. Les expériences finales restent JSON Full V3, DSL Full V3 et Z3 Full V1.

Les 213 fichiers protégés du relevé de reprise sont inchangés octet pour octet : rapports et données expérimentales originaux, données/références JSON, prompts et métadonnées, schémas/grammaires, validateurs, moteur/client, scripts de génération, calculs du benchmark, et preuves des anciennes démonstrations. Les README de `data/` et `results/` ne font pas partie des données protégées : ce sont des documents explicitement traduisibles. Le notebook et le module de figures sont les seules présentations scientifiques autorisées à changer.

Preuve réutilisable : [FR_VERIFICATION.json](FR_VERIFICATION.json), avec les empreintes des fichiers protégés et l’égalité numérique. Les figures et captures sont des artefacts de présentation régénérables, pas des archives de génération.

## Tests et navigateur

La suite complète passe : **503 tests, 14 avertissements en 46,88 secondes**, soit les 495 existants et huit nouveaux tests linguistiques. Les nouveaux tests vérifient les noms de méthodes, cinq pages hors ligne, conservation des identifiants/dénominateurs et identité des hauteurs numériques d’un graphique. Les attentes textuelles des tests d’interface ont été adaptées, sans suppression ni désactivation.

Les avertissements sont des dépréciations des dépendances Matplotlib/Pyparsing, sans échec. Aucune dépendance n’a été changée pour les masquer.

Les cinq pages ont été contrôlées dans le navigateur réel. Les captures JPEG françaises remplacent les anciennes captures d’interface sous `reports/ui/screenshots/`. Un contrôle à 390 px a aussi été réalisé, puis les dimensions temporaires réinitialisées. Aucun bouton de génération ni de vérification du serveur LLM n’a été actionné.

## Éléments volontairement conservés dans leur forme originale

- Prompts, demandes de benchmark, sorties du modèle et références : preuves scientifiques à ne pas traduire ni réinterpréter.
- Rapports historiques sous `results/<expérience>/` et JSON des anciens contrôles de démonstration : empreintes conservées.
- Identifiants de code, clés JSON/CSV, noms de fichiers, commandes, URL, paramètres, catégories techniques et codes de contraintes : compatibilité et reproductibilité.
- Smoke et Full : noms techniques des suites historiques, explicités comme suite réduite et suite complète.
- JSON Schema, GBNF, Lark, Z3, SAT/UNSAT/UNKNOWN, F1, tokens et titres bibliographiques : termes ou noms techniques conservés avec explication française.
- Quelques commandes natives de Streamlit 1.41 (par exemple « Fullscreen », « Download as CSV », « Copy to clipboard », libellés d’accessibilité « Selected ») restent fournies en anglais par le framework. Elles ne sont pas des textes applicatifs ; les traduire nécessiterait de modifier le frontal de la dépendance. Elles sont signalées plutôt que masquées, afin de conserver les fonctionnalités et l’accessibilité. Les commandes et tableaux propres à ConstrainAI sont français.

## Fichiers et publication

[FR_FICHIERS.txt](FR_FICHIERS.txt) donne la liste exacte des fichiers créés ou modifiés proposés au dépôt, incluant l’interface toujours non publiée et l’harmonisation. Les sorties de travail sous `outputs/` sont ignorées et ne sont pas proposées. L’inventaire Markdown indique séparément tous les originaux protégés, même inchangés.

Aucune génération LLM et aucune nouvelle expérience n’ont été réalisées pendant la francisation. Les quatre appels de démonstration de la phase précédente sont conservés comme historique et ne sont pas rejoués. Aucun changement de résultat scientifique, de politique de validation, de méthode, de modèle ou de paramètre.

Le contrôle final couvre branche/index, git diff --check, absence de secret et de chemin personnel dans les éléments proposés. Publication en attente de validation.
