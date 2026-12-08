# T1 JSON — résultats expérimentaux V1, V2 et V3

**Bilan final : les cinq expériences sont terminées. Full V3 : 120 évaluations, 129 appels, 120 audits réussis. V3 est conservé comme prompt final proposé, avec forte réduction des hallucinations mais régression syntaxique M1/M4.**

V3 (`json-extract-v3`) reste strictement figé depuis son Smoke. V1/V2 et toutes les expériences antérieures sont conservées. La dernière section compare Full V1/V3, analyse les 24 cas complémentaires et synthétise les cinq expériences. Il s'agit d'expériences de développement après observation des résultats précédents, non d'une évaluation indépendante. Aucune V4 ni expérience supplémentaire.

**Full V1 : 120 évaluations, 121 appels et 120 audits réussis ; zéro réponse entière.**

Le bilan Full et la stratégie V2 non implémentée figurent après l’historique Smoke.

## Historique — Smoke V1

**24 évaluations terminées, 25 appels LLM, 24 audits réussis. Aucune réponse entièrement correcte.**

V1 désigne ici la première expérience réelle T1. Le nom interne du prompt reste `json-v3`, inchangé depuis la préparation ; aucune génération V2/V3 T1 n’est impliquée par ce nom.

## Série et protocole

- Dossier : `json_smoke_20261206T124436Z` ; début UTC `2026-12-06T12:44:36.866482+00:00`, fin UTC `2026-12-06T12:45:11.977198+00:00`.
- Branche `feat/json`, base `f470810bbb16bb6b9282e5d7d033146bdf11257b`, corrections de mesure locales non commitées ; sources exactes dans `results/json_smoke_20261206T124436Z/sources/` et empreintes dans `manifest.json`.
- Modèle annoncé Qwen2.5-1.5B-Instruct Q4_K_M, llama.cpp `b12774-171527522`, contexte annoncé 4096, quatre slots.
- Température 0, graine 42, 512 tokens, timeout HTTP 120 s, trois tentatives maximum pour M4. MAX_RETRIES=3 fourni à la commande ; .env inchangé.
- Aucun échauffement ; appels séquentiels, ordre des méthodes tournant par cas. Aucun nettoyage de sortie. Références et contexte retirés des cas moteur ; évaluation après la dernière génération.
- Prompt initial, 30 cas/références, schéma, grammaire, moteur et tests inchangés avant/après. Aucune archive antérieure modifiée. Aucun Full lancé.

## Résultats par méthode

Six cas par méthode ; le score historique porte sur dix champs. Le score complémentaire est une moyenne macro sur les champs non-null des références et n’est défini que sur cinq cas (json-26 exclu de ce seul indicateur).

| Mesure | M1 | M2 | M3 | M4 |
|---|---:|---:|---:|---:|
| Syntaxe valide / 6 | 5 | 6 | 6 | 6 |
| Schéma conforme / 6 | 5 | 6 | 6 | 6 |
| Validation opérationnelle / 6 | 5 | 6 | 6 | 6 |
| Réponses entièrement correctes / 6 | 0 | 0 | 0 | 0 |
| Taux entièrement correct | 0.00 % | 0.00 % | 0.00 % | 0.00 % |
| Score historique moyen (6 cas) | 46.67 % | 53.33 % | 51.67 % | 53.33 % |
| Score sur champs non-null (5 cas) | 96.00 % | 96.00 % | 96.00 % | 96.00 % |
| Durée moyenne autour du moteur (ms) | 1562.15 | 1362.52 | 1348.68 | 1547.41 |
| Latence moyenne renvoyée par le moteur (ms) | 1553.35 | 1351.65 | 1337.74 | 1547.36 |
| Tokens entrée | 4230 | 4230 | 4230 | 5053 |
| Tokens sortie | 537 | 537 | 534 | 626 |
| Tokens totaux | 4767 | 4767 | 4764 | 5679 |
| Appels LLM / tentatives cumulées | 6 | 6 | 6 | 7 |
| Cas retentés | 0 | 0 | 0 | 1 |
| Récupérés opérationnellement | 0 | 0 | 0 | 1 |
| Échoués après nouvelle tentative | 0 | 0 | 0 | 0 |
| Erreurs serveur | 0 | 0 | 0 | 0 |
| Erreurs d’évaluation | 0 | 0 | 0 | 0 |

