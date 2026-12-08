# Finition visuelle et ergonomique de ConstrainAI

## Périmètre

Finition de l’interface et de sa documentation, après validation de la francisation. Branche `groupe-constrainai`, base `edc9ca5`. Aucun ajout à l’index, commit, push, merge ni changement de branche. Aucun appel LLM ni nouvelle expérience. Les démonstrations antérieures dans `demo_checks/` sont conservées sans être rejouées.

## Corrections réalisées

- **Graphiques :** données natives conservées, ordre explicite M1 → M4 pour les barres, couleurs et légendes. Légendes horizontales au-dessus des figures ; titres lisibles hors du canevas et axes français répartis sur plusieurs lignes. Désactivation de la suppression automatique des libellés, notamment sur la comparaison de quatre métriques à 390 px. Échelle initiale des taux de 0 à 100 %.
- **Interaction :** le défilement normal ne provoque plus de zoom involontaire. Maj + molette conserve le zoom vertical volontaire ; le double-clic réinitialise la sélection. Infobulles, plein écran et exports restent disponibles.
- **Évolution des prompts :** correction d’une erreur de rendu Vega-Lite « Duplicate signal name ». La ligne et ses points sont désormais des couches explicites, avec la sélection associée à la ligne. Les Full restent représentés par des points sans ligne suggérant une V2 mesurée. Les valeurs et expériences ne changent pas.
- **Tableaux :** tri stable par expérience/cas puis M1 → M4, appliqué aussi à l’inspecteur. Libellés français conservés, largeurs ajustées selon le contenu et hauteur limitée pour les grandes listes. La synthèse principale à cinq colonnes tient sans défilement à 1440 px ; les matrices larges restent défilables, avec une indication visible. Les valeurs inconnues restent inconnues.
- **Cartes :** grille adaptative, hauteur minimale homogène de 134 px, espace réservé aux libellés et valeurs non tronquées. Les cinq cartes de l’accueil utilisent deux colonnes à 390 px. Les trois cartes de tâches s’empilent sur mobile.
- **Validation :** verdict opérationnel français immédiatement lisible ; messages explicatifs conservés ; JSON technique original accessible dans un panneau dédié. Les champs d’hallucination et d’omission sont nommés en français, sans changer l’évaluation.
- **Navigation et pédagogie :** parcours conseillé dans le menu, rappel de navigation mobile, marge supérieure évitant le recouvrement par la barre Streamlit. Les mécanismes et limites des quatre méthodes sont présentés dans des panneaux dépliables, sans phrases coupées dans une ligne de tableau.

Le thème, les couleurs des méthodes, les cinq pages, les filtres, formulaires, téléchargements, preuves, références et tentatives sont conservés. Une chaîne anglaise résiduelle pour l’absence de référence a été remplacée dans la présentation.

## Vérification dans le navigateur

Les cinq pages ont été contrôlées à **1440 × 1000** et **390 × 844**. Les trois graphiques de la vue d’ensemble ont été ouverts. L’analyse comparative a été vérifiée pour JSON, DSL et Z3, avec les vues de validité/fidélité, les coûts, les configurations/refus et les évolutions Smoke/Full. L’erreur de graphique découverte pendant ce contrôle a été corrigée puis son rendu revérifié.

Sur l’accueil mobile : largeur du document 390 px pour un écran de 390 px ; hauteurs des cinq cartes `[134, 134, 134, 134, 134]`. Sur l’analyse comparative ordinateur : largeur du document 1440 px pour un écran de 1440 px ; hauteurs des quatre cartes `[134, 134, 134, 134]`. Les tableaux et blocs de preuves peuvent défiler à l’intérieur de leur conteneur.

Le formulaire a été parcouru sans utiliser « Vérifier le serveur local » ni « Générer ». La sélection des méthodes et la navigation ne déclenchent aucune génération. Les dimensions temporaires du navigateur ont été réinitialisées.

### Captures actualisées

