# T1 JSON — Smoke V1 réel

**24 évaluations terminées, 25 appels LLM, 24 audits réussis. Aucune réponse entièrement correcte.**

V1 désigne ici la première expérience réelle T1. Le nom interne du prompt reste `json-v3`, inchangé depuis la préparation ; aucune génération V2/V3 T1 n’est impliquée par ce nom.

## Série et protocole

- Dossier : `json_smoke_20261206T124436Z` ; début UTC `2026-12-06T12:44:36.866482+00:00`, fin UTC `2026-12-06T12:45:11.977198+00:00`.
- Branche `feat/json`, base `f470810bbb16bb6b9282e5d7d033146bdf11257b`, corrections de mesure locales non commitées ; sources exactes dans `sources/` et empreintes dans `manifest.json`.
- Modèle annoncé Qwen2.5-1.5B-Instruct Q4_K_M, llama.cpp `b12774-171527522`, contexte annoncé 4096, quatre slots.
- Température 0, seed 42, 512 tokens, timeout HTTP 120 s, trois tentatives maximum pour M4. MAX_RETRIES=3 fourni à la commande ; .env inchangé.
- Aucun warm-up ; appels séquentiels, ordre des méthodes tournant par cas. Aucun nettoyage de sortie. Références et contexte retirés des cas moteur ; évaluation après la dernière génération.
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
| Échoués après retry | 0 | 0 | 0 | 0 |
| Erreurs backend | 0 | 0 | 0 | 0 |
| Erreurs d’évaluation | 0 | 0 | 0 | 0 |

**Total : 19 977 tokens**, dont 17 743 en entrée et 2 234 en sortie ; **25 appels**. Les 23 sorties finales lisibles respectent le schéma. L’unique rejet syntaxique est json-26 M1. Aucun HTTP error, timeout ou arrêt à la limite des tokens enregistré ; maximum observé de 98 tokens de sortie par appel.

Les durées sont descriptives : M4 a une moyenne légèrement inférieure à M1 malgré un appel de plus. L’ordre, le cache et la charge ne sont pas contrôlés ; ne pas en conclure que le retry accélère la génération. La durée autour du moteur inclut la validation opérationnelle et les retries, mais exclut les écritures et l’évaluation de référence.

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

M4 récupère **1/1 cas retenté opérationnellement**, sans échec après retry, mais **0/1 sémantiquement**. Il consomme 5 679 tokens contre 4 767 pour M1 (+19,13 %) et sept appels contre six. Les cinq autres cas, conformes au schéma dès la première sortie mais sémantiquement faux, ne déclenchent pas de retry.

## Identité des méthodes

Les quatre méthodes ont le même contenu JSON sur cinq cas ; les seules différences sur json-04/json-29 sont les espaces dans les tableaux de ports de M3. Les objets ont été comparés en mémoire pour cette analyse, sans changer les sorties archivées. Les quatre textes bruts sont strictement identiques sur json-07, json-11 et json-18.

json-26 produit quatre sorties finales différentes. Les scores égaux de M2 et M4 (0,4) ne signifient donc pas des réponses identiques. Le score M3 (0,3) est plus faible à cause d’une invention supplémentaire de connexion.

## Audits et reproductibilité

Les 24 audits ont été recalculés depuis les tentatives : **144 contrôles réussis** (tentatives, tokens entrée/sortie/total, portée des latences et durée extérieure). Les 25 lignes de générations concordent avec les tentatives des 24 évaluations. Les lignes brutes opérationnelles concordent avec les résultats enrichis et la synthèse recalculée est identique à summary.json et evaluations.json.

Les onze sources archivées correspondent aux fichiers actifs utilisés, les prompts initiaux exacts sont reproductibles depuis le constructeur figé, et toutes les empreintes des fichiers protégés avant lancement concordent après. Le .env n’a pas changé. Voir [analysis_audit.json](analysis_audit.json), [manifest.json](manifest.json), [runs.jsonl](runs.jsonl) et [generations.jsonl](generations.jsonl).

Le test HTTP réel a bien fonctionné pour JSON Schema et GBNF dans cette série. Cela ne transforme pas les mots-clés insuffisamment imposés par la conversion native en garanties générales : aucune sortie hors bornes ni ports dupliqués n’a été observée sur ces six cas, sans prouver leur impossibilité.

## Limites et statut

Un seul petit modèle quantifié, une graine, six cas choisis avant génération, un passage par méthode. Les sorties sont fortement corrélées ; les méthodes ne sont pas des répétitions indépendantes. Les résultats ne doivent pas être extrapolés aux 30 cas ni directement comparés aux scores sémantiques de T2/T3, qui ont d’autres définitions.

Faits : format amélioré par M2/M3, une syntaxe réparée par M4, informations manquantes largement inventées, conversion TB incorrecte, zéro réponse complète. Hypothèse : le modèle favorise des descriptions de produit plausibles plutôt que l’extraction stricte demandée. Cette série ne permet pas d’isoler l’effet du prompt, de la taille ou de la quantification.

**Smoke V1 conservé intégralement. Aucun changement de prompt, aucune nouvelle série, aucun Full et aucune publication Git. Attendre la validation avant la suite.**
