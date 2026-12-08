# T1 — vérification finale avant publication

Branche feat/json, HEAD f470810bbb16bb6b9282e5d7d033146bdf11257b. Aucune opération git add, commit, push, merge ou changement de branche. Le fichier T1_PUBLICATION_FILES.txt contient la liste exacte des fichiers modifiés et non suivis proposés, chemins relatifs à la racine du dépôt. La liste comprend aussi les corrections T1 autorisées avant les expériences (runner, validateur et tests), restées inchangées pendant le Full V3. Aucun fichier T2/T3, moteur, données, schéma, grammaire, notebook global ou interface dans cette liste en tant que modification ; les copies historiques sous results/ documentent les sources utilisées.

## Tests et intégrité

- Avant Full V3 : 249 tests, 5,17 s.
- Après Full V3 : 249 tests, 13,22 s.
- Après archivage du rapport et ajout du Full à la table des empreintes : 249 tests, 4,91 s (inclut vérification des archives).
- 120 évaluations, 129 appels/générations, 120 audits et 720 contrôles réussis, zéro erreur serveur ou d'évaluation.
- Évaluations et agrégats recalculés, prompts exacts et générations par tentative vérifiés ; onze copies de sources identiques aux sources actives.
- 164 fichiers du relevé préalable inchangés, dont V1/V2/Smoke V3, prompt figé, moteur, validateur, données, T2/T3 et .env. Les cinq séries et les trois versions de prompt restent archivées.
- M2/M3 donnent les mêmes objets sur 30/30 cas. Les quatre méthodes donnent les mêmes objets sur 24/30. La première sortie M4 égale la sortie brute M1 sur 29/30 ; json-28 diffère sans nouvelle tentative. Aucune explication causale de cette variabilité n'est établie.
- git diff --check réussi ; index vide.

## Contrôle des éléments proposés

Contrôle de tous les fichiers de la liste : recherche de formats de clés privées et jetons usuels, identifiants dans URL, chemins absolus personnels et adresses email ; revue des occurrences de configuration et secrets dans les sources. Aucune occurrence sensible détectée. Les champs API_KEY/Authorization du client sont des noms de configuration, pas des valeurs secrètes. Aucun .env, poids modèle, environnement Python, cache ou binaire compilé dans la liste. Les noms de produits présents dans les références et générations sont des données de benchmark ; les noms inventés sont conservés comme preuves d'hallucinations.

Aucun fichier de plus de 5 Mio (seuil de revue retenu). Le contrôle est une recherche et une revue, pas une garantie absolue de détection de toute donnée sensible. Les fichiers les plus volumineux sont les évaluations JSON contenant volontairement les prompts et tentatives pour reproductibilité.

## Limites scientifiques et décision

V3 reste figé, final retenu avec résultats négatifs explicites : forte baisse des hallucinations, mais régression syntaxique M1/M4, omission de catégorie et presque aucune réponse entière. M4 récupère des formats, aucune réponse entière via nouvelle tentative dans les cinq expériences. Les cas complémentaires ont déjà été observés en V1 ; aucun jeu indépendant, aucune répétition statistique. Aucune V4 ou autre expérience. Publication et intégration attendent validation. Voir T1_RESULTS.md pour les tableaux complets et les rapports immuables sous results/.
