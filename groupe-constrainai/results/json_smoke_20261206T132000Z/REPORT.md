# T1 JSON — Smoke V3 et comparaison V1 / V2 / V3

## Statut et protocole

V3 (`json-extract-v3`) est une dernière itération de développement conçue après observation du Smoke/Full V1 et du Smoke V2. Cette comparaison n'est pas une évaluation indépendante. Aucun Full V2 ou V3 exécuté. V3 reste le prompt actif expérimental ; la recommandation finale demande validation avant tout Full.

Le prompt commun conserve le schéma canonique compact, la conversion publique 1 TB = 1024 GB, les faits explicites et la distinction ports/connexion. Il précise que catégorie et nom sont différents, interdit les identifiants/noms/defaults inventés et demande un vrai null. La dernière consigne après la demande exige un objet JSON brut, sans préfixe, explication, Markdown ou backticks. Aucun exemple de réponse, identifiant de cas ni référence privée n'est inclus. Longueurs des templates : V1 2408, V2 1951, V3 1986 caractères (schéma inclus). V3 n'est donc pas plus court que V2, mais reste plus court que V1 ; aucun ajout de procédure longue.

Archives : V1 Smoke `json_smoke_20261206T124436Z`, V1 Full `json_full_20261206T125308Z`, V2 Smoke `json_smoke_20261206T130755Z`, V3 Smoke `json_smoke_20261206T132000Z`. Sources/templates exacts et empreintes : `docs/prompts/json_versions.json` et six fichiers V1/V2/V3 associés. Les archives antérieures sont intégralement conservées.

Six cas identiques : json-04, 07, 11, 18, 26, 29 ; quatre méthodes ; 24 évaluations. Qwen2.5-1.5B-Instruct Q4_K_M (`qwen2.5-1.5b-instruct`), llama.cpp b12774-171527522, contexte 4096 ; température 0, seed 42, 512 tokens, timeout 120 s, trois tentatives maximum M4. `.env` inchangé. Pas de warm-up ; ordre tournant des méthodes, appels séquentiels. Aucun nettoyage automatique. Préflight et métadonnées conservés dans le manifest. Les sources communes, validateur, schéma, grammaire, données et références sont inchangés.

## Mesures comparées par méthode

Syntaxe, schéma et validité opérationnelle sont identiques dans chaque cellule de cette expérience ; ces notions restent distinctes dans les fichiers. Le score historique est la moyenne des exactitudes sur dix champs, sorties invalides à zéro. Le score renseigné est la moyenne par cas sur les seuls champs non-null de référence (5 cas, json-26 exclu ; sorties invalides à zéro). Une réponse entière exige dix champs corrects, sortie valide et aucune erreur de génération.

|Version|Méthode|Syntaxe / schéma / opérationnel|Réponses entières|Historique|Renseigné|
|---|---|---|---|---|---|
|V1|M1|5/6 / 5/6 / 5/6|0/6 (0.00 %)|46.67 %|96.00 %|
|V1|M2|6/6 / 6/6 / 6/6|0/6 (0.00 %)|53.33 %|96.00 %|
|V1|M3|6/6 / 6/6 / 6/6|0/6 (0.00 %)|51.67 %|96.00 %|
|V1|M4|6/6 / 6/6 / 6/6|0/6 (0.00 %)|53.33 %|96.00 %|
|V2|M1|1/6 / 1/6 / 1/6|0/6 (0.00 %)|15.00 %|20.00 %|
|V2|M2|6/6 / 6/6 / 6/6|0/6 (0.00 %)|83.33 %|80.00 %|
|V2|M3|6/6 / 6/6 / 6/6|0/6 (0.00 %)|83.33 %|80.00 %|
|V2|M4|1/6 / 1/6 / 1/6|0/6 (0.00 %)|15.00 %|20.00 %|
|V3|M1|6/6 / 6/6 / 6/6|1/6 (16.67 %)|83.33 %|100.00 %|
|V3|M2|6/6 / 6/6 / 6/6|1/6 (16.67 %)|83.33 %|100.00 %|
|V3|M3|6/6 / 6/6 / 6/6|1/6 (16.67 %)|83.33 %|100.00 %|
|V3|M4|6/6 / 6/6 / 6/6|1/6 (16.67 %)|83.33 %|100.00 %|

