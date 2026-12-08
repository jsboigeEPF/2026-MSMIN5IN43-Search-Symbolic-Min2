# T1 JSON — bilan final Full V1 / Full V3

## Protocole figé et traçabilité

Prompt final retenu : V3 (`json-extract-v3`), strictement identique au Smoke V3. V1 (`json-v3`) et V2 (`json-extract-v2`) sont archivés exactement. V3 a été conçue après observation du Smoke/Full V1 et du Smoke V2 : toutes les comparaisons sont des expériences de développement, non une évaluation indépendante. Les 24 cas complémentaires au Smoke ont notamment déjà été observés dans le Full V1. Aucune V4 préparée.

Full V3 : `json_full_20261206T133044Z`, 30 cas x quatre méthodes = 120 évaluations. Même modèle Qwen2.5-1.5B-Instruct Q4_K_M, alias qwen2.5-1.5b-instruct, llama.cpp b12774-171527522, contexte 4096. Température 0, seed 42, 512 tokens, timeout 120 secondes, trois tentatives maximum M4 (MAX_RETRIES=3 par processus, .env inchangé). Pas de warm-up, appels séquentiels, ordre des méthodes tournant par cas. Aucune modification du moteur, validateur, schéma, grammaire, données ou références. Aucun nettoyage des sorties.

Le validateur opérationnel utilise uniquement syntaxe et schéma, sans accès aux réponses attendues. Le moteur reçoit expected=None et context vide ; le prompt dépend seulement de la demande publique et du schéma. Les scores de référence sont calculés après toutes les générations. Les prompts exacts de chaque tentative, sorties brutes, copies de onze sources, versions disponibles, paramètres et empreintes sont archivés. Les tests simulent aussi les erreurs et retries ; les réponses en erreur ne peuvent pas réussir.

## Comparaison complète

Scores historiques sur dix champs, sorties invalides à zéro ; score renseigné : macro-moyenne des champs non-null par cas, 29 cas (json-26 exclu). Un taux de réponses entières accompagne systématiquement ces moyennes.

|Version|Méthode|Syntaxe|Schéma / opérationnel|Réponses entières|Historique|Renseigné|
|---|---|---|---|---|---|---|
|V1|M1|29/30|29/30|0/30 (0.00 %)|45.67 %|99.31 %|
|V1|M2|30/30|30/30|0/30 (0.00 %)|47.00 %|99.31 %|
|V1|M3|30/30|30/30|0/30 (0.00 %)|46.67 %|99.31 %|
|V1|M4|30/30|30/30|0/30 (0.00 %)|47.00 %|99.31 %|
|V3|M1|25/30|25/30|1/30 (3.33 %)|68.33 %|81.61 %|
|V3|M2|30/30|30/30|2/30 (6.67 %)|81.67 %|98.85 %|
|V3|M3|30/30|30/30|2/30 (6.67 %)|81.67 %|98.85 %|
|V3|M4|26/30|26/30|1/30 (3.33 %)|68.67 %|85.06 %|

|Version|Méthode|Tokens prompt / sortie / total|Latence murale moyenne ms|Latence moteur moyenne ms|Appels|Cas retentés / récupérés opérationnellement / échoués|
|---|---|---|---|---|---|---|
|V1|M1|21068 / 2807 / 23875|1401.79|1391.91|30|0 / 0 / 0|
|V1|M2|21068 / 2807 / 23875|1416.99|1406.28|30|0 / 0 / 0|
|V1|M3|21068 / 2771 / 23839|1418.40|1407.59|30|0 / 0 / 0|
|V1|M4|21891 / 2896 / 24787|1424.75|1424.71|31|1 / 1 / 0|
|V3|M1|15788 / 2409 / 18197|1930.16|1921.23|30|0 / 0 / 0|
|V3|M2|15788 / 2411 / 18199|1743.93|1733.50|30|0 / 0 / 0|
|V3|M3|15788 / 2390 / 18178|1947.24|1936.36|30|0 / 0 / 0|
|V3|M4|21451 / 3142 / 24593|2616.36|2616.31|39|5 / 1 / 4|

