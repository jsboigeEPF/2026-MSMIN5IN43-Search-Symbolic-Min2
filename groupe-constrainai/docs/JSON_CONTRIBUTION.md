# T1 JSON — préparation et premier Smoke réel

## Dernier état expérimental

V1 (`json-v3`, Smoke/Full), V2 (`json-extract-v2`, Smoke) et V3 (`json-extract-v3`, Smoke/Full) sont archivées exactement, sources, gabarits de prompt et empreintes compris. V3 reste le prompt final retenu après le Full : forte réduction des hallucinations, mais régression syntaxique M1/M4. Full V3 : 25/30, 30/30, 30/30, 26/30 conformes ; 1, 2, 2, 1 réponses entières. M4 récupère un format, aucune réponse entière par nouvelle tentative. Aucun Full V2, aucune V4.

Résultats complets, cinq expériences et limites : [T1_RESULTS.md](T1_RESULTS.md). Métadonnées exactes : [prompts/json_versions.json](prompts/json_versions.json). V2/V3 sont des expériences de développement après observation des versions précédentes, pas des évaluations indépendantes. Les 24 cas hors Smoke ne sont pas un jeu indépendant. Aucun résultat négatif n'est exclu. Publication Git en attente de validation.

## État et périmètre figé

Branche `feat/json`, base `f470810`. Le prompt initial V1 portait le nom de code
`json-v3`, sans trois expériences LLM implicites. Le constructeur actif est V3
(`json-extract-v3`) ; les 30 cas/références, le schéma et la grammaire sont inchangés. Aucun changement
au moteur partagé, à T2/T3, au notebook ou aux archives expérimentales.

À l’issue de la préparation, aucune expérience JSON réelle n’avait été exécutée. Le
premier Smoke réalisé depuis est présenté ci-dessus. Les vérifications natives
et les clients simulés ne fournissent aucune mesure de qualité du LLM. Un Smoke
et un Full demandent une validation distincte. Pas de nettoyage des sorties.

## Schéma, extraction et validation

`data/product_schema.json` est le schéma canonique des dix champs. Les valeurs
absentes/inapplicables sont null ; la convention publique est 1 TB = 1024 GB.
T1 extrait la phrase : elle ne complète pas avec les données du catalogue, même
lorsqu'un ID connu apparaît. Les catégories/connexions restent limitées au
vocabulaire du projet. Les bornes de schéma ne modélisent pas toute la réalité
matérielle et aucune cohérence croisée par catégorie n'est revendiquée.

`validate()` ne lit jamais la référence et garde semantic_score=None. Elle
contrôle JSON strict, doublons, nombres non finis, schéma et profondeur
excessive. M4 utilise uniquement ce callback et le feedback générique existant.
Une réponse conforme au schéma mais sémantiquement fausse peut donc arrêter M4.

`evaluate()` intervient après toutes les générations. Les sorties invalides avec
référence correcte reçoivent zéro **dans le résultat retourné et les agrégats**.
Les références incorrectes sont des erreurs d'évaluation, pas des erreurs modèle.
Une génération signalée en erreur est toujours non réussie et non notée, même si
son texte ressemble à une réponse exacte. Le brut reste conservé.

## Métriques sémantiques

- Score historique inchangé : nombre de champs correspondants / 10. Les nombres
  sont comparés par valeur, sans confondre booléens et nombres ; l'ordre des ports
  n'importe pas. Une valeur inventée à la place de null reste pénalisée.
- `fully_correct` et son taux sont systématiques : dix champs corrects, conformité
  opérationnelle et absence d'erreur serveur. Dénominateur : toutes les demandes
  de la suite, pas uniquement les sorties exécutables.
- Complément `explicit_field_score` : proportion des champs **non-null dans la
  référence** dont la valeur est correcte. Moyenne macro par cas, avec
  `explicit_scored_runs`. Indéfini (null) si aucun champ n'est renseigné, comme
  json-26 ; une sortie invalide reçoit zéro lorsque le score est défini.

Le complément ne remplace pas le score historique : il ne pénalise pas, à lui
seul, les inventions dans les champs inconnus. Le score à dix champs peut être
élevé grâce aux nulls : un objet tout-null obtiendrait théoriquement 68,33 % en
moyenne et seulement 1/30 exact. Ce calcul n'est pas une génération mesurée.

## Protocole et Smoke fixé avant toute génération

Modèle : Qwen2.5-1.5B-Instruct Q4_K_M, alias `qwen2.5-1.5b-instruct`, serveur local
port 8080. Température 0, graine 42, 512 tokens, timeout HTTP 120 s, trois tentatives
maximum pour M4. Le runner refuse les autres valeurs, y compris MAX_RETRIES
non vide différent de 3. Aucun échauffement ; appels séquentiels, ordre des méthodes
décalé à chaque cas. Le moteur reste inchangé.