**Total : 19 977 tokens**, dont 17 743 en entrée et 2 234 en sortie ; **25 appels**. Les 23 sorties finales lisibles respectent le schéma. L’unique rejet syntaxique est json-26 M1. Aucun HTTP error, timeout ou arrêt à la limite des tokens enregistré ; maximum observé de 98 tokens de sortie par appel.

Les durées sont descriptives : M4 a une moyenne légèrement inférieure à M1 malgré un appel de plus. L’ordre, le cache et la charge ne sont pas contrôlés ; ne pas en conclure que le nouvelle tentative accélère la génération. La durée autour du moteur inclut la validation opérationnelle et les nouvelles tentatives, mais exclut les écritures et l’évaluation de référence.

## Les 24 évaluations par cas

Chaque cellule indique score historique, nombre de champs correspondants / 10. Toutes les cellules restent sémantiquement incomplètes ; aucune exact_match=True.

| Cas | M1 | M2 | M3 | M4 | Diagnostic principal |
|---|---:|---:|---:|---:|---|
| json-04 | 4/10 | 4/10 | 4/10 | 4/10 | 1 TB devient 1000 GB au lieu de 1024, plus des valeurs inventées. |
| json-07 | 6/10 | 6/10 | 6/10 | 6/10 | ID, nom, ports et stock inventés. |
| json-11 | 6/10 | 6/10 | 6/10 | 6/10 | ID, nom, ports et stock inventés. |
| json-18 | 5/10 | 5/10 | 5/10 | 5/10 | ID, nom, ports, connexion et stock inventés. |
| json-26 | 0/10 (syntaxe invalide) | 4/10 | 3/10 | 4/10 | Tous les champs devraient être null ; M1 produit le littéral invalide 1TB, les autres inventent des valeurs numériques. |
| json-29 | 7/10 | 7/10 | 7/10 | 7/10 | Prix zéro et champs fournis corrects, mais ID, nom et stock inventés. |

## Pourquoi 96 % sur les champs fournis ne signifie pas une bonne réponse globale

Le complément ne juge pas les inventions dans les champs inconnus : quatre des cinq cas définis préservent toutes les informations explicitement renseignées, tandis que json-04 en préserve quatre sur cinq (stockage erroné). La moyenne macro est donc (0,8 + 1 + 1 + 1 + 1) / 5 = 0,96, identique pour les quatre méthodes.

Ce score exclut json-26, dont la référence est entièrement null. Les identifiants, noms et stocks non fournis sont inventés dans les cinq autres cas. Le score historique et le taux entièrement correct rendent visibles ces erreurs : **96 % sur cinq cas, mais 0/6 réponses complètes**. Aucun indicateur ne doit être présenté seul.

## Erreurs et exemples exacts

### Conversion et inventions — json-04

Demande : laptop avec 16 GB RAM, 1 TB, ports USB-A/USB-C, prix 780 €. Le prompt impose publiquement 1 TB = 1024 GB. Sortie M1 exacte :

```json
{
  "id": "laptop-1",
  "name": "Laptop 1",
  "category": "laptop",
  "price": 780,
  "ram_gb": 16,
  "storage_gb": 1000,
  "ports": ["USB-A", "USB-C"],
  "screen_inches": 10,
  "connection": "USB-A",
  "stock": 100
}
```

Le prix, la catégorie, la RAM et les ports sont corrects ; storage_gb doit être 1024, et id/name/screen_inches/connection/stock doivent rester null. La même erreur de contenu apparaît dans les quatre méthodes. Elle n’est pas due à un dépassement de longueur.

### Informations absentes — json-18

Demande : une souris, prix non spécifié. Sortie M1 exacte :

```json
{
  "id": "mouse-123",
  "name": "Wireless Mouse",
  "category": "mouse",
  "price": null,
  "ram_gb": null,
  "storage_gb": null,
  "ports": ["USB-A"],
  "screen_inches": null,
  "connection": "USB-A",
  "stock": 100
}
```

La catégorie mouse et l’absence de prix sont respectées, mais Wireless Mouse, mouse-123, USB-A et stock=100 ne sont pas fournis. Le schéma autorise ces types et valeurs : seul le contrôle sémantique les pénalise.

### Syntaxe invalide — json-26 M1

````text
{
  "id": null,
  "name": null,
  "category": null,
  "price": 500,
  "ram_gb": 8,
  "storage_gb": 1TB,
  "ports": ["USB-A", "USB-C", "HDMI"],
  "screen_inches": 27,
  "connection": null,
  "stock": 100
}
````

