# T1 JSON — Smoke V2 et comparaison Smoke V1 / V2

**V2 apporte un gain partiel en M2/M3, une perte de fidélité sur une catégorie et une forte régression syntaxique M1/M4. Zéro réponse entièrement correcte dans les deux versions.**

## Versions, archivage et protocole

- V1 expérimentale : nom technique `json-v3`, source initiale exacte archivée sous docs/prompts/json_v1.py.txt ; Smoke et Full V1 conservés intégralement.
- V2 expérimentale : nom technique `json-extract-v2`, source et template archivés avant le Smoke sous docs/prompts/json_v2.py.txt et json_v2_template.txt. Correspondances et empreintes : docs/prompts/json_versions.json.
- V2 a été conçue après observation du Smoke et du Full V1. **Comparaison de développement, pas une évaluation indépendante.**
- Suite V2 : `json_smoke_20261206T130755Z`, début UTC `2026-12-06T13:07:55.498882+00:00`, fin UTC `2026-12-06T13:08:37.332259+00:00` ; 24 évaluations et 34 appels réels.
- Branche `feat/json`, modèle Qwen2.5-1.5B-Instruct Q4_K_M, llama.cpp b12774-171527522 ; mêmes propriétés serveur enregistrées que V1.
- Température 0, seed 42, 512 tokens, timeout HTTP 120 s, trois tentatives maximum M4 ; MAX_RETRIES=3 fourni à la commande, .env inchangé.
- Cas inchangés : json-04, 07, 11, 18, 26, 29 ; ordre tournant des méthodes, aucun warm-up, aucune réparation automatique des sorties.
- Parmi les onze sources de mesure, seul le constructeur/version de prompt change. Données/références, schéma, grammaire, validateur et moteur sont identiques à V1 ; aucun fichier T2/T3 ni notebook modifié.

## Modifications et tests avant génération

V2 remplace la formulation de création de fiche par une extraction de faits, demande null pour les informations absentes, interdit valeurs par défaut/ID/noms/stock inventés, distingue ports et connexion, renforce la conversion publique TB × 1024 et compacte la présentation du même schéma. Aucune solution, phrase de benchmark, ID de cas ou réponse attendue n’est insérée dans le template.

Template : 2408 → 1951 caractères ; tokens des prompts initiaux des six cas : 4230 → 3108. Le schéma canonique envoyé à M2 et le validateur restent inchangés.

Commande réellement exécutée avant Smoke V2 : `.venv/bin/python -m pytest tests -q` : **248 passed in 4.90s**. Les nouveaux tests contrôlent les archives V1/V2, les prompts réellement utilisés en V1, l’identité du schéma compact et l’invariance aux références/contexte privés et identifiants de cas. Les tests M4 de séparation et de temporalité sont conservés. Le prompt V2 est resté figé après ces tests et après les résultats.

## Comparaison des métriques

Chaque cellule indique **Smoke V1 → Smoke V2**. Six cas par méthode ; score complémentaire défini sur cinq cas (json-26 exclu de ce seul indicateur).