Les cinq pages sur ordinateur : [accueil](screenshots/overview.jpg), [démonstration](screenshots/live.jpg), [archives](screenshots/experiments.jpg), [analyse](screenshots/benchmark.jpg), [méthodologie](screenshots/methodology.jpg).

Les cinq pages sur mobile : [accueil](screenshots/mobile.jpg), [démonstration](screenshots/mobile_live.jpg), [archives](screenshots/mobile_experiments.jpg), [analyse](screenshots/mobile_benchmark.jpg), [méthodologie](screenshots/mobile_methodology.jpg).

Contrôles complémentaires : [graphique principal](screenshots/overview_chart.jpg), [graphique Z3](screenshots/z3_chart.jpg), [validation](screenshots/validation.jpg), [évolution DSL](screenshots/evolution.jpg), [cartes mobiles](screenshots/mobile_cards.jpg), [menu mobile](screenshots/mobile_navigation.jpg), [graphique principal mobile](screenshots/mobile_overview_chart.jpg), [comparaison mobile](screenshots/mobile_benchmark_chart.jpg). Ces 18 captures sont des preuves de présentation prises pendant la finition, pas des générations expérimentales.

## Tests et intégrité

Commande : `python -m pytest -q`.

**509 tests réussis, 14 avertissements de dépréciation Matplotlib/Pyparsing, en 56,06 secondes.** Aucun test supprimé ou désactivé. Les six nouveaux tests couvrent le tri sans mutation des sources, l’ordre de l’inspecteur, les légendes/axes et valeurs inconnues des graphiques, et les tableaux/graphiques des trois tâches hors ligne. Les tests existants de navigation, validation, références et démonstrations simulées restent actifs.

Les 213 fichiers protégés sont identiques octet pour octet au relevé de francisation. L’analyse canonique des 15 expériences et 936 évaluations est strictement égale à la référence avant traduction : SHA-256 `b2335358e906741af60d36e7bdb82f33671a7599d0cbf212527ba89e7f1fc8de`. Les 360 évaluations finales, 344 principales et 16 particulières sont inchangées. Aucun prompt, validateur, moteur, cas, référence, schéma, grammaire ou archive expérimentale n’a été modifié.

`git diff --check` ne signale aucune erreur. Le contrôle des fichiers proposés n’a détecté aucun motif de clé privée, jeton d’accès ou chemin personnel absolu ; aucun fichier ne dépasse 5 Mio. Ce contrôle par motifs complète la revue des modifications et ne constitue pas un détecteur universel de données sensibles.

Preuves structurées : [VERIFICATION_VISUELLE.json](VERIFICATION_VISUELLE.json). Liste exacte incluant interface, francisation et finition : [PUBLICATION_FILES.txt](PUBLICATION_FILES.txt), également disponible dans [FR_FICHIERS.txt](../FR_FICHIERS.txt). Les sorties de travail ignorées sous `outputs/` ne sont pas proposées à la publication.

## Limites restantes

- Les commandes natives de Streamlit restent parfois en anglais ; la dépendance n’est pas modifiée.
- Les grandes matrices, noms techniques d’expériences et preuves JSON nécessitent un défilement horizontal, particulièrement sur mobile. Les tableaux simples sont adaptés à l’ordinateur ; toutes les colonnes restent accessibles.
- Plusieurs méthodes ont exactement les mêmes valeurs et leurs courbes/points se superposent. Les infobulles et tableaux permettent de lire les valeurs ; aucun décalage artificiel n’a été ajouté aux résultats.
- Le contrôle responsive utilise un navigateur redimensionné, pas des appareils physiques ni une certification d’accessibilité exhaustive. Les styles ciblent Streamlit 1.41 ; une mise à niveau nécessitera une nouvelle vérification.
- Aucun essai LLM réel n’a été rejoué. Les tests des démonstrations utilisent un client simulé ; les anciens appels réels restent documentés séparément.

Publication Git en attente de validation de Yousra.