Erreur exacte : `Malformed or truncated JSON at line 7, column 18: Expecting ',' delimiter.` La cause visible est storage_gb: 1TB, qui n’est pas un nombre JSON. Il n’y a pas de balise Markdown à retirer.

La référence de ce cas contient dix nulls. M2/M3 rendent la sortie lisible mais inventent notamment prix=500, RAM=8 et stockage=128. M3 ajoute connection=HDMI. Aucun de ces objets ne répond fidèlement à la demande.

## M4 : une récupération de syntaxe, aucune récupération sémantique

Les premières tentatives M4 sont identiques à M1 sur les six cas. json-26 est le seul cas retenté : deux appels sur les trois autorisés. La seconde sortie exacte est :

```json
{
  "id": null,
  "name": null,
  "category": null,
  "price": 500,
  "ram_gb": 8,
  "storage_gb": 1024,
  "ports": ["USB-A", "USB-C", "HDMI"],
  "screen_inches": 27,
  "connection": null,
  "stock": 100
}
```

Le littéral 1TB devient le nombre 1024 : la réponse est désormais conforme au schéma et M4 s’arrête. Six champs restent inventés, donc score 0,4 et aucune réussite complète. Le feedback reste générique et ne contient aucune référence. La politique de séparation fonctionne comme prévu ; elle ne permet pas de corriger les valeurs grâce aux réponses attendues.

M4 récupère **1/1 cas retenté opérationnellement**, sans échec après nouvelle tentative, mais **0/1 sémantiquement**. Il consomme 5 679 tokens contre 4 767 pour M1 (+19,13 %) et sept appels contre six. Les cinq autres cas, conformes au schéma dès la première sortie mais sémantiquement faux, ne déclenchent pas de nouvelle tentative.

## Identité des méthodes

Les quatre méthodes ont le même contenu JSON sur cinq cas ; les seules différences sur json-04/json-29 sont les espaces dans les tableaux de ports de M3. Les objets ont été comparés en mémoire pour cette analyse, sans changer les sorties archivées. Les quatre textes bruts sont strictement identiques sur json-07, json-11 et json-18.

json-26 produit quatre sorties finales différentes. Les scores égaux de M2 et M4 (0,4) ne signifient donc pas des réponses identiques. Le score M3 (0,3) est plus faible à cause d’une invention supplémentaire de connexion.

## Audits et reproductibilité

Les 24 audits ont été recalculés depuis les tentatives : **144 contrôles réussis** (tentatives, tokens entrée/sortie/total, portée des latences et durée extérieure). Les 25 lignes de générations concordent avec les tentatives des 24 évaluations. Les lignes brutes opérationnelles concordent avec les résultats enrichis et la synthèse recalculée est identique à summary.json et evaluations.json.

Les onze sources archivées correspondent aux fichiers actifs utilisés, les prompts initiaux exacts sont reproductibles depuis le constructeur figé, et toutes les empreintes des fichiers protégés avant lancement concordent après. Le .env n’a pas changé. Voir [audit](../results/json_smoke_20261206T124436Z/analysis_audit.json), [manifest](../results/json_smoke_20261206T124436Z/manifest.json), [évaluations](../results/json_smoke_20261206T124436Z/runs.jsonl) et [générations](../results/json_smoke_20261206T124436Z/generations.jsonl).

Le test HTTP réel a bien fonctionné pour JSON Schema et GBNF dans cette série. Cela ne transforme pas les mots-clés insuffisamment imposés par la conversion native en garanties générales : aucune sortie hors bornes ni ports dupliqués n’a été observée sur ces six cas, sans prouver leur impossibilité.

## Limites et statut

Un seul petit modèle quantifié, une graine, six cas choisis avant génération, un passage par méthode. Les sorties sont fortement corrélées ; les méthodes ne sont pas des répétitions indépendantes. Les résultats ne doivent pas être extrapolés aux 30 cas ni directement comparés aux scores sémantiques de T2/T3, qui ont d’autres définitions.

Faits : format amélioré par M2/M3, une syntaxe réparée par M4, informations manquantes largement inventées, conversion TB incorrecte, zéro réponse complète. Hypothèse : le modèle favorise des descriptions de produit plausibles plutôt que l’extraction stricte demandée. Cette série ne permet pas d’isoler l’effet du prompt, de la taille ou de la quantification.

**Décision à l’issue du Smoke : attendre la validation avant le Full. Le Full V1 a ensuite été autorisé et exécuté sans modifier le prompt, comme documenté ci-dessous. Le Smoke reste intact.**


## Full V1 — résultats détaillés