Tokens et latences incluent toutes les tentatives. Latence murale autour du moteur, hors écritures et évaluation sémantique ; M4 inclut les validations et retries. Les latences ne sont pas un effet causal établi du prompt : absence de répétitions, cache, ordre et charge serveur. Les paramètres sont identiques, les réponses peuvent néanmoins différer selon contraintes de décodage et contexte d'exécution.

## Hallucinations et faits fournis

Les 30 références totalisent 205 champs null et 95 champs renseignés. Une hallucination désigne une valeur non-null face à une référence null. Comptage sur sorties valides uniquement ; les sorties invalides ne sont jamais nettoyées ou créditées. La couverture est donc fournie explicitement.

|Version|Méthode|Null analysés / 205|Hallucinations / analysés|Faits corrects / analysés (sur 95)|Faits effacés vers null|
|---|---|---|---|---|---|
|V1|M1|195|152/195 (77.95 %)|94/95|0|
|V1|M2|205|158/205 (77.07 %)|94/95|0|
|V1|M3|205|159/205 (77.56 %)|94/95|0|
|V1|M4|205|158/205 (77.07 %)|94/95|0|
|V3|M1|172|44/172 (25.58 %)|77/78|1|
|V3|M2|205|54/205 (26.34 %)|94/95|1|
|V3|M3|205|54/205 (26.34 %)|94/95|1|
|V3|M4|179|53/179 (29.61 %)|80/81|1|

Le score historique peut être élevé malgré les hallucinations, car les références comportent beaucoup de null. Un modèle tout-null atteindrait 68,33 % en moyenne sur le Full et ne réussirait entièrement que json-26 ; ce témoin analytique ne constitue pas une expérience LLM. Le score renseigné, le taux de réponses entières et la couverture doivent être lus ensemble.

## Les 24 cas complémentaires au Smoke

Ces cas sont analysés séparément mais ne constituent pas un jeu indépendant. Les scores renseignés portent ici sur 24 cas.

|Version|Méthode|Syntaxe / schéma|Réponses entières|Historique|Renseigné|Hallucinations / null analysés|Faits corrects / analysés|
|---|---|---|---|---|---|---|---|
|V1|M1|24/24 / 24/24|0/24|45.42 %|100.00 %|131/163|77/77|
|V1|M2|24/24 / 24/24|0/24|45.42 %|100.00 %|131/163|77/77|
|V1|M3|24/24 / 24/24|0/24|45.42 %|100.00 %|131/163|77/77|
|V1|M4|24/24 / 24/24|0/24|45.42 %|100.00 %|131/163|77/77|
|V3|M1|19/24 / 19/24|0/24|64.58 %|77.78 %|34/130|59/60|
|V3|M2|24/24 / 24/24|1/24|81.25 %|98.61 %|44/163|76/77|
|V3|M3|24/24 / 24/24|1/24|81.25 %|98.61 %|44/163|76/77|
|V3|M4|20/24 / 20/24|0/24|65.00 %|81.94 %|43/137|62/63|

## Résultats par cas et méthode

Scores historiques ; I = sortie invalide, score zéro. Ordre dans chaque cellule : M1 / M2 / M3 / M4. Le JSON comparatif conserve en plus scores renseignés, champs erronés, objets parsés, couverture et tentatives par cas.