| Mesure | M1 | M2 | M3 | M4 |
|---|---:|---:|---:|---:|
| Syntaxe valide / 6 | 5 → 1 | 6 → 6 | 6 → 6 | 6 → 1 |
| Conforme au schéma / 6 | 5 → 1 | 6 → 6 | 6 → 6 | 6 → 1 |
| Entièrement correct / 6 | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 |
| Taux entièrement correct | 0.00 % → 0.00 % | 0.00 % → 0.00 % | 0.00 % → 0.00 % | 0.00 % → 0.00 % |
| Score historique moyen (6 cas) | 46.67 % → 15.00 % | 53.33 % → 83.33 % | 51.67 % → 83.33 % | 53.33 % → 15.00 % |
| Score sur champs non-null (5 cas) | 96.00 % → 20.00 % | 96.00 % → 80.00 % | 96.00 % → 80.00 % | 96.00 % → 20.00 % |
| Durée moyenne autour du moteur (ms) | 1562.15 → 1311.55 | 1362.52 → 1202.14 | 1348.68 → 1130.32 | 1547.41 → 3305.72 |
| Latence moyenne renvoyée par le moteur (ms) | 1553.35 → 1309.44 | 1351.65 → 1191.15 | 1337.74 → 1119.41 | 1547.36 → 3305.68 |
| Tokens entrée | 4230 → 3108 | 4230 → 3108 | 4230 → 3108 | 5053 → 9317 |
| Tokens sortie | 537 → 485 | 537 → 485 | 534 → 464 | 626 → 1293 |
| Tokens totaux | 4767 → 3593 | 4767 → 3593 | 4764 → 3572 | 5679 → 10610 |
| Appels LLM / tentatives cumulées | 6 → 6 | 6 → 6 | 6 → 6 | 7 → 16 |
| Cas retentés | 0 → 0 | 0 → 0 | 0 → 0 | 1 → 5 |
| Récupérés opérationnellement | 0 → 0 | 0 → 0 | 0 → 0 | 1 → 0 |
| Échoués après retry | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 5 |
| Erreurs backend | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 |
| Erreurs d’évaluation | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 |

**Total : 19 977 → 21 368 tokens (+6,96 %), 25 → 34 appels.** Les tokens baissent pour M1/M2/M3 mais augmentent fortement pour M4 à cause des retries. Les durées restent descriptives (ordre, cache, charge non contrôlés).

Les 24 audits V2 ont été recalculés : **144 contrôles réussis**. Aucun HTTP error, timeout, arrêt à la limite des tokens ni erreur d’évaluation. Les dix sorties finales non lisibles (cinq M1, cinq M4) sont toutes entourées de balises Markdown. Les 14 sorties finales lisibles respectent le schéma.

## Comparaison cas par cas

Chaque cellule indique le score historique V1 → V2. Une sortie invalide reçoit zéro, sans nettoyage ni extraction du JSON contenu dans les balises.

| Cas | M1 | M2 | M3 | M4 |
|---|---:|---:|---:|---:|
| json-04 | 0.4 → 0.0 | 0.4 → 0.9 | 0.4 → 0.9 | 0.4 → 0.0 |
| json-07 | 0.6 → 0.0 | 0.6 → 0.8 | 0.6 → 0.8 | 0.6 → 0.0 |
| json-11 | 0.6 → 0.0 | 0.6 → 0.8 | 0.6 → 0.8 | 0.6 → 0.0 |
| json-18 | 0.5 → 0.0 | 0.5 → 0.8 | 0.5 → 0.8 | 0.5 → 0.0 |
| json-26 | 0.0 → 0.0 | 0.4 → 0.8 | 0.3 → 0.8 | 0.4 → 0.0 |
| json-29 | 0.7 → 0.9 | 0.7 → 0.9 | 0.7 → 0.9 | 0.7 → 0.9 |

### json-04 : conversion corrigée en M2/M3, nom toujours inventé

Sortie exacte M2 V2 :

```json
{
  "id": null,
  "name": "Described Laptop",
  "category": "laptop",
  "price": 780,
  "ram_gb": 16,
  "storage_gb": 1024,
  "ports": ["USB-A", "USB-C"],
  "screen_inches": null,
  "connection": null,
  "stock": null
}
```

Le stockage passe de 1000 à 1024 conformément à la convention publique ; tous les champs fournis sont préservés. ID, écran, connexion et stock absents restent null. Le nom Described Laptop n’est pas fourni et empêche l’exactitude complète. M1/M4 produisent du texte entouré de balises : aucune correction de conversion ne leur est créditée dans les métriques officielles.

### json-18 : régression sur une information fournie

La demande indique explicitement une souris. Sortie exacte M2 V2 :