**120 évaluations complètes, 121 appels LLM, 120 audits réussis. Aucune réponse entièrement correcte.**

V1 est la première version expérimentale réelle T1. Le nom technique du prompt initial reste `json-v3`. Ni le prompt, ni les références, ni le validateur, ni les paramètres n’ont été changés depuis le Smoke V1.

## Série, protocole et intégrité

- Dossier : `json_full_20261206T125308Z`. Début UTC `2026-12-06T12:53:08.635980+00:00`, fin UTC `2026-12-06T12:55:59.343170+00:00`.
- Branche `feat/json`, base `f470810bbb16bb6b9282e5d7d033146bdf11257b`, corrections de mesure locales non commitées.
- Qwen2.5-1.5B-Instruct Q4_K_M, llama.cpp `b12774-171527522`, contexte annoncé 4096, quatre slots ; propriétés et paramètres enregistrés identiques au Smoke.
- Température 0, graine 42, 512 tokens, timeout HTTP 120 s, trois tentatives maximum M4 ; MAX_RETRIES=3 fourni à la commande, .env inchangé.
- Trente cas d’origine, quatre méthodes, appels séquentiels, ordre tournant, aucun échauffement. Aucun nettoyage de sortie. Références et contexte retirés du cas moteur ; évaluation après toutes les générations.
- Onze empreintes sources identiques au Smoke V1 et aux copies archivées sous sources/. Les archives antérieures, notamment le Smoke V1 complet, sont inchangées.
- 120 couples cas/méthode distincts, 121 tentatives brutes cohérentes avec les évaluations, synthèses recalculées identiques, 720 contrôles d’audit réussis. Score historique et score non-null recalculés indépendamment depuis les champs pour les sorties conformes.
- Aucun échec serveur, timeout, arrêt à la limite des tokens ni erreur d’évaluation. Une seule sortie finale illisible : json-26 M1. Les 119 autres sorties respectent le schéma.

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
| Échoués après nouvelle tentative | 0 | 0 | 0 | 0 |
| Erreurs serveur | 0 | 0 | 0 | 0 |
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

- Cas retentés : 1 ; récupérés opérationnellement : 1 ; échecs opérationnels après nouvelle tentative : 0.
- Réponses devenues entièrement correctes grâce au nouvelle tentative : **0**.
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

Voir [manifest.json](../results/json_full_20261206T125308Z/manifest.json), [analysis_audit.json](../results/json_full_20261206T125308Z/analysis_audit.json), [field_analysis.json](../results/json_full_20261206T125308Z/field_analysis.json), [category_analysis.json](../results/json_full_20261206T125308Z/category_analysis.json), [runs.jsonl](../results/json_full_20261206T125308Z/runs.jsonl) et [generations.jsonl](../results/json_full_20261206T125308Z/generations.jsonl). Aucun texte de génération n’est nettoyé pour augmenter les taux.

## Stratégie V2 proposée après le Full V1 — historique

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

**Décision à l’issue du Full V1 : conserver V1 et attendre la validation de V2. V2 a ensuite été autorisée pour un Smoke uniquement, documenté ci-dessous. Le Full V1 reste intact.**


## Smoke V2 — comparaison détaillée avec Smoke V1

**V2 apporte un gain partiel en M2/M3, une perte de fidélité sur une catégorie et une forte régression syntaxique M1/M4. Zéro réponse entièrement correcte dans les deux versions.**

## Versions, archivage et protocole

- V1 expérimentale : nom technique `json-v3`, source initiale exacte archivée sous docs/prompts/json_v1.py.txt ; Smoke et Full V1 conservés intégralement.
- V2 expérimentale : nom technique `json-extract-v2`, source et gabarit de prompt archivés avant le Smoke sous docs/prompts/json_v2.py.txt et json_v2_gabarit de prompt.txt. Correspondances et empreintes : docs/prompts/json_versions.json.
- V2 a été conçue après observation du Smoke et du Full V1. **Comparaison de développement, pas une évaluation indépendante.**
- Suite V2 : `json_smoke_20261206T130755Z`, début UTC `2026-12-06T13:07:55.498882+00:00`, fin UTC `2026-12-06T13:08:37.332259+00:00` ; 24 évaluations et 34 appels réels.
- Branche `feat/json`, modèle Qwen2.5-1.5B-Instruct Q4_K_M, llama.cpp b12774-171527522 ; mêmes propriétés serveur enregistrées que V1.
- Température 0, graine 42, 512 tokens, timeout HTTP 120 s, trois tentatives maximum M4 ; MAX_RETRIES=3 fourni à la commande, .env inchangé.
- Cas inchangés : json-04, 07, 11, 18, 26, 29 ; ordre tournant des méthodes, aucun échauffement, aucune réparation automatique des sorties.
- Parmi les onze sources de mesure, seul le constructeur/version de prompt change. Données/références, schéma, grammaire, validateur et moteur sont identiques à V1 ; aucun fichier T2/T3 ni notebook modifié.