|Cas|Full V1|Full V3|
|---|---|---|
|json-01|0.4 / 0.4 / 0.4 / 0.4|0.7 / 0.7 / 0.7 / 0.7|
|json-02|0.3 / 0.3 / 0.3 / 0.3|0.7 / 0.7 / 0.7 / 0.7|
|json-03|0.4 / 0.4 / 0.4 / 0.4|0.8 / 0.8 / 0.8 / 0.8|
|json-04|0.4 / 0.4 / 0.4 / 0.4|0.8 / 0.8 / 0.8 / 0.8|
|json-05|0.3 / 0.3 / 0.3 / 0.3|0.9 / 0.9 / 0.9 / 0.9|
|json-06|0.4 / 0.4 / 0.4 / 0.4|0.9 / 0.9 / 0.9 / 0.9|
|json-07|0.6 / 0.6 / 0.6 / 0.6|0.8 / 0.8 / 0.8 / 0.8|
|json-08|0.3 / 0.3 / 0.3 / 0.3|0.8 / 0.8 / 0.8 / 0.8|
|json-09|0.6 / 0.6 / 0.6 / 0.6|0.9 / 0.9 / 0.9 / 0.9|
|json-10|0.3 / 0.3 / 0.3 / 0.3|0.8 / 0.8 / 0.8 / 0.8|
|json-11|0.6 / 0.6 / 0.6 / 0.6|0.8 / 0.8 / 0.8 / 0.8|
|json-12|0.6 / 0.6 / 0.6 / 0.6|0.8 / 0.8 / 0.8 / 0.8|
|json-13|0.6 / 0.6 / 0.6 / 0.6|0.8 / 0.8 / 0.8 / 0.8|
|json-14|0.8 / 0.8 / 0.8 / 0.8|0I / 0.8 / 0.8 / 0I|
|json-15|0.6 / 0.6 / 0.6 / 0.6|0.8 / 0.8 / 0.8 / 0.8|
|json-16|0.6 / 0.6 / 0.6 / 0.6|0.8 / 0.8 / 0.8 / 0.8|
|json-17|0.6 / 0.6 / 0.6 / 0.6|0.8 / 0.8 / 0.8 / 0.8|
|json-18|0.5 / 0.5 / 0.5 / 0.5|0.7 / 0.7 / 0.7 / 0.7|
|json-19|0.3 / 0.3 / 0.3 / 0.3|0I / 1.0 / 1.0 / 0I|
|json-20|0.4 / 0.4 / 0.4 / 0.4|0.9 / 0.9 / 0.9 / 0.9|
|json-21|0.2 / 0.2 / 0.2 / 0.2|0I / 0.9 / 0.9 / 0I|
|json-22|0.2 / 0.2 / 0.2 / 0.2|0.9 / 0.9 / 0.9 / 0.9|
|json-23|0.9 / 0.9 / 0.9 / 0.9|0.9 / 0.9 / 0.9 / 0.9|
|json-24|0.9 / 0.9 / 0.9 / 0.9|0I / 0.9 / 0.9 / 0I|
|json-25|0.1 / 0.1 / 0.1 / 0.1|0.9 / 0.9 / 0.9 / 0.9|
|json-26|0I / 0.4 / 0.3 / 0.4|1.0 / 1.0 / 1.0 / 1.0|
|json-27|0.3 / 0.3 / 0.3 / 0.3|0I / 0.4 / 0.4 / 0.4|
|json-28|0.3 / 0.3 / 0.3 / 0.3|0.7 / 0.7 / 0.7 / 0.4|
|json-29|0.7 / 0.7 / 0.7 / 0.7|0.9 / 0.9 / 0.9 / 0.9|
|json-30|0.5 / 0.5 / 0.5 / 0.5|0.7 / 0.7 / 0.7 / 0.7|

## Identité des méthodes et erreurs par champ

V1 : les quatre objets parsés sont identiques sur 21/30 cas. Cas sans quatre objets valides identiques : json-02, json-06, json-19, json-21, json-25, json-26, json-27, json-28, json-30.

- M1 : erreurs sur sorties valides par champ : `{"id": 22, "name": 27, "ports": 26, "screen_inches": 11, "connection": 17, "stock": 26, "storage_gb": 9, "price": 10, "ram_gb": 5}`. Réponses entières : aucune.
- M2 : erreurs sur sorties valides par champ : `{"id": 22, "name": 27, "ports": 27, "screen_inches": 12, "connection": 17, "stock": 27, "storage_gb": 10, "price": 11, "ram_gb": 6}`. Réponses entières : aucune.
- M3 : erreurs sur sorties valides par champ : `{"id": 22, "name": 27, "ports": 27, "screen_inches": 12, "connection": 18, "stock": 27, "storage_gb": 10, "price": 11, "ram_gb": 6}`. Réponses entières : aucune.
- M4 : erreurs sur sorties valides par champ : `{"id": 22, "name": 27, "ports": 27, "screen_inches": 12, "connection": 17, "stock": 27, "storage_gb": 10, "price": 11, "ram_gb": 6}`. Réponses entières : aucune.