```json
{
  "id": null,
  "name": "Wireless Mouse",
  "category": null,
  "price": null,
  "ram_gb": null,
  "storage_gb": null,
  "ports": null,
  "screen_inches": null,
  "connection": null,
  "stock": null
}
```

M2/M3 effacent category=mouse en null, alors que V1 préservait cette information. La réduction des inventions (ID, ports, connexion, stock) augmente le score historique de 0,5 à 0,8 malgré cette perte. Le score complémentaire de ce cas passe de 1 à 0. Le nom Wireless Mouse reste inventé.

M4 finit avec category=mouse mais ajoute un ID M001 et conserve les balises ; la réponse demeure invalide. Ce détail qualitatif n’est pas utilisé pour attribuer un score aux sorties non lisibles.

### json-26 : pas de réponse tout-null, placeholders incorrects

En V2, M2/M3 mettent les attributs numériques et techniques inconnus à null mais écrivent id="unknown" et name="unknown". Ce sont des chaînes de caractères, pas des valeurs null. Ces deux champs étaient correctement null dans leurs sorties V1 : il s’agit de deux nouvelles erreurs locales, malgré le progrès global de ce cas.

### json-07, json-11 et json-29

Les faits fournis sont préservés en M2/M3. Les IDs et stocks sont désormais null, mais des noms restent inventés. Les connexions HDMI/USB-A des cas monitor/keyboard sont encore recopiées dans ports, qui devrait être null. Le prix zéro de json-29 et ses caractéristiques sont conservés ; seul le nom New Laptop reste erroné.

## Hallucinations : taux et couverture

Une hallucination de champ est définie ici comme une valeur non-null lorsque la référence attend null. Le calcul porte seulement sur les objets conformes au schéma ; les sorties Markdown restent invalides et ne sont pas nettoyées.

| Méthode | Cas conformes V1 → V2 | Champs null analysés V1 → V2 | Inventions V1 → V2 | Taux conditionnel V1 → V2 |
|---|---:|---:|---:|---:|
| M1 | 5 → 1 | 32 → 5 | 21 → 1 | 65.62 % → 20.00 % |
| M2 | 6 → 6 | 42 → 42 | 27 → 9 | 64.29 % → 21.43 % |
| M3 | 6 → 6 | 42 → 42 | 28 → 9 | 66.67 % → 21.43 % |
| M4 | 6 → 1 | 42 → 5 | 27 → 1 | 64.29 % → 20.00 % |

Le taux M1/M4 V2 ne concerne que json-29 (cinq champs null sur les 42 du Smoke). **Il n’est pas comparable comme preuve d’amélioration globale** au taux V1 portant sur davantage de cas ; leurs cinq autres sorties échouent sur la syntaxe. M2/M3 conservent au contraire la même couverture de 42 champs null et démontrent un recul réel des inventions sur ce périmètre.

| Champ attendu à null | Nombre de positions / Smoke | M2 inventions V1 → V2 | M3 inventions V1 → V2 |
|---|---:|---:|---:|
| id | 6 | 5 → 1 | 5 → 1 |
| name | 6 | 5 → 6 | 5 → 6 |
| category | 1 | 0 → 0 | 0 → 0 |
| price | 2 | 1 → 0 | 1 → 0 |
| ram_gb | 4 | 1 → 0 | 1 → 0 |
| storage_gb | 4 | 1 → 0 | 1 → 0 |
| ports | 4 | 4 → 2 | 4 → 2 |
| screen_inches | 5 | 2 → 0 | 2 → 0 |
| connection | 4 | 2 → 0 | 3 → 0 |
| stock | 6 | 6 → 0 | 6 → 0 |

En V2 M2/M3, les neuf inventions restantes sont six noms, deux listes de ports et un ID. **Chaque sortie conforme contient encore au moins une invention**, d’où zéro réponse entièrement correcte.

## Conservation des faits et risque de sur-abstention

