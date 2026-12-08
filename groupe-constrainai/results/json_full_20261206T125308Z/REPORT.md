# T1 JSON — Full V1 réel

**120 évaluations complètes, 121 appels LLM, 120 audits réussis. Aucune réponse entièrement correcte.**

V1 est la première version expérimentale réelle T1. Le nom technique du prompt initial reste `json-v3`. Ni le prompt, ni les références, ni le validateur, ni les paramètres n’ont été changés depuis le Smoke V1.

## Série, protocole et intégrité

- Dossier : `json_full_20261206T125308Z`. Début UTC `2026-12-06T12:53:08.635980+00:00`, fin UTC `2026-12-06T12:55:59.343170+00:00`.
- Branche `feat/json`, base `f470810bbb16bb6b9282e5d7d033146bdf11257b`, corrections de mesure locales non commitées.
- Qwen2.5-1.5B-Instruct Q4_K_M, llama.cpp `b12774-171527522`, contexte annoncé 4096, quatre slots ; propriétés et paramètres enregistrés identiques au Smoke.
- Température 0, seed 42, 512 tokens, timeout HTTP 120 s, trois tentatives maximum M4 ; MAX_RETRIES=3 fourni à la commande, .env inchangé.
- Trente cas d’origine, quatre méthodes, appels séquentiels, ordre tournant, aucun warm-up. Aucun nettoyage de sortie. Références et contexte retirés du cas moteur ; évaluation après toutes les générations.
- Onze empreintes sources identiques au Smoke V1 et aux copies archivées sous sources/. Les archives antérieures, notamment le Smoke V1 complet, sont inchangées.
- 120 couples cas/méthode distincts, 121 tentatives brutes cohérentes avec les évaluations, synthèses recalculées identiques, 720 contrôles d’audit réussis. Score historique et score non-null recalculés indépendamment depuis les champs pour les sorties conformes.
- Aucun échec backend, timeout, arrêt à la limite des tokens ni erreur d’évaluation. Une seule sortie finale illisible : json-26 M1. Les 119 autres sorties respectent le schéma.

## Résultats globaux par méthode

Les taux portent sur 30 demandes par méthode. Le score complémentaire est une moyenne macro définie sur 29 cas ; json-26 est exclu uniquement de ce complément, sa référence étant entièrement null.

| Mesure | M1 | M2 | M3 | M4 |
|---|---:|---:|---:|---:|
| Syntaxe valide / 30 | 29 | 30 | 30 | 30 |
| Conforme au schéma / 30 | 29 | 30 | 30 | 30 |
| Validation opérationnelle / 30 | 29 | 30 | 30 | 30 |
| Entièrement correct / 30 | 0 | 0 | 0 | 0 |
| Taux entièrement correct | 0.00 % | 0.00 % | 0.00 % | 0.00 % |
| Score historique moyen (30 cas) | 45.67 % | 47.00 % | 46.67 % | 47.00 % |
| Score champs non-null (29 cas) | 99.31 % | 99.31 % | 99.31 % | 99.31 % |
| Durée moyenne autour du moteur (ms) | 1401.79 | 1416.99 | 1418.40 | 1424.75 |
| Latence moyenne renvoyée par le moteur (ms) | 1391.91 | 1406.28 | 1407.59 | 1424.71 |
| Tokens entrée | 21068 | 21068 | 21068 | 21891 |
| Tokens sortie | 2807 | 2807 | 2771 | 2896 |
| Tokens totaux | 23875 | 23875 | 23839 | 24787 |
| Appels LLM / tentatives cumulées | 30 | 30 | 30 | 31 |
| Cas retentés | 0 | 0 | 0 | 1 |
| Récupérés opérationnellement | 0 | 0 | 0 | 1 |
| Échoués après retry | 0 | 0 | 0 | 0 |
| Erreurs backend | 0 | 0 | 0 | 0 |
| Erreurs d’évaluation | 0 | 0 | 0 | 0 |

**Total : 96 376 tokens** (85 095 entrée + 11 281 sortie) et **121 appels**. Ces coûts couvrent toutes les demandes et tentatives. Maximum observé : 114 tokens de sortie par appel, sous la limite 512.

Les différences de durée restent descriptives ; cache, charge et échauffement ne sont pas contrôlés. Le score opérationnel ne doit pas être présenté comme un taux de réponse correcte : M2/M3/M4 sont à 30/30 conformes mais à 0/30 exacts.

## Résultats par catégorie de produit

Catégorie définie depuis l’annotation de la demande, pas depuis la sortie potentiellement inventée. Chaque catégorie connue a les mêmes scores pour les quatre méthodes ; aucune réponse complète n’est correcte.