V3 : les quatre objets parsés sont identiques sur 24/30 cas. Cas sans quatre objets valides identiques : json-14, json-19, json-21, json-24, json-27, json-28.

- M1 : erreurs sur sorties valides par champ : `{"name": 23, "ports": 14, "connection": 4, "storage_gb": 3, "category": 1}`. Réponses entières : json-26.
- M2 : erreurs sur sorties valides par champ : `{"name": 26, "ports": 17, "connection": 5, "storage_gb": 4, "category": 1, "screen_inches": 1, "stock": 1}`. Réponses entières : json-19, json-26.
- M3 : erreurs sur sorties valides par champ : `{"name": 26, "ports": 17, "connection": 5, "storage_gb": 4, "category": 1, "screen_inches": 1, "stock": 1}`. Réponses entières : json-19, json-26.
- M4 : erreurs sur sorties valides par champ : `{"name": 24, "ports": 15, "connection": 6, "storage_gb": 4, "category": 1, "screen_inches": 2, "stock": 2}`. Réponses entières : json-26.


## Synthèse des cinq expériences réelles

Toutes les expériences sont conservées. Les Smoke et Full ont des compositions différentes et ne sont pas interchangeables.

|Expérience|Méthode|Syntaxe / schéma|Entières|Historique|Renseigné|Tokens|Appels|
|---|---|---|---|---|---|---|---|
|Smoke V1|M1|5/6 / 5/6|0/6|46.67 %|96.00 %|4767|6|
|Smoke V1|M2|6/6 / 6/6|0/6|53.33 %|96.00 %|4767|6|
|Smoke V1|M3|6/6 / 6/6|0/6|51.67 %|96.00 %|4764|6|
|Smoke V1|M4|6/6 / 6/6|0/6|53.33 %|96.00 %|5679|7|
|Full V1|M1|29/30 / 29/30|0/30|45.67 %|99.31 %|23875|30|
|Full V1|M2|30/30 / 30/30|0/30|47.00 %|99.31 %|23875|30|
|Full V1|M3|30/30 / 30/30|0/30|46.67 %|99.31 %|23839|30|
|Full V1|M4|30/30 / 30/30|0/30|47.00 %|99.31 %|24787|31|
|Smoke V2|M1|1/6 / 1/6|0/6|15.00 %|20.00 %|3593|6|
|Smoke V2|M2|6/6 / 6/6|0/6|83.33 %|80.00 %|3593|6|
|Smoke V2|M3|6/6 / 6/6|0/6|83.33 %|80.00 %|3572|6|
|Smoke V2|M4|1/6 / 1/6|0/6|15.00 %|20.00 %|10610|16|
|Smoke V3|M1|6/6 / 6/6|1/6|83.33 %|100.00 %|3637|6|
|Smoke V3|M2|6/6 / 6/6|1/6|83.33 %|100.00 %|3637|6|
|Smoke V3|M3|6/6 / 6/6|1/6|83.33 %|100.00 %|3636|6|
|Smoke V3|M4|6/6 / 6/6|1/6|83.33 %|100.00 %|3637|6|
|Full V3|M1|25/30 / 25/30|1/30|68.33 %|81.61 %|18197|30|
|Full V3|M2|30/30 / 30/30|2/30|81.67 %|98.85 %|18199|30|
|Full V3|M3|30/30 / 30/30|2/30|81.67 %|98.85 %|18178|30|
|Full V3|M4|26/30 / 26/30|1/30|68.67 %|85.06 %|24593|39|

## Analyse des erreurs résiduelles et valeurs limites