|Version|Méthode|Tokens prompt / sortie / total|Latence murale moyenne ms|Latence moteur moyenne ms|Appels|Retentés / récupérés / échoués|
|---|---|---|---|---|---|---|
|V1|M1|4230 / 537 / 4767|1562.15|1553.35|6|0 / 0 / 0|
|V1|M2|4230 / 537 / 4767|1362.52|1351.65|6|0 / 0 / 0|
|V1|M3|4230 / 534 / 4764|1348.68|1337.74|6|0 / 0 / 0|
|V1|M4|5053 / 626 / 5679|1547.41|1547.36|7|1 / 1 / 0|
|V2|M1|3108 / 485 / 3593|1311.55|1309.44|6|0 / 0 / 0|
|V2|M2|3108 / 485 / 3593|1202.14|1191.15|6|0 / 0 / 0|
|V2|M3|3108 / 464 / 3572|1130.32|1119.41|6|0 / 0 / 0|
|V2|M4|9317 / 1293 / 10610|3305.72|3305.68|16|5 / 0 / 5|
|V3|M1|3174 / 463 / 3637|1298.04|1288.37|6|0 / 0 / 0|
|V3|M2|3174 / 463 / 3637|1191.95|1181.98|6|0 / 0 / 0|
|V3|M3|3174 / 462 / 3636|1155.77|1146.72|6|0 / 0 / 0|
|V3|M4|3174 / 463 / 3637|1171.85|1171.81|6|0 / 0 / 0|

Les tokens et latences incluent toutes les tentatives. Latence murale autour du moteur, hors écritures et évaluation sémantique ; M4 inclut ses validations opérationnelles. Zéro erreur backend ou d'évaluation dans les trois Smoke. Audits de mesure réussis 24/24 pour chaque version, 144 contrôles chacun. Totaux tokens : V1 19 977, V2 21 368, V3 14 547 ; appels 25, 34, 24. Ces différences sont observées, sans mesure répétée ni intervalle d'incertitude. Cache serveur, ordre et temps de calcul empêchent une attribution causale de la latence au seul prompt.

M4 V1 récupère opérationnellement json-26, mais jamais sémantiquement ; V2 retente cinq cas sans récupération opérationnelle ni sémantique. V3 n'a aucune occasion de retry : zéro retenté, zéro récupéré, zéro échoué. Les hallucinations restent opérationnellement valides ; M4 ne reçoit pas les références et ne peut pas les corriger par son seul critère de validation. Cela ne démontre pas une capacité de récupération sémantique nouvelle.

## Hallucinations, couverture et conservation

Une hallucination est ici un champ non-null face à un champ null de la référence. Analyse uniquement des objets conformes, sans analyser artificiellement le contenu des sorties invalides. Les six références totalisent 42 emplacements null et 18 faits renseignés. Les taux ci-dessous sont conditionnels à la couverture valide ; un taux inférieur sur un seul cas ne constitue pas un progrès global.

