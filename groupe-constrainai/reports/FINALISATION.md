# Finalisation ciblée de ConstrainAI — 7 décembre 2026

## Périmètre et état Git

Corrections autorisées après l’audit final, sur `groupe-constrainai`, base `edc9ca5`. Aucun `git add`, commit, push, merge ou changement de branche ; aucune mise à jour de la PR GitHub #4. L’index est inchangé. Tous les changements sont limités au dossier du groupe. Les documents officiels du professeur et les slides n’ont pas été modifiés pendant cette finalisation.

La référence distante locale `origin/groupe-constrainai` et HEAD sont identiques. Ce constat porte sur la référence disponible localement, pas sur l’absence garantie de changements distants futurs ; renouveler le contrôle avant publication.

## Corrections réalisées

| Élément | Modification et preuve |
|---|---|
| README | Documentation du projet, des trois tâches, des quatre méthodes, des résultats expérimentaux, de l'installation et des limites. Présentation des contributions individuelles, de l'organisation collaborative, de la traçabilité du développement et de l'utilisation des assistants IA. Les slides manquantes sont explicitement signalées. |
| Installation | [Guide commun](../docs/INSTALLATION.md) : Python, dépendances, analyse hors ligne, notebook, tests, Streamlit, configuration, llama.cpp et téléchargement officiel. Les commandes proposées ne sont pas présentées comme des commandes historiques exactes. Les paramètres T2 sont explicites, sans modification des sources archivées. |
| Client LLM | Seuls les replis des deux variables d’environnement vides `LLM_BASE_URL` et `LLM_MODEL` changent dans `src/llm.py`. Les paramètres explicites, les requêtes de génération et le reste du client sont identiques. Quatre nouveaux tests couvrent valeurs absentes, vides, exemple `.env` et valeurs explicites. |
| Licences | MIT confirmée par @Yousra-ai-dotcom pour code et données du groupe ; notice amont conservée dans [LICENSE](../LICENSE). [Inventaire officiel](../docs/LICENCES.md), sans redistribution des dépendances ni des poids. |
| Références | [Bibliographie](../docs/REFERENCES.md), distinction entre outils évalués et ressources de contexte. |
| Notebook | Tableaux M1–M4, trois en-têtes traduits, distinction entre dernière réponse brute du LLM et sortie interprétée du moteur pour T2 M2. Deux tests de présentation sur les archives réelles. |
| Analyse comparative | Le filtre ne s’applique qu’à la validité/fidélité. Une sélection JSON vide ne masque plus les coûts ni l’évolution. Les coûts portent sur 30 cas ; les groupes T3 18 faisables/10 infaisables sont explicitement indépendants du filtre. |
| Tableaux | Largeurs tenant compte des valeurs ; identifiants et contenus scientifiques inchangés. Trois tests de largeur et de périmètres. |
| Graphiques inconnus | Le contrôle navigateur a détecté un NaN transmis au JSON pour les cas T3 non évaluables. La sérialisation graphique transmet maintenant `null`, sans barre inventée à zéro. Un test reproduit ces archives réelles et exige du JSON strict. Aucun agrégat n’est modifié. |
| PR professeur | [Titre et corps proposés localement](PR_PROFESSEUR.md), suivant le modèle officiel. La checklist conserve les slides et les déclarations non attestées décochées. |

## Tests et installation

Commande depuis le dossier du groupe :

```sh
python -m pytest -q
```

Exécution complète courante : **519 tests réussis, 14 avertissements en 50,24 s**. Les 509 tests de départ sont conservés ; dix vérifications nouvelles couvrent configuration, présentation, filtres, notebook et inconnues graphiques. Aucun test désactivé ni supprimé. Les avertissements sont des dépréciations des dépendances Matplotlib/Pyparsing ; aucune dépendance n’est changée pour les masquer.

Les tests utilisent des clients simulés et les archives, sans appel LLM réel. L’intégration du benchmark est aussi exercée dans un sous-processus dont les connexions réseau sont interdites.

Une installation distincte de Python et de `requirements.txt` a été réalisée pendant l’audit, hors du projet ; `pip check` confirme l’absence de dépendance cassée. La suite actuelle y passe également depuis le dossier du groupe : **519 tests, 14 avertissements en 49,23 s**. Les versions transitives ne sont pas verrouillées et aucune installation multi-système n’est certifiée. La compilation de llama.cpp et le téléchargement des poids ne sont pas relancés pendant cette livraison : seules leurs sources officielles et la cohérence des instructions sont vérifiées.

## Notebook, figures et résultats numériques

Le notebook a été exécuté intégralement hors ligne : **9 cellules de code, aucune sortie d’erreur de cellule, 15 PNG et 15 SVG exportés**. Les figures conservent leurs données ; les changements sont linguistiques et de présentation. Les quinze SVG sont analysables et les quinze PNG sont lisibles.

Les données complètes de `analysis_bundle(load_history())` sont strictement égales à la copie antérieure à ces corrections. Empreinte SHA-256 du JSON canonique obtenu avec `json.dumps(bundle, sort_keys=True)` :

```text
b2335358e906741af60d36e7bdb82f33671a7599d0cbf212527ba89e7f1fc8de
```

Les 15 expériences / 936 évaluations, 904 principales / 32 particulières, restent inchangées. La sélection finale reste 360 évaluations, 344 principales et 16 particulières : T1 V3, T2 V3, T3 V1. **744 comparaisons numériques** des tableaux détaillés T1/T2/T3 n’ont aucune discordance avec les agrégats recalculés.