M1 échoue syntaxiquement sur cinq cas : json-14, 19, 21, 24 (blocs Markdown) et json-27 (littéral non JSON `"storage_gb": 1TB`). M4 répète trois fois exactement les mêmes sorties Markdown pour chacun des quatre premiers cas, sans récupération. Il répare json-27 au deuxième appel (`"storage_gb": 1024`), mais cette valeur est une hallucination : la demande n'indique aucun stockage. La correction opérationnelle ne constitue donc ni une conversion exigée par l'entrée ni une réussite sémantique. Aucune récupération sémantique entière M4, dans les cinq expériences réalisées. Au total Full V3 : huit sorties finales fenced et seize tentatives fenced. Aucun nettoyage n'est appliqué, même lorsque le contenu entre balises paraît correct.

La conversion réellement demandée json-04 (1 TB) est correcte à 1024 GB dans les quatre méthodes, contre 1000 dans V1. json-05 conserve 2048 GB, mais la demande fournit déjà cette valeur en GB : ce cas ne prouve pas une conversion supplémentaire. Les valeurs numériques fournies sont fidèles sur les objets valides : RAM/stockage minimaux json-19 (1/1) et maximaux json-20 (1024/100000), écrans json-21 (1) et json-22 (100), prix zéro json-29 et prix maximum json-30 (100000). Cependant M1/M4 échouent à livrer du JSON brut sur json-19 et json-21 ; les nombres visibles à l'intérieur des fences ne sont pas crédités par les scores. Les prix explicites 900 et 500 sont conservés dans les sorties valides json-27/28, malgré d'autres inventions.

La seule perte de fait explicite dans un objet valide est json-03, pour les quatre méthodes : demande `A laptop has 8 GB of memory and a 256 GB drive.`, sortie `"name": "laptop"` et `"category": null`. La catégorie attendue publiquement était laptop. La consigne renforcée n'empêche donc pas toute confusion catégorie/nom. Aucun autre fait fourni n'est effacé sur les objets valides ; l'échec syntaxique réduit néanmoins fortement la couverture de M1/M4 et le score renseigné officiel.

M2/M3 ont chacun 54 hallucinations : 26 noms, 17 ports, cinq connexions, quatre stockages, une taille d'écran et un stock. Aucun identifiant inventé dans leurs sorties, mais beaucoup de titres descriptifs transformés en noms. json-24 préserve id/name/prix/stock explicitement présents et invente `"ports": ["HDMI"]` à partir de la connexion. Le modèle remplit aussi stockage/ports non fournis sur json-28 et json-30. Cette limite d'extraction persiste malgré un objet conforme au schéma et à la grammaire.

V3 réduit les hallucinations à couverture complète M2/M3 de 158/205 et 159/205 (V1) à 54/205 (26,34 %). Mais le score renseigné macro passe de 99,31 % à 98,85 % : l'ancienne erreur de conversion disparaît et une catégorie est perdue. M1 et M4 ont respectivement 44/172 et 53/179 champs null hallucinés sur leurs seuls objets valides ; ces taux ne doivent pas être comparés sans leur couverture à 205. M2/M3 ne produisent que deux réponses entières : json-19, qui est renseigné, et json-26, qui ne fournit aucun fait. M1/M4 ne réussissent entièrement que json-26. Une seule sortie tout-null par méthode, justifiée sur json-26, sans effondrement général vers tout-null.

Les quatre objets parsés sont identiques sur 24/30 cas Full V3, contre 21/30 V1. Les quatre cas fenced empêchent une comparaison complète ; json-27 a trois objets valides avec différences de contenu (dont écran 13 M2/M3 versus 14 M4) ; json-28 est valide pour les quatre mais M4 invente davantage (`"name": "Acer Aspire 5"`, écran 19, connexion USB-A, stock 100). Ce dernier cas n'a pas de retry. Seed et température identiques ne garantissent donc pas ici une identité entre appels ; aucun mécanisme précis de cette variabilité n'est établi par les archives. M2/M3 restent à comparer indépendamment des quatre méthodes dans le JSON d'analyse. Aucun lissage ni vote n'est appliqué.