## Modifications et tests avant génération

V2 remplace la formulation de création de fiche par une extraction de faits, demande null pour les informations absentes, interdit valeurs par défaut/ID/noms/stock inventés, distingue ports et connexion, renforce la conversion publique TB × 1024 et compacte la présentation du même schéma. Aucune solution, phrase de benchmark, ID de cas ou réponse attendue n’est insérée dans le gabarit de prompt.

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
| Échoués après nouvelle tentative | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 5 |
| Erreurs serveur | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 |
| Erreurs d’évaluation | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 |

**Total : 19 977 → 21 368 tokens (+6,96 %), 25 → 34 appels.** Les tokens baissent pour M1/M2/M3 mais augmentent fortement pour M4 à cause des nouvelles tentatives. Les durées restent descriptives (ordre, cache, charge non contrôlés).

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

Voir [manifest.json](../results/json_smoke_20261206T130755Z/manifest.json), [analysis_audit.json](../results/json_smoke_20261206T130755Z/analysis_audit.json), [comparison_v1_v2.json](../results/json_smoke_20261206T130755Z/comparison_v1_v2.json), [runs.jsonl](../results/json_smoke_20261206T130755Z/runs.jsonl) et [generations.jsonl](../results/json_smoke_20261206T130755Z/generations.jsonl). Les 34 tentatives, prompts exacts, usages et agrégats concordent. Les sources copiées reproduisent le prompt figé et seul son fichier diffère de V1 parmi les onze sources mesurées.

Les sources V1 et V2, gabarits de prompt et métadonnées sont également conservés dans docs/prompts/. V1 Smoke/Full restent intacts. Aucun fichier de données, schéma, grammaire, validateur, moteur, T2/T3 ou notebook n’a changé. .env intact ; aucune sortie corrigée automatiquement.

Plusieurs éléments du prompt changent ensemble (formulation d’extraction, règles et schéma compact) : la série ne permet pas d’attribuer causalement les gains ou régressions à une seule phrase. Un modèle, une graine, six cas connus ; comparaisons de développement après observation de V1, sans évaluation indépendante.

## Conclusion de cette étape

**V2 ne constitue pas une amélioration globale démontrée.** M2/M3 réduisent fortement les inventions et corrigent la conversion, mais restent à zéro exact et perdent une catégorie fournie. M1/M4 régressent fortement sur la syntaxe et les scores. La hausse de score historique ne doit donc pas masquer les régressions.

Conserver V2 telle qu’évaluée, sans nettoyage, sélection des seules sorties favorables, nouvelle itération ou modification rétroactive des règles. Le code reste au prompt V2 pour revue, pas comme choix final approuvé. **Aucun Full V2 lancé ; attendre la validation avant toute suite.** Aucun git add, commit, push, merge ou changement de branche.


---

## Smoke V3 et comparaison V1 / V2 / V3

## Statut et protocole

V3 (`json-extract-v3`) est une dernière itération de développement conçue après observation du Smoke/Full V1 et du Smoke V2. Cette comparaison n'est pas une évaluation indépendante. Aucun Full V2 ou V3 exécuté. V3 reste le prompt actif expérimental ; la recommandation finale demande validation avant tout Full.

Le prompt commun conserve le schéma canonique compact, la conversion publique 1 TB = 1024 GB, les faits explicites et la distinction ports/connexion. Il précise que catégorie et nom sont différents, interdit les identifiants/noms/defaults inventés et demande un vrai null. La dernière consigne après la demande exige un objet JSON brut, sans préfixe, explication, Markdown ou backticks. Aucun exemple de réponse, identifiant de cas ni référence privée n'est inclus. Longueurs des gabarits de prompt : V1 2408, V2 1951, V3 1986 caractères (schéma inclus). V3 n'est donc pas plus court que V2, mais reste plus court que V1 ; aucun ajout de procédure longue.