|Version|Méthode|Emplacements null analysés / 42|Hallucinations / analysés|Faits corrects / analysés (sur 18)|Faits effacés|Tout-null|Sorties finales avec fences|
|---|---|---|---|---|---|---|---|
|V1|M1|32|21/32 (65.62 %)|17/18|0|0|0|
|V1|M2|42|27/42 (64.29 %)|17/18|0|0|0|
|V1|M3|42|28/42 (66.67 %)|17/18|0|0|0|
|V1|M4|42|27/42 (64.29 %)|17/18|0|0|0|
|V2|M1|5|1/5 (20.00 %)|5/5|0|0|5|
|V2|M2|42|9/42 (21.43 %)|17/18|1|0|0|
|V2|M3|42|9/42 (21.43 %)|17/18|1|0|0|
|V2|M4|5|1/5 (20.00 %)|5/5|0|0|5|
|V3|M1|42|10/42 (23.81 %)|18/18|0|1|0|
|V3|M2|42|10/42 (23.81 %)|18/18|0|1|0|
|V3|M3|42|10/42 (23.81 %)|18/18|0|1|0|
|V3|M4|42|10/42 (23.81 %)|18/18|0|1|0|

V3 réduit les hallucinations par rapport à V1, mais en a dix contre neuf pour V2 M2/M3 : 23,81 % contre 21,43 %. V3 préserve 18/18 faits contre 17/18 V1 et V2 M2/M3. Ce taux micro diffère du score macro renseigné : chaque cas pèse autant dans le second, dont json-18 ne contient qu'un fait. Le score historique V3 égale celui de V2 M2/M3 : dix hallucinations V3 contre neuf hallucinations et une omission V2.

V3 n'invente plus d'identifiant ni de stock dans ce Smoke ; aucun placeholder string unknown/N/A observé. Il conserve néanmoins cinq noms inventés, trois champs ports et deux champs connection indus par méthode. La sortie tout-null unique est json-26, entièrement justifiée par sa référence ; aucune des cinq demandes renseignées ne devient tout-null. Pas de sur-abstention observée sur ces six cas, sans garantie sur les 30 cas.

## Résultats par cas

Scores historiques finaux, dans l'ordre M1 / M2 / M3 / M4 ; 0I signifie sortie invalide, comptée zéro sans nettoyage.

|Cas|V1|V2|V3|Analyse V3 commune aux quatre méthodes|
|---|---|---|---|---|
|json-04|0.4 / 0.4 / 0.4 / 0.4|0I / 0.9 / 0.9 / 0I|0.8 / 0.8 / 0.8 / 0.8|1 TB → 1024 GB ; nom et connexion inventés|
|json-07|0.6 / 0.6 / 0.6 / 0.6|0I / 0.8 / 0.8 / 0I|0.8 / 0.8 / 0.8 / 0.8|écran 24 et HDMI conservés ; nom et ports inventés|
|json-11|0.6 / 0.6 / 0.6 / 0.6|0I / 0.8 / 0.8 / 0I|0.8 / 0.8 / 0.8 / 0.8|prix 20 et connexion USB-A conservés ; nom et ports inventés|
|json-18|0.5 / 0.5 / 0.5 / 0.5|0I / 0.8 / 0.8 / 0I|0.7 / 0.7 / 0.7 / 0.7|catégorie mouse restaurée ; nom, ports et connexion inventés|
|json-26|0I / 0.4 / 0.3 / 0.4|0I / 0.8 / 0.8 / 0I|1.0 / 1.0 / 1.0 / 1.0|dix vrais null, réponse entièrement correcte|
|json-29|0.7 / 0.7 / 0.7 / 0.7|0.9 / 0.9 / 0.9 / 0.9|0.9 / 0.9 / 0.9 / 0.9|prix zéro, RAM, stockage et ports conservés ; nom inventé|

Les 24 sorties V3 correspondent à six objets identiques après parsing, un par cas, quelle que soit la méthode. Les chaînes brutes diffèrent uniquement pour M3 sur json-04 et json-29 (espaces dans ports) ; les quatre sorties brutes sont identiques pour les quatre autres cas. M4 égale M1 sans retry. Les sorties ne sont ni réécrites ni normalisées dans les archives ; cette comparaison est une analyse après génération.