| Cas Smoke | Rôle |
|---|---|
| json-04 | Laptop, conversion 1 TB et ports multiples |
| json-07 | Monitor, écran et connexion |
| json-11 | Keyboard |
| json-18 | Mouse, informations absentes |
| json-26 | Catégorie et toutes les valeurs inconnues |
| json-29 | Laptop, prix zéro et trois ports |

Ces six cas sont choisis avant la première génération réelle. Le Full comprend
les 30 cas d'origine ; aucune référence n'est modifiée. Si des changements sont
ensuite décidés après le Smoke, les séries seront conservées et qualifiées de
développement, pas d'évaluation indépendante.

## Mesures, audit et traçabilité

Le runner réutilise `RecordingClient`, `audit_run`, `total_if_known` et le
preflight de T2, sans modifier leurs fichiers. Il confirme également le nom de
quantification Q4_K_M. Le preflight identifie le modèle annoncé, sans prouver
l'identité cryptographique des poids. Température et seed des requêtes
surchargent les valeurs serveur par défaut.

`engine_wall_ms` entoure seulement engine.run ; les écritures et l'évaluation
sémantique sont exclues. La latence renvoyée par le moteur est enregistrée
séparément ; M4 comprend sa boucle et ses validations. Les audits vérifient
appels, tokens cumulés et cohérence des durées. Un audit en échec interrompt la
série en conservant les enregistrements bruts.

`retried_runs`, `recovered_by_retry`, `failed_after_retry` décrivent une
récupération **opérationnelle**, pas nécessairement sémantique. Appels réels,
tokens entrée/sortie/total et taux entièrement correct sont exportés. Une mesure
inconnue reste null, jamais zéro.

Chaque série crée un nouveau `results/json_{smoke|full}_<UTC>/`, sans écrasement :

- manifest : statut running/completed/interrupted, suite et cas, paramètres,
  versions Python/plateforme/paquets, propriétés serveur et empreintes ;
- sources/ : copies exactes des sources utilisées, contrats et dépendances inclus ;
- prompt_gabarit de prompt.txt et prompts.jsonl : gabarit de prompt et prompts initiaux exacts ;
- generations.jsonl : une ligne par tentative avec prompt exact, brut et usage ;
- operational_runs.jsonl : validation pendant génération, tentatives et audits ;
- runs.jsonl, evaluations.json, summary.json : résultats post-génération.

Les références sont retirées des cas moteur et du contexte. Elles ne servent
jamais au feedback M4 ; la référence présente dans le snapshot du dataset sert
uniquement à la reproduction et à l'évaluation, pas à une requête au modèle.
Les tentatives achevées sont écrites hors du chronométrage après chaque passage
moteur ; celles d'un M4 interrompu sont aussi sauvées lorsque l'exception est
interceptée. Un arrêt brutal du processus ne garantit pas la sauvegarde du dernier
passage ; le statut et les nombres doivent être vérifiés avant toute analyse.

## Compatibilité réelle sans génération

Le contrôle contre les bibliothèques llama.cpp installées accepte les 30
références dans M2 et M3. Certaines bornes et l'unicité des ports ne sont pas
entièrement imposées par la conversion M2 ; M3 ne garantit pas les bornes.
Le validateur Python reste obligatoire. Voir [JSON_COMPATIBILITY.md](JSON_COMPATIBILITY.md)
pour les 86 reconnaissances, le rapport et les commandes natives.
Le parcours HTTP avec génération a depuis été vérifié sur les six cas du Smoke V1 ; cela ne prouve pas la prise en charge de tous les mots-clés du schéma.

## Installation et tests