- M2/M3 : 17/18 champs fournis corrects en V1 et en V2. La conversion corrigée ajoute un champ correct, mais la catégorie mouse perdue en retire un autre. Le taux micro reste 94,44 %, tandis que la moyenne macro par cas passe de 96 à 80 % : la catégorie était l’unique fait fourni de json-18.
- M1/M4 V2 : seuls cinq champs fournis sont évaluables dans leur unique sortie conforme (json-29), tous corrects. Les treize autres ne sont pas crédités ; la moyenne officielle sur cinq cas définis tombe à 20 %. Ne pas présenter le 5/5 conditionnel comme une conservation globale.
- Aucune sortie conforme n’est entièrement tout-null. Ce n’est donc pas une stratégie systématique tout-null sur les objets observés, mais **une suppression réelle d’information existe** sur json-18 M2/M3.
- Le cas entièrement inconnu json-26 n’est pas exact : deux placeholders restent non-null. Un bon score sur les nulls ne suffit pas à démontrer le respect complet de la politique.

## Syntaxe et M4

M1/M4 entourent json-04, 07, 11, 18 et 26 de balises Markdown malgré la consigne de JSON brut. Exemple exact M1 json-04 :

````text
```json
{
  "id": null,
  "name": "Described Laptop",
  "category": "laptop",
  "price": 780,
  "ram_gb": 16,
  "storage_gb": 1024,
  "ports": ["USB-A", "USB-C"],
  "screen_inches": null,
  "connection": null,
  "stock": null
}
```
````

Erreur : Malformed or truncated JSON at line 1, column 1: Expecting value. Les balises ne sont pas retirées, et aucun score hypothétique après nettoyage n’est substitué aux mesures.

M4 retente ces cinq cas trois fois chacun, sans récupération opérationnelle ni sémantique. Quatre répètent exactement le même texte aux trois tentatives ; json-18 change après la première puis répète sa seconde sortie. La première tentative M4 est identique à M1 sur les six cas.

V1 récupérait opérationnellement json-26 (1/1 cas retenté) sans exactitude complète ; V2 ne récupère aucun des cinq cas retentés. Le feedback reste celui du moteur commun et ne contient aucune référence. La réussite des tests de non-fuite ne garantit pas la réussite de la réparation.

## Audits, preuves et limites

Voir [manifest.json](manifest.json), [analysis_audit.json](analysis_audit.json), [comparison_v1_v2.json](comparison_v1_v2.json), [runs.jsonl](runs.jsonl) et [generations.jsonl](generations.jsonl). Les 34 tentatives, prompts exacts, usages et agrégats concordent. Les sources copiées reproduisent le prompt figé et seul son fichier diffère de V1 parmi les onze sources mesurées.

Les sources V1 et V2, templates et métadonnées sont également conservés dans docs/prompts/. V1 Smoke/Full restent intacts. Aucun fichier de données, schéma, grammaire, validateur, moteur, T2/T3 ou notebook n’a changé. .env intact ; aucune sortie corrigée automatiquement.

Plusieurs éléments du prompt changent ensemble (formulation d’extraction, règles et schéma compact) : la série ne permet pas d’attribuer causalement les gains ou régressions à une seule phrase. Un modèle, une graine, six cas connus ; comparaisons de développement après observation de V1, sans évaluation indépendante.

## Conclusion de cette étape

**V2 ne constitue pas une amélioration globale démontrée.** M2/M3 réduisent fortement les inventions et corrigent la conversion, mais restent à zéro exact et perdent une catégorie fournie. M1/M4 régressent fortement sur la syntaxe et les scores. La hausse de score historique ne doit donc pas masquer les régressions.

Conserver V2 telle qu’évaluée, sans nettoyage, sélection des seules sorties favorables, nouvelle itération ou modification rétroactive des règles. Le code reste au prompt V2 pour revue, pas comme choix final approuvé. **Aucun Full V2 lancé ; attendre la validation avant toute suite.** Aucun git add, commit, push, merge ou changement de branche.