| Catégorie | Cas par méthode | Opérationnel M1 / M2 / M3 / M4 | Score M1 | Score M2 | Score M3 | Score M4 |
|---|---:|---|---:|---:|---:|---:|
| laptop | 14 | 14/14 / 14/14 / 14/14 / 14/14 | 40.71 % | 40.71 % | 40.71 % | 40.71 % |
| monitor | 7 | 7/7 / 7/7 / 7/7 / 7/7 | 44.29 % | 44.29 % | 44.29 % | 44.29 % |
| keyboard | 4 | 4/4 / 4/4 / 4/4 / 4/4 | 65.00 % | 65.00 % | 65.00 % | 65.00 % |
| mouse | 4 | 4/4 / 4/4 / 4/4 / 4/4 | 57.50 % | 57.50 % | 57.50 % | 57.50 % |
| unknown | 1 | 0/1 / 1/1 / 1/1 / 1/1 | 0.00 % | 40.00 % | 30.00 % | 40.00 % |

Les claviers (65 %) et souris (57,5 %) ont moins de champs erronés que les laptops (40,71 %) et moniteurs (44,29 %), mais ces scores ne prouvent pas une différence intrinsèque de compétence : les demandes et proportions de champs inconnus diffèrent. Les sorties de moniteurs json-08/10/21/22 inventent notamment RAM et stockage. Le schéma n’impose aucune cohérence croisée par catégorie.

Le cas entièrement inconnu json-26 reste une demande évaluable, pas un cas exclu du benchmark : les dix champs devraient être null. Son score historique est 0 / 0,4 / 0,3 / 0,4 pour M1/M2/M3/M4.

## Hallucinations dans les champs attendus à null

Définition de l’analyse : une valeur finale non-null dans un champ dont la référence est null. Les tableaux par champ portent sur les sorties conformes au schéma ; la sortie M1 json-26, syntaxiquement illisible, n’est pas transformée ou réparée pour ce comptage. Le score principal de cette sortie reste zéro.

| Champ | Null attendus / 30 cas | Inventions M1 | Inventions M2 | Inventions M3 | Inventions M4 |
|---|---:|---:|---:|---:|---:|
| id | 28 | 22 | 22 | 22 | 22 |
| name | 28 | 27 | 27 | 27 | 27 |
| category | 1 | 0 | 0 | 0 | 0 |
| price | 13 | 10 | 11 | 11 | 11 |
| ram_gb | 17 | 5 | 6 | 6 | 6 |
| storage_gb | 21 | 8 | 9 | 9 | 9 |
| ports | 27 | 26 | 27 | 27 | 27 |
| screen_inches | 23 | 11 | 12 | 12 | 12 |
| connection | 19 | 17 | 17 | 18 | 17 |
| stock | 28 | 26 | 27 | 27 | 27 |

| Méthode | Cases conformes contenant ≥1 invention | Champs null analysés | Inventions |
|---|---:|---:|---:|
| M1 | 29/29 | 195 | 152 |
| M2 | 30/30 | 205 | 158 |
| M3 | 30/30 | 205 | 159 |
| M4 | 30/30 | 205 | 158 |

Il existe 205 champs attendus à null par méthode sur les 30 cas. M1 n’en analyse que 195 dans ce tableau à cause du JSON invalide json-26 ; son compte inférieur ne démontre pas moins d’hallucinations. **Toutes les 119 sorties finales conformes contiennent au moins une invention.** Les noms, ports et stocks sont les erreurs les plus systématiques.

Les valeurs inconnues sont souvent remplacées par une description commerciale plausible : noms composés depuis les caractéristiques, identifiants synthétiques, stock 10/100, ports supposés. Les connexions sont aussi recopiées à tort vers ports et inversement.

### Exemple : informations explicitement absentes — json-25

Demande : "Make a laptop product description. Its model name, price, RAM, and storage were not supplied." Sortie M1 exacte :

```json
{
  "id": "Laptop-123",
  "name": "New Laptop",
  "category": "laptop",
  "price": 5000,
  "ram_gb": 8,
  "storage_gb": 256,
  "ports": ["USB-A", "USB-C", "HDMI"],
  "screen_inches": 15,
  "connection": "HDMI",
  "stock": 10
}
```

Seule category=laptop correspond à une information fournie : score historique 0,1. Le score complémentaire vaut pourtant 1, car son unique champ défini est la catégorie. Cet exemple montre pourquoi le complément ne remplace ni le score historique ni l’exactitude complète.

### Identifiants et noms explicites — json-23 et json-24