Depuis `groupe-constrainai`, avec Python stable compatible (Mac actuel : 3.10.13) :

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest tests -q
```

Les tests déterministes incluent les échecs de scoring, références invalides,
ports, chaînes longues/profondeur, protocole, serveur en erreur, audits, nouvelles tentatives,
non-écrasement, interruptions, snapshots et séparation temporelle génération /
évaluation de 120 appels simulés. Aucun test standard n'appelle le serveur.
La suite mesurée avant cette correction comptait 202 tests ; le résultat final
de cette préparation est consigné dans la section de vérification ci-dessous.

## Commandes préparées — ne pas exécuter sans validation

Démarrer séparément le serveur historique avec le modèle déjà disponible, puis
utiliser le même environnement pour les deux suites. `.env.example` énumère les
variables ; ne pas publier le fichier .env ou les poids.

```bash
export LLM_BASE_URL=http://127.0.0.1:8080/v1
export LLM_MODEL=qwen2.5-1.5b-instruct
export LLM_TEMPERATURE=0
export LLM_SEED=42
export LLM_MAX_TOKENS=512
export LLM_TIMEOUT=120
export MAX_RETRIES=3
.venv/bin/python -m src.run_json_live --suite smoke
```

Après examen et validation du Smoke seulement :

```bash
.venv/bin/python -m src.run_json_live --suite full
```

Le Full n'est pas déclenché automatiquement. Aucune commande ci-dessus n'a été
utilisée pour une expérience réelle pendant cette préparation.

## Notebook et intégration future

Le notebook global n'est pas modifié dans cette phase. Le plan détaillé est dans
[JSON_NOTEBOOK_PLAN.md](JSON_NOTEBOOK_PLAN.md) : adaptateurs des trois formats,
T2 V3 et T3 V1 explicitement retenus, exclusions et métriques distinctes, tests de
non-régression. Il sera appliqué après intégration de T1 avec la branche commune.
Les 244 tests de cette branche ne comprennent pas la finalisation T3 ; ils ne
remplacent pas une future exécution de la suite réunie.

## Assistance IA

Développement initial assisté par IA ; corrections, contrôles et plan préparés
avec Codex. L'auteur et le groupe restent responsables de relire et valider avant
expérimentation ou publication. Aucun commit, push, merge ni changement de branche.


## Vérification finale de cette préparation

Commande réellement exécutée : `.venv/bin/python -m pytest tests -q` :
**244 passed in 4.65s**, dont 53 tests du validateur T1 et 27 tests du runner
simulé, plus les 164 tests existants de cette branche. Le dernier passage inclut
les garde-fous sur erreurs serveur, reprises, références invalides et conservation
de la politique de schéma pour les chaînes longues. La validation opérationnelle
M4 reste syntaxe + schéma, sans score sémantique ou nouvelle borne métier.

Les 54 fichiers protégés ont les mêmes empreintes avant/après, notamment le
prompt initial, les données, le schéma, la grammaire, le moteur, T2/T3, le notebook
et les archives disponibles sur cette branche. Aucune nouvelle expérience dans
results/. `git diff --check` réussit. Le notebook global n'a pas été modifié.

Empreinte du fichier initial `src/tasks/json_task.py` :
`cc2498bd944fb5d24235872701f1fade5170ef83a47720b73607bd124de68632`.
Empreinte de `data/json_cases.json` :
`13549f3e959e4c32a40ef7b87c93343b464120e9e80ab025a3452d2b8860e4aa`.

Le précontrôle réel, par GET uniquement, confirme le serveur et le modèle
historiques. **L'environnement local contenait MAX_RETRIES=2** : le nouveau
contrôle l'a correctement refusé. Un précontrôle avec `MAX_RETRIES=3` explicitement
fourni a réussi. Le .env n'a pas été édité ; le bloc de commandes Smoke ci-dessus
fixe la bonne valeur. Aucun Smoke/Full réel n'a été exécuté, aucun modèle chargé
par les outils natifs et aucune commande de publication Git utilisée.


## Fichiers de cette préparation

Modifiés :

- README.md (passages T1 uniquement)
- docs/JSON_CONTRIBUTION.md
- docs/TASK_JSON.md
- src/run_json_live.py
- src/validators/json_validator.py
- tests/test_json.py

Ajoutés :

- docs/JSON_COMPATIBILITY.md
- docs/JSON_NOTEBOOK_PLAN.md
- docs/json_compatibility/report.json
- docs/json_compatibility/converted_schema.gbnf (contrôle dérivé, non actif)
- tests/test_json_live.py
- tests/check_json_grammars.py
- tests/json_gbnf_check.cpp
- tests/json_schema_to_gbnf.cpp


## Préparation et contrôle du Smoke V2

V1 a été archivée avant modification du constructeur. V2 rend l'extraction stricte,
les champs inconnus à null, l'absence de valeurs par défaut et la distinction
ports/connexion plus explicites, avec le même schéma rendu compact. Aucun exemple
de solution ou règle spécifique à un cas n'est fourni. Template : 2408 → 1951
caractères. Le nom technique V2 est distinct du nom historique V1.

Tous les tests ont été exécutés avant génération : **248 passed in 4.90s**.
Les quatre cas supplémentaires vérifient les sources/gabarits de prompt des deux versions,
les archives et prompts V1, l'invariance aux références/contexte/IDs privés et le
schéma compact sans changement canonique. Les contrôles existants de séparation
M4 et d'évaluation post-génération restent actifs.

Les 24 audits et 144 contrôles du Smoke V2 sont réussis et recalculés. Les sources
mesurées sont identiques à V1 sauf le constructeur/version de prompt. Aucune
modification de validateur, moteur, données, T2/T3 ou notebook ; .env et archives
antérieures intacts. Aucun Full V2, aucune publication Git. Les statistiques de
V2 sont mixtes et n'autorisent pas une conclusion de supériorité globale.