Les références des 90 cas ont été revérifiées ; la faisabilité T3 a aussi été recoupée par énumération indépendante du catalogue. Les 933 sorties sans erreur ont été revérifiées avec les validateurs actifs, sans discordance. Les trois erreurs de génération archivées restent conservées comme erreurs ; les 360 premiers prompts finaux correspondent aux constructeurs actifs, en tenant compte de l’enveloppe M2 T2.

Une limitation du milieu d’exécution produit un avertissement `psutil` lors de la fermeture du noyau Jupyter (inspection système non autorisée). Les cellules sont terminées, aucune n’a de sortie d’erreur et le notebook sauvegardé est complet ; cet avertissement de fermeture n’est pas masqué.

## Navigateur et captures

Les cinq pages ont été parcourues dans le navigateur : Vue d’ensemble, Démonstration interactive, Expérimentations, Analyse comparative, Méthodologie. Les données archivées et graphiques sont disponibles sans serveur LLM ; aucun bouton de génération ni de vérification du serveur n’a été utilisé.

Contrôles ciblés : graphiques de la vue d’ensemble, consultation des sorties et références, filtre JSON sans cas particuliers avec accès maintenu aux coûts, groupes T3 18/10, et suppression de l’erreur graphique sur les deux exigences invalides. Affichage ordinateur contrôlé à 1 440 × 1 000 ; contrôle mobile complémentaire de Méthodologie à 390 × 844. Les contrôles responsive des cinq pages de la finition précédente restent documentés dans [FINITION_VISUELLE.md](ui/FINITION_VISUELLE.md). Les dimensions temporaires du navigateur ont été réinitialisées.

Six captures ont été actualisées dans `reports/ui/screenshots/`. Les tableaux larges restent volontairement défilables horizontalement. Certains menus natifs de Streamlit restent en anglais, sans modification de la dépendance.

## Intégrité scientifique et sécurité

Les empreintes de **212 fichiers protégés sur 213** sont inchangées par rapport à la base de francisation. L’unique exception est le correctif explicitement autorisé du client actif `src/llm.py` ; hors de `LLMConfig.from_env`, son arbre syntaxique reste identique. Les **173 fichiers des archives expérimentales protégées** sont strictement identiques, y compris sources et prompts historiques.

Prompts finaux, schémas, grammaires, validateurs, données, références, moteur M1–M4, métriques, chargeur et inventaire d’archives restent inchangés. Les paramètres, résultats et formules scientifiques ne sont pas modifiés. Les sources archivées du client conservent même leur ancien comportement de configuration : aucune réécriture rétroactive.

Les contrôles portent sur tous les fichiers suivis ou proposés : motifs de secrets, `.env`, poids/environnements, chemins personnels, adresses personnelles et fichiers de plus de 5 Mio. La notice de licence amont est maintenue. Les résultats détaillés et l’état des liens sont consignés dans [FINALISATION_VERIFICATION.json](FINALISATION_VERIFICATION.json). Les 208 liens documentaires locaux sont valides ; 33 sources externes des guides et inventaires répondent sans erreur HTTP. Aucun fichier proposé ne dépasse 1 Mio (le notebook est le plus volumineux). Un contrôle automatique par motifs ne remplace pas la relecture humaine du diff.

Les contrôles de finalisation ont inclus `git diff --check` et une vérification complémentaire des nouveaux fichiers.

Les listes [FR_FICHIERS.txt](FR_FICHIERS.txt) et [PUBLICATION_FILES.txt](ui/PUBLICATION_FILES.txt) documentent le périmètre historique de la finalisation technique.

L'interface Streamlit, la francisation et les corrections techniques ont été publiées dans le commit `a51446e` sur la branche `groupe-constrainai`.

## Traçabilité du développement et assistance IA

Le développement de ConstrainAI repose sur une organisation collaborative entre les trois membres du groupe, avec une répartition des responsabilités par tâche et une intégration progressive des contributions.

Les éléments suivants documentent la démarche de travail :

- L'historique des commits individuels.
- Les branches de développement propres à chaque membre.
- Les trois Pull Requests internes.
- Les différentes versions des prompts et leurs évolutions.
- Les archives des 15 expériences et des 936 évaluations réalisées.
- Les tests automatisés et les rapports de vérification.
- Les décisions techniques et méthodologiques documentées.

Les assistants IA utilisés sont :

| Membre | Assistant utilisé |
|---|---|
| @Yousra-ai-dotcom | ChatGPT et Codex |
| @adamazouzi | Codex |
| @aya-aitelcadi | Claude |

Ces outils ont accompagné le développement, la résolution de problèmes techniques, les tests et la documentation.

Les membres du groupe restent responsables des choix techniques, du protocole expérimental, de l'interprétation des résultats, de la validation des contributions et de la maîtrise du code.

Les résultats expérimentaux proviennent d'exécutions réelles du modèle local et non de valeurs fictives produites par les assistants IA.


## Éléments restant à valider avant livraison

- Relire et valider ce diff avant toute publication.
- Préparer les slides finales dans une étape séparée, conformément à la demande ; leur absence reste un livrable bloquant pour le rendu complet.
- Confirmer humainement les horaires/modalités de dépôt et de soutenance : les documents officiels présentent des dates incohérentes et aucune vérification Moodle n’a été faite.
- Revalider la checklist sur le diff réellement publié et la synchronisation distante ; la proposition de PR #4 reste locale et le brouillon GitHub n’est pas modifié.

Aucune décision de licence n’est encore pendante : MIT a été confirmée. Aucune V4, nouvelle génération ou expérience n’a été lancée. Les incertitudes historiques des poids et du serveur restent des limites documentées, pas des données inventées.