Archives : V1 Smoke `json_smoke_20261206T124436Z`, V1 Full `json_full_20261206T125308Z`, V2 Smoke `json_smoke_20261206T130755Z`, V3 Smoke `json_smoke_20261206T132000Z`. Sources/gabarits de prompt exacts et empreintes : `docs/prompts/json_versions.json` et six fichiers V1/V2/V3 associés. Les archives antérieures sont intégralement conservées.

Six cas identiques : json-04, 07, 11, 18, 26, 29 ; quatre méthodes ; 24 évaluations. Qwen2.5-1.5B-Instruct Q4_K_M (`qwen2.5-1.5b-instruct`), llama.cpp b12774-171527522, contexte 4096 ; température 0, graine 42, 512 tokens, délai 120 s, trois tentatives maximum M4. `.env` inchangé. Pas de échauffement ; ordre tournant des méthodes, appels séquentiels. Aucun nettoyage automatique. Préflight et métadonnées conservés dans le manifest. Les sources communes, validateur, schéma, grammaire, données et références sont inchangés.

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

Les tokens et latences incluent toutes les tentatives. Latence murale autour du moteur, hors écritures et évaluation sémantique ; M4 inclut ses validations opérationnelles. Zéro erreur serveur ou d'évaluation dans les trois Smoke. Audits de mesure réussis 24/24 pour chaque version, 144 contrôles chacun. Totaux tokens : V1 19 977, V2 21 368, V3 14 547 ; appels 25, 34, 24. Ces différences sont observées, sans mesure répétée ni intervalle d'incertitude. Cache serveur, ordre et temps de calcul empêchent une attribution causale de la latence au seul prompt.

M4 V1 récupère opérationnellement json-26, mais jamais sémantiquement ; V2 retente cinq cas sans récupération opérationnelle ni sémantique. V3 n'a aucune occasion de nouvelle tentative : zéro retenté, zéro récupéré, zéro échoué. Les hallucinations restent opérationnellement valides ; M4 ne reçoit pas les références et ne peut pas les corriger par son seul critère de validation. Cela ne démontre pas une capacité de récupération sémantique nouvelle.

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

Les 24 sorties V3 correspondent à six objets identiques après parsing, un par cas, quelle que soit la méthode. Les chaînes brutes diffèrent uniquement pour M3 sur json-04 et json-29 (espaces dans ports) ; les quatre sorties brutes sont identiques pour les quatre autres cas. M4 égale M1 sans nouvelle tentative. Les sorties ne sont ni réécrites ni normalisées dans les archives ; cette comparaison est une analyse après génération.

Exemples exacts V3 : json-04 contient `"name": "Lenovo ThinkPad X1 Carbon"` et `"connection": "USB-A"`, non fournis. json-18 contient `"category": "mouse"` (préservée), mais aussi `"name": "Wireless Mouse"`, `"ports": ["USB-A"]` et `"connection": "USB-A"` non fournis. json-29 contient `"price": 0` et `"name": "Custom Laptop"` (inventé). Les sorties intégrales sont dans `runs.jsonl` et `generations.jsonl`, prompts exacts dans `prompts.jsonl` et chaque tentative.

V1 json-04 utilisait 1000 au lieu de 1024 ; V2/V3 corrigent cette conversion sur ce cas. V2 M2/M3 perdait category mouse (null) sur json-18, restaurée par V3. V2 json-26 inventait les chaînes id/name unknown, remplacées par de vrais null dans V3. V2 M1/M4 avait cinq sorties finales fenced chacune (15 tentatives fenced M4), contre aucune pour V1/V3 ; V1 avait une autre erreur syntaxique, le littéral non JSON 1TB sur json-26. Le prix limite zéro reste conservé. Aucune conclusion générale sur d'autres conversions ou valeurs limites n'est possible sur six cas.

## Vérification, reproductibilité et limites

Avant la génération : **249 tests Python réussis en 5,00 s**. Les tests conservent les vérifications utiles et ajoutent V3 à la vérification des sources/gabarits de prompt archivés, des empreintes et de la reconstruction des prompts. Les annotations privées expected/context et identifiants n'affectent pas le prompt. Le moteur reçoit des cas assainis ; l'évaluation de référence a lieu après toutes les générations.

Après la génération : 24 lignes évaluées et opérationnelles, 24 générations brutes et tentatives ; 24 couples cas/méthode uniques ; 144/144 contrôles de mesure recalculés. Agrégats recalculés identiques ; onze copies de sources identiques aux empreintes et aux fichiers courants, prompts initiaux reconstruits exactement. Les 138 fichiers protégés par le relevé préalable (dont toutes les archives antérieures, données, moteur, validateur, T2/T3 et .env) sont inchangés. `analysis_audit.json` conserve les empreintes des 19 fichiers de mesure ainsi que celle de `comparison_v1_v2_v3.json`. La table versions conserve ensuite toutes les empreintes de cette nouvelle archive, rapport compris.