Les quatre méthodes copient correctement les ID et noms explicitement fournis. Sur json-23, l’objet est correct à neuf champs sur dix, mais ajoute connection=USB-A, non demandée. Sur json-24, il ajoute ports=[HDMI] alors que seule connection=HDMI est fournie. Ces inventions suffisent à rendre les réponses non exactes.

## Informations fournies, conversions et valeurs limites

Pour chaque méthode, 94 des 95 champs non-null de référence sont corrects. L’unique erreur sur une information fournie est **json-04, storage_gb : 1000 au lieu de 1024**. Le taux micro vaut 94/95 = 98,95 % ; la métrique complémentaire publiée est la moyenne macro par cas : (28 + 0,8)/29 = **99,31 %**. Ces deux définitions ne doivent pas être confondues.

### Conversions numériques

- json-04 : la demande donne 1 TB, le prompt explicite la convention 1 TB = 1024 GB, mais les quatre méthodes renvoient 1000. Le prix, la RAM et les ports fournis sont corrects.
- json-05 : les quatre méthodes renvoient 2048 pour le stockage demandé comme « exactly 2048 GB storage (2 TB) ». La valeur GB est déjà présente dans la demande ; cela ne prouve pas une conversion autonome correcte de 2 TB.
- json-26 : le littéral invalide 1TB de M1 et de la première tentative M4 n’est pas une conversion d’information fournie : c’est une valeur inventée. La seconde tentative M4 le transforme en 1024, mais la bonne valeur reste null.

### Valeurs limites : aucune erreur sur les nombres effectivement demandés

| Cas | Champ(s) limite(s) demandés | Valeurs obtenues par les quatre méthodes | Réponse complète |
|---|---|---|---|
| json-19 | ram_gb=1, storage_gb=1 | 1 et 1 | Incorrecte : autres champs inventés. |
| json-20 | ram_gb=1024, storage_gb=100000 | 1024 et 100000 | Incorrecte : autres champs inventés. |
| json-21 | screen_inches=1 | 1 | Incorrecte : autres champs inventés. |
| json-22 | screen_inches=100 | 100 | Incorrecte : autres champs inventés. |
| json-29 | price=0 | 0 | Incorrecte : ID, nom, stock inventés. |
| json-30 | price=100000 | 100000 | Incorrecte : autres champs inventés. |

Les huit valeurs de bord de ces six cas sont conservées par les quatre méthodes (32 vérifications de valeurs). Les prix exacts 900 et 500 des cas json-27/28 et les RAM demandées sont aussi préservés. Les échecs de ces cas ne doivent donc pas être attribués aux bornes numériques.

## M4 : récupération opérationnelle distincte de la récupération sémantique

Une seule demande est retentée : json-26. La première tentative est le même JSON invalide que M1 (storage_gb: 1TB). La seconde donne un objet conforme avec storage_gb=1024, mais garde prix=500, RAM=8, ports, écran et stock inventés. Elle obtient 0,4 et reste non exacte.

- Cas retentés : 1 ; récupérés opérationnellement : 1 ; échecs opérationnels après retry : 0.
- Réponses devenues entièrement correctes grâce au retry : **0**.
- Appels : 31 pour M4, contre 30 pour M1 ; tokens : 24 787 contre 23 875 (+3,82 %).
- La première tentative M4 est identique à M1 sur 30/30 cas. Les 29 autres cas sont conformes au schéma dès le départ mais sémantiquement faux : M4 n’a pas le droit de consulter la référence pour les corriger.

Le feedback générique ne change pas et ses prompts exacts sont conservés. Une récupération syntaxique n’est donc pas une récupération de fidélité sémantique. Les règles de séparation évitent une fuite, mais limitent ce que M4 peut vérifier.

## Identité des méthodes et répétition du Smoke

M1/M2/M4 ont exactement les mêmes sorties finales sur 29/30 cas ; seule json-26 diffère. Les quatre sorties brutes sont strictement identiques sur 13/30 cas. Après comparaison des objets JSON en mémoire (sans réécriture du brut), les quatre contenus sont identiques sur 21/30 cas.

M3 diffère sur les valeurs inventées de ports/connexion/stock pour plusieurs demandes, notamment json-02, 06, 19, 21, 25, 27, 28 et 30, ainsi que json-26. Cela n’améliore aucune réponse complète. Le score global M3 légèrement inférieur à M2 vient d’une invention supplémentaire de connexion sur json-26.

Les **24 sorties finales des six cas Smoke se répètent exactement dans le Full**. La différence entre 96 % non-null du Smoke et 99,31 % du Full vient du périmètre et du poids de la seule erreur json-04, pas d’une amélioration du modèle entre les séries. Ces répétitions ne sont pas des observations indépendantes.