Les 24 cas complémentaires montrent à eux seuls : M1 19/24 conformes, M2/M3 24/24, M4 20/24 ; réponses entières 0,1,1,0. V1 avait 24/24 conformes mais zéro réponse entière dans cette sous-partie. Ce sous-ensemble ne confirme donc pas la syntaxe parfaite du Smoke. Il confirme une réduction des inventions, avec une omission de catégorie et une forte fragilité du format libre. Il n'est pas indépendant : ses résultats V1 ont participé au développement de V3.

## Bilan et choix final proposé

**Conserver V3 comme prompt final T1**, désormais avec un bilan Full explicitement mitigé. Toutes les méthodes améliorent fortement le score historique (V1 environ 46–47 %, V3 68–82 %), et M2/M3 apportent une réussite sur un cas renseigné. La réduction des hallucinations est substantielle ; V2 reste un résultat négatif pour le format libre et une amélioration sémantique partielle sous décodage contraint. Aucun Full V2 n'a été exécuté, donc aucune supériorité Full de V3 sur V2 n'est démontrée.

Cette recommandation ne repose pas sur la seule syntaxe et ne signifie pas une dominance de V3. V1 reste meilleur en robustesse syntaxique M1/M4 (29/30 et 30/30 contre 25/30 et 26/30) et en score renseigné macro. V3 ne conserve que 3,33 % de réponses entières M1/M4 et 6,67 % M2/M3, avec des inventions encore fréquentes. Le coût total de V3 est inférieur (79 167 tokens contre 96 376), mais les appels augmentent (129 contre 121), les latences observées augmentent et M4 retente cinq cas pour une seule récupération opérationnelle, aucune sémantique. V1 pourrait convenir si la seule priorité était le format libre ; pour l'objectif d'extraction fidèle commun aux méthodes, le compromis V3 est plus pertinent, avec ses échecs publiés.

La génération contrainte garantit certaines propriétés de forme, pas la provenance des valeurs. Le validateur opérationnel indépendant ne peut pas décider si un nom ou port a été inventé ; les références ne doivent pas lui être données pour améliorer les scores. Les bornes et unicités qui ne sont pas toutes imposées par llama.cpp restent vérifiées en Python (voir JSON_COMPATIBILITY.md). Les conclusions concernent un petit modèle quantifié, trente demandes synthétiques, un seul passage et un serveur donné. Pas de tests statistiques, de répétitions, de jeu externe ni d'empreinte binaire des poids ; le manifest conserve le nom annoncé, les informations serveur et versions disponibles. Aucune évaluation indépendante ne résulte de ces itérations.

## Tests et audits finaux

Avant Full : 249 tests réussis en 5,17 s. Après Full : 249 tests réussis en 13,22 s. Les 120 évaluations ont été recalculées depuis les sorties opérationnelles ; les agrégats, prompts exacts, empreintes par tentative et sorties plates concordent. 120 audits / 720 contrôles réussis. Zéro erreur backend ou d'évaluation. 129 appels et générations archivés. Les onze copies de sources correspondent aux fichiers actifs et au manifest. Le prompt V3 est identique à sa source archivée avant Smoke ; les 164 fichiers du relevé préalable (anciennes expériences, sources, tests, données, versions de prompts, .env) sont inchangés. Aucun moteur, validateur, T2/T3, notebook ou interface modifié dans cette phase.

Commande Full exécutée une seule fois :

```sh
LLM_BASE_URL=http://127.0.0.1:8080/v1 LLM_MODEL=qwen2.5-1.5b-instruct \
LLM_TEMPERATURE=0 LLM_SEED=42 LLM_MAX_TOKENS=512 LLM_TIMEOUT=120 MAX_RETRIES=3 \
.venv/bin/python -m src.run_json_live --suite full
```

Les cinq archives sont conservées intégralement, avec leurs rapports et métadonnées. Fichiers détaillés : comparison_full_v1_v3.json (sous-ensembles, métriques, cas, champs, identité des méthodes), analysis_audit.json (preuves et empreintes des fichiers mesurés), manifest.json et sources/. Assistance de l'agent déclarée dans la documentation T1. Publication Git en attente de validation ; aucune autre expérience autorisée ou exécutée.
