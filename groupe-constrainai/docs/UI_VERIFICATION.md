# Vérification de l’interface Streamlit — 6 décembre 2026

Ce rapport décrit la livraison initiale de l’interface, avant francisation. Les chiffres et preuves historiques ci-dessous sont conservés ; la vérification linguistique courante est documentée séparément dans le rapport de francisation.

## État des pages

| Page  | État | Preuves |
|---|---|---|
| Vue d'ensemble | Fonctionnelle, hors ligne | Compteurs issus du chargeur, graphiques des résultats finaux |
| Démonstration interactive | Fonctionnelle, actions explicites | Séries simulées à une/quatre méthodes, trois vérifications finales réelles, persistance |
| Expérimentations | Fonctionnelle, hors ligne | Quinze archives, filtres, prompts/sorties, références, provenance |
| Analyse comparative | Fonctionnelle, hors ligne | Sélection épinglée, agrégats communs, métriques propres aux tâches, coûts, tentatives, évolution |
| Méthodologie | Fonctionnelle, hors ligne | Stratégies, contrôles indépendants, protocole, résultats négatifs et limites |

## Tests de la livraison initiale

`python -m pytest -q` : **495 tests réussis en 35,56 s**, soit 455 existants et 40 nouveaux. Aucun test par défaut n’appelle réellement le LLM. Réseau et constructeurs LLM sont interdits dans les tests des pages hors ligne. AppTest vérifie les titres après les transitions, pas seulement l’absence d’exception.
Les simulations couvrent les quatre méthodes, les prompts exacts, le retrait des références, l’évaluation après toute la série, demandes personnalisées, champs optionnels, erreurs du serveur, tokens inconnus, récupérations/épuisement M4, UNKNOWN et refus.

Deux problèmes de version ont été corrigés : panneaux dépliants imbriqués (remplacés par des onglets de méthode), et sérialisation des graphiques (JSON natif dans une couche Vega-Lite). Le navigateur a aussi révélé une identité de bouton radio instable avec l’URL ; la clé/définition est maintenant stable et l’URL initiale n’est lue qu’à la création de session. Les composants scientifiques n’ont pas été modifiés ; toutes les pages ont été revérifiées.

## Vérifications réelles antérieures — hors expériences

Le serveur confirmait qwen2.5-1.5b-instruct-q4_k_m.gguf et llama.cpp b12774-171527522 : température 0, graine 42, 512 tokens, 120 s, trois tentatives M4 maximales. `.env` était inchangé. Quatre appels réels au total :

1. Premier json-19/M2 réussi ; la navigation suivante a révélé le défaut. La réponse brute n’a pas été conservée : seule la réussite observée est résumée, sans reconstruction.
2. Vérification finale json-19/M2 : syntaxe, validité opérationnelle et référence correctes.
3. Vérification finale DSL-001/M2 : réussite ; enveloppe JSON et DSL interprété conservés séparément.
4. Vérification finale CFG-008/M3 : configuration valide, sélection SAT et réussite stricte.

Les trois contrôles finaux utilisent le code de la démonstration interactive via AppTest, avec affichage et aller-retour entre pages sans nouvel appel. Prompts, sorties, tentatives, paramètres et serveur sont dans `reports/ui/demo_checks/live_checks.json`. Son libellé original `Live Demo — not an experimental result` est conservé comme preuve ; l’affichage courant est français.
Ces appels n’appartiennent pas aux 15 expériences / 936 évaluations. Aucun benchmark LLM complet n’a été relancé. **La francisation ne rejoue aucun de ces appels.**

## Navigateur et responsive

L’application a été lancée sur http://127.0.0.1:8501 et ses cinq pages vérifiées : commandes, barres des graphiques, filtres, sortie brute et mise en page. Contrôles à 1440 px et 390 px, puis réinitialisation du viewport.
Les captures réelles sont dans `reports/ui/screenshots/` : overview.jpg, live.jpg, experiments.jpg, benchmark.jpg, methodology.jpg et mobile.jpg. Elles sont actualisées en français lors de l’harmonisation ; il ne s’agit pas de maquettes. Le fonctionnement hors ligne a été testé en bloquant le réseau avec AppTest, sans arrêter le serveur llama.cpp de l’utilisatrice.

## Intégrité historique et publication

L’empreinte initiale de la carte SHA-256 des 216 fichiers protégés lors de l’implémentation était :

`2cc072febd7714fef701e3d14458ca40216386697b676c496ff23a85cdbdef83`

Elle a été retrouvée après cette implémentation : archives, données, prompts, validateurs, moteur/client, scripts, benchmark et notebook inchangés. Aucun changement de requirements.txt ni des tests existants ; seuls interface, nouveaux tests, thème, rapports et documentation étaient proposés. Aucune dépendance ajoutée ; pip check et git diff --check réussis. Branche groupe-constrainai, commit de base edc9ca5, index vide, aucun git add/commit/push/merge/changement de branche.

La francisation autorise désormais les éléments de présentation du notebook et des figures : leur vérification numérique et les nouvelles empreintes de protection figurent dans son propre rapport. L’empreinte historique ci-dessus n’est pas réécrite pour prétendre à une identité du notebook traduit.
Liste de publication : `reports/ui/PUBLICATION_FILES.txt`. Aucun secret, chemin personnel, fichier .env, poids ou environnement n’est destiné à publication. Les preuves de démonstration restent distinctes des archives expérimentales.

## Limites

- Historique direct en mémoire ; télécharger le JSON avant de fermer la session.
- Aucune référence pour une demande personnalisée ; T3 nécessite des champs structurés et n’infère pas toutes les contraintes depuis le texte.
- Échecs du modèle possibles, sans nettoyage ni retour fondé sur la référence ; une réponse peut différer des archives.
- Comparaison de quatre méthodes potentiellement longue : trois tentatives M4, délai de 120 secondes par appel.
- Archives en cache vérifié ; redémarrer pour recharger, sans mutation ni découverte automatique de séries.
- Tableaux parfois défilants sur petit écran ; privilégier un ordinateur à la soutenance. Les demandes originales restent inchangées.
- Ces contrôles d’interface ne sont pas des expériences scientifiques indépendantes ; les limites de développement, des données synthétiques, du modèle et des latences restent applicables.

Voir STREAMLIT.md et DEMO_SCRIPT.md. Publication soumise à validation.


La finition visuelle postérieure et ses nouveaux contrôles sont documentés dans [FINITION_VISUELLE.md](../reports/ui/FINITION_VISUELLE.md). Les captures de présentation ont été actualisées, sans rejouer les appels réels historiques décrits ici.