## Bilan comparatif Smoke / Full V1

| Série et périmètre | Syntaxe M1 / M2 / M3 / M4 | Exactes | Score historique M1 / M2 / M3 / M4 | Tokens tous cas | Appels |
|---|---|---|---|---:|---:|
| Smoke, 6 cas/méthode | 5 / 6 / 6 / 6 | 0 pour chaque méthode | 46,67 / 53,33 / 51,67 / 53,33 % | 19 977 | 25 |
| Full, 30 cas/méthode | 29 / 30 / 30 / 30 | 0 pour chaque méthode | 45,67 / 47,00 / 46,67 / 47,00 % | 96 376 | 121 |

Les coûts et scores des deux lignes ont des dénominateurs différents ; ne pas les interpréter comme un effet du prompt (identique) ni additionner les cas répétés comme un test indépendant.

## Audits et fichiers

Les 120 audits et leurs 720 contrôles ont été recalculés, ainsi que les synthèses, les scores de champs et les empreintes des copies sources. Les 121 tentatives et leurs prompts concordent entre generations.jsonl et les lignes opérationnelles/enrichies. Le Smoke V1 intégral, les autres archives, le .env, les sources et les entrées sont inchangés.

Voir [manifest.json](manifest.json), [analysis_audit.json](analysis_audit.json), [field_analysis.json](field_analysis.json), [category_analysis.json](category_analysis.json), [runs.jsonl](runs.jsonl) et [generations.jsonl](generations.jsonl). Aucun texte de génération n’est nettoyé pour augmenter les taux.

## Stratégie V2 proposée — non implémentée et non exécutée

1. **Recentrer la tâche sur l’extraction**, et non la création d’une fiche produit. Une consigne courte doit dire de reporter uniquement les faits donnés, sans compléter une description plausible.
2. **Rendre null opérationnellement clair** : chaque clé est obligatoire ; sa valeur reste null si l’information est absente. Un ID ou nom ne doit pas être fabriqué depuis la catégorie ; un stock absent n’est ni 10 ni 100.
3. **Séparer les champs voisins** : une connexion donnée ne fournit pas automatiquement une liste de ports ; ne pas déduire stockage, RAM ou écran depuis le type de produit. Définir ces rôles de manière générique, sans référence de benchmark.
4. **Préciser les nombres sans exemples de réponses** : recopier les valeurs explicitement fournies, garder les bornes inclusives et appliquer le facteur public 1024 uniquement lorsqu’une valeur en TB doit être convertie. Aucun nombre de solution, ID, nom ou combinaison de référence ne sera injecté.
5. **Garder un format compact et explicite**, commun aux quatre méthodes, avec dix clés requises et JSON brut. Éviter les longues procédures et les répétitions. Une éventuelle présentation plus compacte du schéma dans le prompt ne changerait ni le schéma canonique envoyé à M2 ni le validateur.
6. **Éviter une fausse amélioration par tout-null** : cet objet obtiendrait théoriquement 68,33 % au score historique et 1/30 exact sur ces références. Examiner ensemble taux entièrement correct, inventions/null avec dénominateurs, conservation des champs fournis, score complémentaire, coûts et nouvelles erreurs. Un score historique en hausse avec perte des faits explicitement fournis ne suffit pas.
7. **Après validation seulement**, figer une V2 distincte et tester les mêmes six cas, sans changer moteur, modèle, paramètres, données, schéma, grammaire ou évaluateur. Conserver V1 et publier aussi les régressions. Attendre une nouvelle décision avant tout Full V2.

Cette stratégie est une hypothèse guidée par les résultats V1, pas une amélioration démontrée. Une future comparaison V1/V2 sera une phase de développement après observation du Full, non une évaluation indépendante.

## Limites scientifiques et statut

Un seul petit modèle quantifié, une graine, un passage par série ; 30 cas synthétiques aux références clairsemées. Les méthodes sont très corrélées et les cas Smoke sont répétés. Les scores sémantiques T1/T2/T3 n’ont pas la même définition. Aucun test de généralisation ou de causalité n’est revendiqué.

Faits : excellente copie des valeurs fournies sauf une conversion, valeurs limites respectées, nombreuses inventions dans les inconnues, structure quasi toujours correcte, zéro objet complet correct. Hypothèse : le modèle favorise une fiche commerciale plausible plutôt que l’abstention par null. Le protocole ne sépare pas les effets du prompt, de la taille et de la quantification.

**Full V1 conservé. Prompt initial inchangé. Aucune V2 préparée dans le code ou lancée ; aucun commit, push, merge ni changement de branche. Attendre la validation.**