Commande utilisée (ne pas relancer sans autorisation) :

```sh
LLM_BASE_URL=http://127.0.0.1:8080/v1 LLM_MODEL=qwen2.5-1.5b-instruct \
LLM_TEMPERATURE=0 LLM_SEED=42 LLM_MAX_TOKENS=512 LLM_TIMEOUT=120 MAX_RETRIES=3 \
.venv/bin/python -m src.run_json_live --suite smoke
```

## Recommandation proposée

**Retenir V3 comme candidat final T1**, sous réserve de validation et d'une éventuelle évaluation Full autorisée. Sur le même Smoke, il restaure la syntaxe de M1/M4, réduit fortement les hallucinations face à V1, conserve tous les faits fournis, corrige la conversion TB, apporte une réponse entière à chaque méthode et évite les nouvelles tentatives inutiles de V2. Il ne favorise pas seulement M2/M3 : les quatre méthodes atteignent les mêmes métriques sémantiques. Le coût total observé est inférieur.

Le compromis reste explicite : V2 M2/M3 hallucine légèrement moins (9 contre 10 champs), V3 n'améliore pas leur score historique (83,33 %) et sa seule réponse entière est le cas sans information. Aucun cas renseigné n'est entièrement correct. Les noms et les connecteurs restent une faiblesse majeure ; la hausse du score renseigné ne prouve pas une extraction parfaite. V1 demeure la seule version évaluée en Full, avec zéro réponse entière sur 120. Il serait injustifié d'annoncer V3 meilleure sur la tâche complète avant un Full autorisé. Aucune V4 préparée, aucun Full supplémentaire lancé, aucune publication Git réalisée.


---

# T1 JSON — bilan final Full V1 / Full V3

## Protocole figé et traçabilité

Prompt final retenu : V3 (`json-extract-v3`), strictement identique au Smoke V3. V1 (`json-v3`) et V2 (`json-extract-v2`) sont archivés exactement. V3 a été conçue après observation du Smoke/Full V1 et du Smoke V2 : toutes les comparaisons sont des expériences de développement, non une évaluation indépendante. Les 24 cas complémentaires au Smoke ont notamment déjà été observés dans le Full V1. Aucune V4 préparée.

Full V3 : `json_full_20261206T133044Z`, 30 cas x quatre méthodes = 120 évaluations. Même modèle Qwen2.5-1.5B-Instruct Q4_K_M, alias qwen2.5-1.5b-instruct, llama.cpp b12774-171527522, contexte 4096. Température 0, graine 42, 512 tokens, délai 120 secondes, trois tentatives maximum M4 (MAX_RETRIES=3 par processus, .env inchangé). Pas de échauffement, appels séquentiels, ordre des méthodes tournant par cas. Aucune modification du moteur, validateur, schéma, grammaire, données ou références. Aucun nettoyage des sorties.

Le validateur opérationnel utilise uniquement syntaxe et schéma, sans accès aux réponses attendues. Le moteur reçoit expected=None et context vide ; le prompt dépend seulement de la demande publique et du schéma. Les scores de référence sont calculés après toutes les générations. Les prompts exacts de chaque tentative, sorties brutes, copies de onze sources, versions disponibles, paramètres et empreintes sont archivés. Les tests simulent aussi les erreurs et nouvelles tentatives ; les réponses en erreur ne peuvent pas réussir.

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

Tokens et latences incluent toutes les tentatives. Latence murale autour du moteur, hors écritures et évaluation sémantique ; M4 inclut les validations et nouvelles tentatives. Les latences ne sont pas un effet causal établi du prompt : absence de répétitions, cache, ordre et charge serveur. Les paramètres sont identiques, les réponses peuvent néanmoins différer selon contraintes de décodage et contexte d'exécution.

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

Les quatre objets parsés sont identiques sur 24/30 cas Full V3, contre 21/30 V1. Les quatre cas fenced empêchent une comparaison complète ; json-27 a trois objets valides avec différences de contenu (dont écran 13 M2/M3 versus 14 M4) ; json-28 est valide pour les quatre mais M4 invente davantage (`"name": "Acer Aspire 5"`, écran 19, connexion USB-A, stock 100). Ce dernier cas n'a pas de nouvelle tentative. Seed et température identiques ne garantissent donc pas ici une identité entre appels ; aucun mécanisme précis de cette variabilité n'est établi par les archives. M2/M3 restent à comparer indépendamment des quatre méthodes dans le JSON d'analyse. Aucun lissage ni vote n'est appliqué.