Exemples exacts V3 : json-04 contient `"name": "Lenovo ThinkPad X1 Carbon"` et `"connection": "USB-A"`, non fournis. json-18 contient `"category": "mouse"` (préservée), mais aussi `"name": "Wireless Mouse"`, `"ports": ["USB-A"]` et `"connection": "USB-A"` non fournis. json-29 contient `"price": 0` et `"name": "Custom Laptop"` (inventé). Les sorties intégrales sont dans `runs.jsonl` et `generations.jsonl`, prompts exacts dans `prompts.jsonl` et chaque tentative.

V1 json-04 utilisait 1000 au lieu de 1024 ; V2/V3 corrigent cette conversion sur ce cas. V2 M2/M3 perdait category mouse (null) sur json-18, restaurée par V3. V2 json-26 inventait les chaînes id/name unknown, remplacées par de vrais null dans V3. V2 M1/M4 avait cinq sorties finales fenced chacune (15 tentatives fenced M4), contre aucune pour V1/V3 ; V1 avait une autre erreur syntaxique, le littéral non JSON 1TB sur json-26. Le prix limite zéro reste conservé. Aucune conclusion générale sur d'autres conversions ou valeurs limites n'est possible sur six cas.

## Vérification, reproductibilité et limites

Avant la génération : **249 tests Python réussis en 5,00 s**. Les tests conservent les vérifications utiles et ajoutent V3 à la vérification des sources/templates archivés, des empreintes et de la reconstruction des prompts. Les annotations privées expected/context et identifiants n'affectent pas le prompt. Le moteur reçoit des cas assainis ; l'évaluation de référence a lieu après toutes les générations.

Après la génération : 24 lignes évaluées et opérationnelles, 24 générations brutes et tentatives ; 24 couples cas/méthode uniques ; 144/144 contrôles de mesure recalculés. Agrégats recalculés identiques ; onze copies de sources identiques aux empreintes et aux fichiers courants, prompts initiaux reconstruits exactement. Les 138 fichiers protégés par le relevé préalable (dont toutes les archives antérieures, données, moteur, validateur, T2/T3 et .env) sont inchangés. `analysis_audit.json` conserve les empreintes des 19 fichiers de mesure ainsi que celle de `comparison_v1_v2_v3.json`. La table versions conserve ensuite toutes les empreintes de cette nouvelle archive, rapport compris.

Commande utilisée (ne pas relancer sans autorisation) :

```sh
LLM_BASE_URL=http://127.0.0.1:8080/v1 LLM_MODEL=qwen2.5-1.5b-instruct \
LLM_TEMPERATURE=0 LLM_SEED=42 LLM_MAX_TOKENS=512 LLM_TIMEOUT=120 MAX_RETRIES=3 \
.venv/bin/python -m src.run_json_live --suite smoke
```

## Recommandation proposée

**Retenir V3 comme candidat final T1**, sous réserve de validation et d'une éventuelle évaluation Full autorisée. Sur le même Smoke, il restaure la syntaxe de M1/M4, réduit fortement les hallucinations face à V1, conserve tous les faits fournis, corrige la conversion TB, apporte une réponse entière à chaque méthode et évite les retries inutiles de V2. Il ne favorise pas seulement M2/M3 : les quatre méthodes atteignent les mêmes métriques sémantiques. Le coût total observé est inférieur.

Le compromis reste explicite : V2 M2/M3 hallucine légèrement moins (9 contre 10 champs), V3 n'améliore pas leur score historique (83,33 %) et sa seule réponse entière est le cas sans information. Aucun cas renseigné n'est entièrement correct. Les noms et les connecteurs restent une faiblesse majeure ; la hausse du score renseigné ne prouve pas une extraction parfaite. V1 demeure la seule version évaluée en Full, avec zéro réponse entière sur 120. Il serait injustifié d'annoncer V3 meilleure sur la tâche complète avant un Full autorisé. Aucune V4 préparée, aucun Full supplémentaire lancé, aucune publication Git réalisée.