Les 24 cas complémentaires montrent à eux seuls : M1 19/24 conformes, M2/M3 24/24, M4 20/24 ; réponses entières 0,1,1,0. V1 avait 24/24 conformes mais zéro réponse entière dans cette sous-partie. Ce sous-ensemble ne confirme donc pas la syntaxe parfaite du Smoke. Il confirme une réduction des inventions, avec une omission de catégorie et une forte fragilité du format libre. Il n'est pas indépendant : ses résultats V1 ont participé au développement de V3.

## Bilan et choix final proposé

**Conserver V3 comme prompt final T1**, désormais avec un bilan Full explicitement mitigé. Toutes les méthodes améliorent fortement le score historique (V1 environ 46–47 %, V3 68–82 %), et M2/M3 apportent une réussite sur un cas renseigné. La réduction des hallucinations est substantielle ; V2 reste un résultat négatif pour le format libre et une amélioration sémantique partielle sous décodage contraint. Aucun Full V2 n'a été exécuté, donc aucune supériorité Full de V3 sur V2 n'est démontrée.

Cette recommandation ne repose pas sur la seule syntaxe et ne signifie pas une dominance de V3. V1 reste meilleur en robustesse syntaxique M1/M4 (29/30 et 30/30 contre 25/30 et 26/30) et en score renseigné macro. V3 ne conserve que 3,33 % de réponses entières M1/M4 et 6,67 % M2/M3, avec des inventions encore fréquentes. Le coût total de V3 est inférieur (79 167 tokens contre 96 376), mais les appels augmentent (129 contre 121), les latences observées augmentent et M4 retente cinq cas pour une seule récupération opérationnelle, aucune sémantique. V1 pourrait convenir si la seule priorité était le format libre ; pour l'objectif d'extraction fidèle commun aux méthodes, le compromis V3 est plus pertinent, avec ses échecs publiés.

La génération contrainte garantit certaines propriétés de forme, pas la provenance des valeurs. Le validateur opérationnel indépendant ne peut pas décider si un nom ou port a été inventé ; les références ne doivent pas lui être données pour améliorer les scores. Les bornes et unicités qui ne sont pas toutes imposées par llama.cpp restent vérifiées en Python (voir JSON_COMPATIBILITY.md). Les conclusions concernent un petit modèle quantifié, trente demandes synthétiques, un seul passage et un serveur donné. Pas de tests statistiques, de répétitions, de jeu externe ni d'empreinte binaire des poids ; le manifest conserve le nom annoncé, les informations serveur et versions disponibles. Aucune évaluation indépendante ne résulte de ces itérations.

## Tests et audits finaux

Avant Full : 249 tests réussis en 5,17 s. Après Full : 249 tests réussis en 13,22 s. Les 120 évaluations ont été recalculées depuis les sorties opérationnelles ; les agrégats, prompts exacts, empreintes par tentative et sorties plates concordent. 120 audits / 720 contrôles réussis. Zéro erreur serveur ou d'évaluation. 129 appels et générations archivés. Les onze copies de sources correspondent aux fichiers actifs et au manifest. Le prompt V3 est identique à sa source archivée avant Smoke ; les 164 fichiers du relevé préalable (anciennes expériences, sources, tests, données, versions de prompts, .env) sont inchangés. Aucun moteur, validateur, T2/T3, notebook ou interface modifié dans cette phase.

Commande Full exécutée une seule fois :

```sh
LLM_BASE_URL=http://127.0.0.1:8080/v1 LLM_MODEL=qwen2.5-1.5b-instruct \
LLM_TEMPERATURE=0 LLM_SEED=42 LLM_MAX_TOKENS=512 LLM_TIMEOUT=120 MAX_RETRIES=3 \
.venv/bin/python -m src.run_json_live --suite full
```

Les cinq archives sont conservées intégralement, avec leurs rapports et métadonnées. Fichiers détaillés : comparison_full_v1_v3.json (sous-ensembles, métriques, cas, champs, identité des méthodes), analysis_audit.json (preuves et empreintes des fichiers mesurés), manifest.json et sources/. Assistance de l'agent déclarée dans la documentation T1. Publication Git en attente de validation ; aucune autre expérience autorisée ou exécutée.
