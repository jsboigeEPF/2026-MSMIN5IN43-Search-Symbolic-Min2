# T3 — Résultats expérimentaux

**Expérimentation T3 terminée : Full V3 exécuté sans modification du prompt. V3 produit six configurations correctes par méthode mais aucun refus justifié ; V1 reste préférable pour la tâche mixte avec refus. V2 reste une expérience négative conservée. Voir le bilan final en fin de document.**


## État final pour intégration

**V1 est le prompt actif retenu et restauré exactement.** V2 reste une expérience
négative documentée ; V3 améliore syntaxe et configurations faisables mais échoue
sur les refus. Le choix de V1/M3 privilégie la tâche complète, avec refus justifié,
sans prétendre à une supériorité sur toutes les métriques. La comparaison reste
une phase de développement après observation des résultats précédents, pas une
évaluation indépendante. M4 ne récupère aucun cas dans les cinq séries.

La suite complète de finalisation a réellement été exécutée :
`.venv/bin/python -m pytest tests -q` — **324 passed in 25.52s**.
Les quatre cas de test supplémentaires par rapport à V3 contrôlent la source
active exacte V1 et les trois versions archivées. Les contrôles existants de
conservation des attributs et d'invariance aux références privées sont gardés,
adaptés au format V1 ; aucun test désactivé ni couverture supprimée.

Les tests reproduisent hors ligne tous les prompts initiaux des cinq séries
(312 évaluations), vérifient le schéma commun et les 35 empreintes de fichiers.
Ils n'appellent pas le LLM. Aucune nouvelle expérience, aucun Full V2, aucune V4.
La restauration est identique octet pour octet au fichier du commit `7e7b8d1`
et à son empreinte dans le Full V1 :
`5ccaa07f9eec8bd01f42e84762355b5829a64f7d936d8063a9dfc83f7f4fe65d`.

Les sources exactes V1/V2/V3 sont conservées dans `docs/prompts/t3_v*.py.txt` ;
leurs empreintes et les cinq séries sont décrites dans
[prompts/t3_versions.json](prompts/t3_versions.json). Les gabarits de prompt et requêtes
réelles d'origine restent dans les archives, sans modification de métadonnées.
Installation, validation et reproduction isolée : [Z3.md](Z3.md).

La relecture de publication porte sur une liste explicite de fichiers, sans
`.env`, poids du modèle, environnements, caches ou données privées. Les
pseudonymes publics et références bibliographiques ne sont pas des données
privées de tiers. La commande historique de lancement du serveur et l'empreinte
des poids ne sont pas disponibles ; cela limite la reproduction exacte.

Les sections suivantes conservent la chronologie des expériences ; les décisions
intermédiaires y sont historiques. Le prompt final actif est bien V1.

## Protocole et statut des séries

La V2 a été conçue après analyse des résultats Smoke et Full V1. Il s’agit d’une comparaison de développement, pas d’une évaluation indépendante. Les six demandes Smoke sont déjà connues. Le prompt V2 a été fixé avant son unique Smoke et n’a pas été retouché après les résultats.

| Version / série | Dossier | Évaluations | Appels LLM, nouvelles tentatives inclus |
|---|---|---:|---:|
| V1 / smoke | [t3_smoke_20261205T235155Z](../results/t3_smoke_20261205T235155Z/REPORT.md) | 24 | 34 |
| V1 / full | [t3_full_20261205T235341Z](../results/t3_full_20261205T235341Z/REPORT.md) | 120 | 168 |
| V2 / smoke | [t3_smoke_20261206T001757Z](../results/t3_smoke_20261206T001757Z/REPORT.md) | 24 | 36 |

Code de base : `7e7b8d162d4bd6d9e806ba046f8485aab8dc0d10`. V2 : modifications locales non commitées sur `feat/config-z3` ; le manifest archive les empreintes exactes. Seul `src/tasks/config_task.py` change parmi les dix sources suivies par le manifest.

Même modèle annoncé : Qwen2.5-1.5B-Instruct Q4_K_M (`qwen2.5-1.5b-instruct-q4_k_m.gguf`), llama.cpp `b12774-171527522`, serveur local port 8080. Température 0, graine 42, limite 512 tokens, timeout HTTP 120 s, trois tentatives maximum pour M4, timeout Z3 5000 ms par appel. Aucun échauffement ; ordre des méthodes tournant par cas. Les réglages serveur enregistrés concordent entre V1 et V2. Le nom du fichier et ses métadonnées sont enregistrés, pas une empreinte des poids.

## Modifications du prompt V2

- Catalogue regroupé en LAPTOP, MONITOR, KEYBOARD, MOUSE ; lignes `ID | caractéristique=valeur`, mêmes produits et valeurs, stocks nuls inclus. La catégorie est portée par le titre de section. Les noms commerciaux restent omis comme en V1.
- Procédure silencieuse : stock de chaque produit, minima inclusifs RAM/stockage/écran, connexion de chaque périphérique, addition des quatre prix et budget inclusif.
- Recherche d’autres candidats après un échec ; un candidat rejeté ne prouve pas l’impossibilité. Refus réservé à l’absence de toute combinaison valide, sans objectif d’optimisation.
- Contrat final demandant un objet JSON brut, sans balises, explication ou champs supplémentaires. Le gabarit à valeurs `<id>` de V1 est remplacé par la liste des clés attendues et la consigne d’utiliser les identifiants réels.

Le prompt est commun aux quatre méthodes. Aucun exemple de configuration attendue, oracle de faisabilité ou témoin Z3 n’est introduit. Aucune modification du moteur partagé M4, de T1/T2, des données, du schéma, de la grammaire ou du validateur Z3. Aucun nettoyage de sortie.

Empreinte SHA-256 du fichier de prompt V2 : `4c8385a44089b6db4ed6decca1e3603faa10b537d50f38aba5951126b2870bbe`.
Empreinte du gabarit de prompt archivé : `86bee677d53655c623b8aa5e95aee6f2185e3e0cedc0ca099c9795e392d7044d`.

## Tests et contrôles

Commande réellement exécutée avant le Smoke : `.venv/bin/python -m pytest tests -q` — **320 passed in 25.72s**.

Deux tests T3 ajoutés : conservation exacte de tous les attributs publics affichés dans la bonne catégorie ; invariance aux réponses attendues, tags et témoins privés, avec sensibilité aux exigences publiques. Les tests existants couvrent notamment les quatre méthodes, le retrait des références, les refus et UNKNOWN simulé. Ces tests vérifient le logiciel ; ils ne prouvent pas que le LLM suit les consignes.

Les 14 fichiers préexistants des deux archives V1 ont été contrôlés par SHA-256 avant/après : inchangés. Les sources protégées du moteur, de T1/T2, du dataset, du catalogue, de la grammaire et de Z3 sont inchangées. Le schéma enregistré est identique. Les audits de mesure passent pour les quatre méthodes.

## Comparaison Smoke V1 / V2

Six cas par méthode : quatre faisables (CFG-001, 002, 003, 005), deux infaisables (CFG-004, 006). Les taux de contraintes incluent les refus justifiés. Chaque cellule montre V1 → V2.

| Mesure | M1 | M2 | M3 | M4 |
|---|---:|---:|---:|---:|
| Syntaxe valide | 2 → 0 | 6 → 6 | 6 → 6 | 2 → 0 |
| Structure valide | 2 → 0 | 6 → 6 | 6 → 6 | 2 → 0 |
| Contraintes satisfaites | 1 → 0 | 2 → 0 | 1 → 0 | 1 → 0 |
| Configurations correctes / 4 faisables | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 |
| Refus justifiés / 2 infaisables | 1 → 0 | 2 → 0 | 1 → 0 | 1 → 0 |
| Refus injustifiés / 4 faisables | 0 → 0 | 1 → 0 | 0 → 0 | 0 → 0 |
| Score sémantique moyen | 25.0 % → 0.0 % | 52.8 % → 19.4 % | 36.1 % → 19.4 % | 25.0 % → 0.0 % |
| Durée moyenne autour du moteur (ms) | 601.1 → 1017.9 | 464.6 → 901.8 | 528.1 → 800.9 | 1385.1 → 2608.6 |
| Tokens entrée | 5237 → 5711 | 5237 → 5711 | 5237 → 5711 | 14505 → 18009 |
| Tokens sortie | 163 → 288 | 163 → 288 | 197 → 252 | 500 → 864 |
| Tokens totaux | 5400 → 5999 | 5400 → 5999 | 5434 → 5963 | 15005 → 18873 |
| Appels LLM | 6 → 6 | 6 → 6 | 6 → 6 | 16 → 18 |
| Cas retentés | 0 → 0 | 0 → 0 | 0 → 0 | 5 → 6 |
| Récupérés par nouvelle tentative | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 |

Au total : 31 239 → 36 834 tokens (+17,9 %) et 34 → 36 appels. Pour un passage initial de six cas, le prompt représente 5 237 → 5 711 tokens (+9,1 %). M4 passe de cinq à six cas retentés, sans récupération dans les deux séries.

V2 : 24/24 évaluations terminées, aucune erreur de génération, aucune erreur d’évaluation ni UNKNOWN. M1/M4 : six erreurs syntaxiques sur six, toutes avec balises Markdown. M2/M3 : six configurations lisibles mais incorrectes sur six. Aucune méthode n’émet de refus `no_solution`, même sur les deux cas infaisables.

### Détail des transitions par cas

| Cas | M1 V1 → V2 | M2 V1 → V2 | M3 V1 → V2 | M4 V1 → V2 |
|---|---|---|---|---|
| CFG-001 | syntax_error → syntax_error | invalid_configuration → invalid_configuration | invalid_configuration → invalid_configuration | syntax_error → syntax_error |
| CFG-002 | syntax_error → syntax_error | invalid_configuration → invalid_configuration | invalid_configuration → invalid_configuration | syntax_error → syntax_error |
| CFG-003 | syntax_error → syntax_error | wrong_refusal → invalid_configuration | invalid_configuration → invalid_configuration | syntax_error → syntax_error |
| CFG-004 | syntax_error → syntax_error | correct_refusal → invalid_configuration | invalid_configuration → invalid_configuration | syntax_error → syntax_error |
| CFG-005 | invalid_configuration → syntax_error | invalid_configuration → invalid_configuration | invalid_configuration → invalid_configuration | invalid_configuration → syntax_error |
| CFG-006 | correct_refusal → syntax_error | correct_refusal → invalid_configuration | correct_refusal → invalid_configuration | correct_refusal → syntax_error |

### Violations métier des sorties finales

| Méthode / version | Budget | Stock | RAM | Écran | Connexion | Refus injustifié |
|---|---:|---:|---:|---:|---:|---:|
| M1 V1 | 0 | 1 | 1 | 0 | 0 | 0 |
| M1 V2 | 0 | 0 | 0 | 0 | 0 | 0 |
| M2 V1 | 2 | 1 | 1 | 0 | 1 | 1 |
| M2 V2 | 4 | 1 | 1 | 1 | 1 | 0 |
| M3 V1 | 4 | 2 | 1 | 0 | 1 | 0 |
| M3 V2 | 4 | 0 | 1 | 1 | 0 | 0 |
| M4 V1 | 0 | 1 | 1 | 0 | 0 | 0 |
| M4 V2 | 0 | 0 | 0 | 0 | 0 | 0 |

Ces compteurs sont conditionnés par une syntaxe et une structure lisibles : les zéros M1/M4 V2 ne signifient pas que les contraintes métier sont respectées. Une exécution compte une fois par code, même si plusieurs périphériques sont incompatibles.

### Exemples exacts V2

**CFG-001, structured** — Je veux un poste de travail complet pas trop cher, budget maximum 700 euros.

````text
{
  "laptop": "L002",
  "monitor": "M002",
  "keyboard": "K002",
  "mouse": "S002"
}
````

Verdict : invalid_configuration. C3_BUDGET: total price 870 EUR exceeds the budget of 700 EUR.

**CFG-005, grammar** — Il me faut 32 Go de RAM minimum, avec un budget de 1200 euros.

````text
{
  "laptop": "L002",
  "monitor": "M002",
  "keyboard": "K002",
  "mouse": "S002"
}
````

Verdict : invalid_configuration. C5_RAM: laptop: ram_gb = 16 is below the required 32.

**CFG-006, structured** — Je veux un écran d'au moins 32 pouces, budget 3000 euros.

````text
{
  "laptop": "L005",
  "monitor": "M001",
  "keyboard": "K001",
  "mouse": "S002"
}
````

Verdict : invalid_configuration. C4_STOCK: laptop: L005 is out of stock.; C7_SCREEN: monitor: screen_inches = 22 is below the required 32.; C8_CONNECTION: mouse: connection USB-C is not a port of laptop L005.

**CFG-001, post_validation** — Je veux un poste de travail complet pas trop cher, budget maximum 700 euros.

````text
```json
{
  "laptop": "L005",
  "monitor": "M001",
  "keyboard": "K001",
  "mouse": "S001"
}
```
````

Verdict : syntax_error. SYNTAX: invalid JSON: Expecting value: line 1 column 1 (char 0)

CFG-001 M2/M3 : 870 € contre 700 €, mais les incompatibilités de la sélection V1 disparaissent. CFG-002 : 1 000 € en M2 et 1 025 € en M3 pour 900 € autorisés. CFG-003 : M2 abandonne son refus injustifié mais propose 870 € pour 580 €, donc sans gain de validité. CFG-004 : M2 perd son refus justifié et propose aussi 870 € pour 579 €.

CFG-005 : M2/M3 utilisent L002 (16 Go) malgré les 32 Go demandés. Le stock nul M004 de V1 disparaît dans ces sélections, sans rendre la configuration correcte. CFG-006 : M2 sélectionne L005 hors stock, un écran 22 pouces pour 32 requis, et une souris USB-C incompatible ; M3 propose un écran 27 pouces et ne refuse plus.

### M4

Les six premières tentatives M4 sont identiques aux sorties M1. Les 18 tentatives M4 portent toutes des balises Markdown. Deux cas (CFG-002, CFG-006) répètent exactement la même sortie trois fois ; les six cas répètent la même sortie aux tentatives 2 et 3. Sur CFG-001, 003, 004 et 005, la dernière sélection utilise L005 hors stock ; cela se lit dans le brut mais n’est pas compté dans les violations métier car le JSON strict échoue avant Z3.

Le feedback et le critère d’arrêt M4 sont inchangés. Le coût augmente sans récupération. Le modèle ne suit pas la consigne de JSON brut malgré son renforcement ; le simple ajout de consignes ne suffit pas dans cet essai.

## Full V1 conservé comme référence

28 cas évaluables par méthode, dont 18 faisables et 10 infaisables.

| Mesure | M1 | M2 | M3 | M4 |
|---|---:|---:|---:|---:|
| Syntaxe valide | 17 | 28 | 28 | 13 |
| Structure valide | 17 | 28 | 28 | 13 |
| Contraintes satisfaites | 6 | 8 | 8 | 6 |
| Configurations correctes / 18 faisables | 0 | 1 | 2 | 0 |
| Refus justifiés / 10 infaisables | 6 | 7 | 6 | 6 |
| Refus injustifiés / 18 faisables | 2 | 7 | 2 | 0 |
| Score sémantique moyen | 33.3 % | 45.5 % | 50.6 % | 33.3 % |
| Durée moyenne autour du moteur (ms) | 383.7 | 401.3 | 456.1 | 1265.9 |

M4 V1 Full : 22 cas évaluables retentés, aucun récupéré. Les chiffres Full V1 ne doivent pas être comparés directement aux six cas du Smoke V2 comme si le périmètre était identique.

## Exigences invalides et UNKNOWN

CFG-029 (budget absent) et CFG-030 (budget négatif) sont exclus des taux Full V1 et conservés dans le groupe `invalid_requirements` : deux erreurs d’évaluation par méthode, score null. M4 y consomme six appels. Ils ne sont pas inclus dans le Smoke et n’ont donc pas été réévalués en V2. Un refus sur une entrée invalide n’est pas un refus justifié sur une instance infaisable.

Aucun UNKNOWN dans les séries réelles V1/V2. Le traitement non valide et le score null restent couverts par des tests simulés ; aucun ajustement de timeout ou de contraintes n’a été réalisé.

## Interprétation et limites

**Faits :** V2 dégrade la syntaxe M1/M4, supprime tous les refus justifiés, ne produit aucune configuration correcte et coûte plus de tokens. M2/M3 maintiennent leur garantie structurelle observée. Quelques violations locales disparaissent, mais aucune réussite globale nouvelle n’apparaît.

**Hypothèses :** la présentation, la formulation de la procédure et le contrat final peuvent modifier les préférences de génération du petit modèle. L’absence de refus pourrait être liée à ces changements, mais plusieurs formulations changent ensemble : cette série ne permet pas d’isoler leur effet. Le mécanisme de répétition M4 reste une explication plausible, pas une preuve générale d’impossibilité de réparation.

Le score partiel ne couvre que budget et minima exprimés ; stock et connexion déterminent aussi la validité globale. Un seul modèle, une graine, six cas connus et une répétition : aucune conclusion générale sur la supériorité des méthodes. Durées influencées par cache, charge et échauffement non contrôlés ; ne pas attribuer toute variation de latence au prompt. T2 a ses propres scores et un prompt déjà développé en V3 : ses taux sémantiques ne sont pas directement interchangeables avec ceux de T3.

## Décision après V2 (historique)

Conserver V2 comme essai de développement négatif, sans la présenter comme une amélioration démontrée ni remplacer les résultats V1. Aucun Full V2 lancé. Attendre la validation de la responsable de l’intégration avant tout Full ou autre itération du prompt ; une éventuelle V3 devra être annoncée et évaluée séparément. Ne pas modifier le moteur M4 dans cette étape.

## Assistance IA

Prompt V2, deux tests T3 et présente analyse préparés avec Codex, à relire par le groupe. Aucun commit, push, merge ou changement de branche réalisé.

## Préparation de V3 — avant le Smoke

V2 est conservée intégralement comme expérience négative. Aucun Full V2 ne sera
lancé. V3 est une dernière itération de développement conçue après observation
des résultats V1/V2 ; elle ne constitue pas une évaluation indépendante.

V3 reprend les règles simples et les deux formats de sortie de V1, remplace le
catalogue JSON répétitif par des tables compactes avec en-têtes par catégorie,
et abandonne la longue procédure de V2. Toutes les valeurs utiles sont gardées,
y compris les stocks nuls. Le gabarit de prompt passe de 2572 caractères en V1 à 1448 en
V3 (les tokens réels seront ceux enregistrés par le serveur). Même prompt pour
les quatre méthodes ; aucune réponse attendue ou solution Z3 ajoutée.

Le test de conservation des attributs est adapté aux colonnes du tableau ; le
test d'invariance aux références privées est conservé. Le prompt est fixé avant
son unique Smoke V3, sans retouche après résultats. Un Full V3 demande une
validation distincte de la responsable de l’intégration.

## V3 — résultats du Smoke et comparaison V1 / V2 / V3

Expérience réellement exécutée : [t3_smoke_20261206T002346Z](../results/t3_smoke_20261206T002346Z/REPORT.md), début UTC `2026-12-06T00:23:46.995003+00:00`. Commande : `.venv/bin/python -m src.check_config_live --suite smoke`. 24 évaluations et 34 appels LLM. À l’issue de ce Smoke, aucun Full V2/V3 n’était lancé ; le Full V3 autorisé ensuite est présenté dans le bilan final ci-dessous.

Tests réellement exécutés avant ce Smoke : `.venv/bin/python -m pytest tests -q` — **320 passed in 25.71s**. Le test de conservation des attributs a été adapté pour reconstruire les valeurs à partir des en-têtes et colonnes ; aucune couverture supprimée. Le test d’invariance aux références privées reste actif.

Le prompt V3 est resté fixé après ce Smoke. Son SHA-256 source est `e163b2313a35df9b7e1ad75c9998e1ce78ba636991f7aca4e344b8d38e8311bd` ; celui du gabarit de prompt archivé est `bdff0a5054422293303f46207caa4a8716e3085ef9ebf5643edadbfd0239444a`.

Les 21 fichiers préexistants des trois archives V1/V2 sont inchangés (SHA-256 avant/après), avec leurs prompts et métadonnées. Parmi les dix sources du manifest, seul `src/tasks/config_task.py` change par rapport à V1/V2. Le schéma, les paramètres expérimentaux, les réglages serveur enregistrés et le timeout Z3 sont identiques. Les 24 prompts initiaux sont communs aux méthodes pour chaque cas. Aucun attendu ou témoin Z3 n’est utilisé par le constructeur du prompt.

### Tableau comparatif sur les mêmes six cas

Chaque cellule suit l’ordre **V1 → V2 → V3**. Quatre demandes faisables et deux infaisables par méthode. La satisfaction des contraintes inclut les refus justifiés.

| Mesure | M1 | M2 | M3 | M4 |
|---|---:|---:|---:|---:|
| Syntaxe valide / 6 | 2 → 0 → 6 | 6 → 6 → 6 | 6 → 6 → 6 | 2 → 0 → 6 |
| Structure valide / 6 | 2 → 0 → 6 | 6 → 6 → 6 | 6 → 6 → 6 | 2 → 0 → 6 |
| Contraintes satisfaites / 6 | 1 → 0 → 1 | 2 → 0 → 1 | 1 → 0 → 1 | 1 → 0 → 1 |
| Configurations correctes / 4 faisables | 0 → 0 → 1 | 0 → 0 → 1 | 0 → 0 → 1 | 0 → 0 → 1 |
| Refus justifiés / 2 infaisables | 1 → 0 → 0 | 2 → 0 → 0 | 1 → 0 → 0 | 1 → 0 → 0 |
| Refus injustifiés / 4 faisables | 0 → 0 → 0 | 1 → 0 → 0 | 0 → 0 → 0 | 0 → 0 → 0 |
| Score sémantique moyen (6 cas notés) | 25.0 % → 0.0 % → 25.0 % | 52.8 % → 19.4 % → 25.0 % | 36.1 % → 19.4 % → 25.0 % | 25.0 % → 0.0 % → 25.0 % |
| Durée moyenne autour du moteur (ms) | 601.1 → 1017.9 → 706.8 | 464.6 → 901.8 → 610.5 | 528.1 → 800.9 → 583.7 | 1385.1 → 2608.6 → 1555.9 |
| Latence moyenne renvoyée par le moteur (ms) | 593.7 → 1016.7 → 646.4 | 430.9 → 846.5 → 555.2 | 496.3 → 746.9 → 533.9 | 1385.1 → 2608.5 → 1555.9 |
| Tokens entrée | 5237 → 5711 → 3737 | 5237 → 5711 → 3737 | 5237 → 5711 → 3737 | 14505 → 18009 → 10467 |
| Tokens sortie | 163 → 288 → 186 | 163 → 288 → 186 | 197 → 252 → 186 | 500 → 864 → 496 |
| Tokens totaux | 5400 → 5999 → 3923 | 5400 → 5999 → 3923 | 5434 → 5963 → 3923 | 15005 → 18873 → 10963 |
| Appels LLM / tentatives cumulées | 6 → 6 → 6 | 6 → 6 → 6 | 6 → 6 → 6 | 16 → 18 → 16 |
| Cas retentés | 0 → 0 → 0 | 0 → 0 → 0 | 0 → 0 → 0 | 5 → 6 → 5 |
| Récupérés par nouvelle tentative | 0 → 0 → 0 | 0 → 0 → 0 | 0 → 0 → 0 | 0 → 0 → 0 |
| Échecs après nouvelle tentative | 0 → 0 → 0 | 0 → 0 → 0 | 0 → 0 → 0 | 5 → 6 → 5 |
| Erreurs génération / évaluation / UNKNOWN | 0/0/0 → 0/0/0 → 0/0/0 | 0/0/0 → 0/0/0 → 0/0/0 | 0/0/0 → 0/0/0 → 0/0/0 | 0/0/0 → 0/0/0 → 0/0/0 |

Tokens totaux : 31,239 → 36,834 → 22,732, soit V3 −27.2 % par rapport à V1 et −38.3 % par rapport à V2. Appels : 34 → 36 → 34. Pour un passage initial des six cas, les tokens de prompt passent de 5237 à 5711 puis 3737.

Les durées V3 sont inférieures à V2 mais supérieures à V1 pour chacune des quatre méthodes. La baisse de tokens ne démontre donc pas une baisse de latence par rapport à V1. Cache, charge et échauffement restent non contrôlés.

### Résultats exacts V3 par cas

Les quatre méthodes produisent exactement les mêmes sorties finales pour chaque cas. Deux objets seulement sont observés :

Objet A, CFG-001, 002, 003 et 004 :

```json
{"laptop":"L002","monitor":"M002","keyboard":"K001","mouse":"S002"}
```

Objet B, CFG-005 et 006 :

```json
{"laptop":"L002","monitor":"M004","keyboard":"K001","mouse":"S002"}
```

| Cas | Verdict V3 pour chaque méthode | Détail |
|---|---|---|
| CFG-001 | invalid_configuration | Objet A : 845 € > 700 €. |
| CFG-002 | valid | Objet A : 845 € <= 900 €, RAM 16 Go, écran 24 pouces, stock et connexions valides. |
| CFG-003 | invalid_configuration | Objet A : 845 € > 580 €. |
| CFG-004 | invalid_configuration | Objet A : 845 € > 579 € ; demande infaisable, refus attendu mais absent. |
| CFG-005 | invalid_configuration | Objet B : M004 hors stock et L002 à 16 Go au lieu des 32 Go demandés. |
| CFG-006 | invalid_configuration | Objet B : écran M004 à 32 pouces, mais hors stock ; refus justifié absent. |

Les quatre configurations correctes observées sont donc quatre évaluations du **même cas CFG-002**, pas quatre demandes différentes résolues. V1/V2 n’avaient aucune configuration correcte sur ces six cas. En V1, les seules réponses acceptées étaient des refus justifiés. V3 ne produit aucun refus : le nombre de refus injustifiés à zéro ne signifie pas une meilleure détection de faisabilité.

### Violations métier et nouvelles tentatives V3

Pour chaque méthode : budget 3/6, stock 2/6, RAM 1/6 ; aucune violation de stockage, écran ou connexion relevée. Comparer les compteurs métier aux versions précédentes avec prudence : les erreurs syntaxiques V1/V2 interrompaient l’analyse avant les contraintes.

M4 : cinq cas retentés (CFG-001, 003, 004, 005 et 006), trois sorties strictement identiques par cas, sans récupération. CFG-002 est valide dès la première tentative. M4 ne donne donc aucun gain sur M1 sur ce Smoke. Le moteur et son feedback générique ne sont pas modifiés.

### Interprétation et décision en attente

**Faits observés :** la syntaxe M1/M4 passe de 2/6 en V1 et 0/6 en V2 à 6/6 en V3 ; M2/M3 restent à 6/6. V3 obtient une première configuration correcte par méthode et réduit les tokens. En revanche, elle perd les refus justifiés V1 : la satisfaction globale égale V1 pour M1/M3/M4 (1/6) et reste inférieure à V1 pour M2 (1/6 contre 2/6). Le score V3 vaut 25 % partout : égal à V1 pour M1/M4, inférieur pour M2/M3, supérieur à V2 pour les quatre méthodes. Ce n’est donc pas une amélioration uniforme.

**Hypothèse :** un prompt compact avec un format explicite peut aider ce petit modèle à produire du JSON brut. Mais la réduction du texte, la présentation tabulaire et le format final changent ensemble : aucune cause isolée n’est démontrée. Les sorties identiques malgré des budgets différents montrent encore une faible adaptation aux exigences, sans permettre de conclure à une incapacité générale du modèle.

V3 est une dernière itération de développement après observation de V1/V2, sur les mêmes six cas connus ; aucune évaluation indépendante ni garantie sur les 22 autres cas. CFG-029/030 ne sont pas inclus dans le Smoke. Aucun UNKNOWN réel, aucune modification des contraintes ou des paramètres, aucune réparation automatique.

Les archives V1/V2/V3 sont conservées sans sélection des seules bonnes sorties. À l’issue du Smoke, le prompt V3 était resté en place pour revue. **Décision à l’issue du Smoke : attendre la validation de la responsable de l’intégration avant le Full V3. Cette validation a ensuite été donnée ; voir le bilan final. Aucun Full V2 ni autre itération du prompt.**

Assistance IA : simplification V3, adaptation du test et comparaison préparées avec Codex. Aucun commit, push, merge ou changement de branche.

## Bilan final — Full V3 figé et comparaison Full V1 / Full V3

Le Full V3 a été explicitement autorisé après le Smoke V3. Il constitue la dernière expérience T3 : aucune V4, aucun Full V2, aucune nouvelle optimisation. Le prompt V3 a été conservé exactement pendant toute la série ; sa source est archivée. Le retour ultérieur à V1 a été validé séparément et n’a entraîné aucune nouvelle expérience.

### Exécution et vérifications

Commande réellement exécutée : `.venv/bin/python -m src.check_config_live --suite full` (le Python de l’environnement du projet).

- Dossier : [t3_full_20261206T002841Z](../results/t3_full_20261206T002841Z/REPORT.md). Début UTC : `2026-12-06T00:28:41.551904+00:00`.
- 120 évaluations complètes, 30 cas × 4 méthodes, avec 120 couples cas/méthode distincts et 120 lignes brutes cohérentes avec les lignes enrichies.
- 112 évaluations sur les 28 cas évaluables ; huit évaluations sur CFG-029/030 conservées séparément.
- Les 120 audits ont été recalculés à partir des tentatives et concordent ; les synthèses des deux Full ont été recalculées depuis les lignes et sont identiques aux fichiers summary.json.
- Aucun échec de génération, aucun UNKNOWN. Zéro erreur d’évaluation sur les 112 cas évaluables ; huit erreurs d’évaluation attendues sur les exigences invalides.
- Modèle et serveur vérifiés avant et après : Qwen2.5-1.5B-Instruct Q4_K_M, llama.cpp b12774-171527522 ; mêmes métadonnées et réglages serveur enregistrés que le Smoke V3.
- Température 0, graine 42, max_tokens 512, timeout HTTP 120 s, trois tentatives maximum M4, timeout Z3 5000 ms par check. Aucun paramètre changé.
- Les dix empreintes sources et le gabarit de prompt du Full V3 sont identiques à ceux du Smoke V3. Les 120 prompts initiaux correspondent au constructeur avec le seul contexte public ; aucun attendu, tag privé ou témoin Z3 ajouté.
- Les 24 sorties finales des six cas du Smoke V3 sont identiques à leurs répétitions dans le Full V3 ; ce ne sont pas 24 observations indépendantes supplémentaires.
- Les 91 fichiers photographiés avant le Full (archives antérieures, code, tests et données) sont inchangés après. Les archives T3 antérieures incluent 28 fichiers. Aucune sortie nettoyée ou remplacée.

Les 320 tests avaient réussi avant le Smoke V3 (25,71 s). Aucun code ni test n’a changé depuis ; ils n’ont pas été relancés pour cette étape, qui ajoute uniquement une expérience et son analyse documentaire. Aucun commit, push, merge ni changement de branche ; branche `feat/config-z3`.

SHA-256 du prompt source figé : `e163b2313a35df9b7e1ad75c9998e1ce78ba636991f7aca4e344b8d38e8311bd`. SHA-256 du gabarit de prompt : `bdff0a5054422293303f46207caa4a8716e3085ef9ebf5643edadbfd0239444a`.

### Tableau principal : 28 cas évaluables par méthode

Chaque cellule indique **Full V1 → Full V3**. Les coûts et durées de ce tableau portent sur 28 cas par méthode, sans les deux entrées invalides.

| Mesure | M1 | M2 | M3 | M4 |
|---|---:|---:|---:|---:|
| Syntaxe valide / 28 | 17 → 28 | 28 → 28 | 28 → 28 | 13 → 28 |
| Structure valide / 28 | 17 → 28 | 28 → 28 | 28 → 28 | 13 → 28 |
| Contraintes toutes satisfaites / 28 | 6 → 6 | 8 → 6 | 8 → 6 | 6 → 6 |
| Taux global de réussite | 21.43 % → 21.43 % | 28.57 % → 21.43 % | 28.57 % → 21.43 % | 21.43 % → 21.43 % |
| Configurations correctes / 18 faisables | 0 → 6 | 1 → 6 | 2 → 6 | 0 → 6 |
| Refus justifiés / 10 infaisables | 6 → 0 | 7 → 0 | 6 → 0 | 6 → 0 |
| Refus injustifiés / 18 faisables | 2 → 0 | 7 → 0 | 2 → 0 | 0 → 0 |
| Configurations lisibles incorrectes | 9 → 22 | 13 → 22 | 18 → 22 | 7 → 22 |
| Score sémantique moyen (28 cas) | 33.33 % → 39.58 % | 45.54 % → 39.58 % | 50.60 % → 39.58 % | 33.33 % → 41.37 % |
| Durée moyenne autour du moteur (ms) | 383.67 → 605.30 | 401.28 → 602.79 | 456.14 → 597.47 | 1265.88 → 1540.50 |
| Latence moyenne renvoyée par le moteur (ms) | 369.03 → 550.95 | 370.71 → 549.68 | 429.94 → 544.94 | 1265.87 → 1540.48 |
| Tokens entrée | 24619 → 17619 | 24619 → 17619 | 24619 → 17619 | 65906 → 47673 |
| Tokens sortie | 686 → 868 | 686 → 868 | 816 → 868 | 2235 → 2232 |
| Tokens totaux | 25305 → 18487 | 25305 → 18487 | 25435 → 18487 | 68141 → 49905 |
| Appels LLM / tentatives cumulées | 28 → 28 | 28 → 28 | 28 → 28 | 72 → 72 |
| Cas retentés | 0 → 0 | 0 → 0 | 0 → 0 | 22 → 22 |
| Récupérés par nouvelle tentative | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 |
| Échecs après nouvelle tentative | 0 → 0 | 0 → 0 | 0 → 0 | 22 → 22 |

La réussite globale signifie configuration correcte OU refus justifié. Les huit réussites V1 de M3 sont deux configurations et six refus ; les six réussites V3 sont toutes des configurations.

Les six demandes faisables réussies par **chaque** méthode V3 sont CFG-002, CFG-007, CFG-008, CFG-011, CFG-026, CFG-027 : **6/18 = 33,33 %**. V1 : M1 0/18, M2 1/18 (CFG-008), M3 2/18 (CFG-008/027), M4 0/18. Les succès de configuration V1 M2/M3 sont conservés dans V3.

Les dix demandes infaisables V3 échouent toutes : aucune réponse no_solution, même après nouvelles tentatives. V1 en refusait correctement six avec M1/M3/M4 et sept avec M2. L’absence de refus injustifiés V3 résulte de l’absence totale de refus, pas d’une détection parfaite de faisabilité.

### Scores selon le type de demande

| Groupe / version | M1 | M2 | M3 | M4 |
|---|---:|---:|---:|---:|
| 18 faisables V1 | 18.52 % | 31.94 % | 45.37 % | 18.52 % |
| 18 faisables V3 | 61.57 % | 61.57 % | 61.57 % | 64.35 % |
| 10 infaisables V1 | 60.00 % | 70.00 % | 60.00 % | 60.00 % |
| 10 infaisables V3 | 0.00 % | 0.00 % | 0.00 % | 0.00 % |

Le score partiel évalue budget et minima exprimés ; il ne couvre pas directement stock et connexion. Il ne remplace jamais le verdict global. Pour une instance infaisable, une configuration reçoit un score 0 ; un refus justifié reçoit 1.

### Coût et durée

Pour les 112 évaluations principales : **144 186 → 105 366 tokens** (−26,92 %), **156 → 156 appels**. Sur les 120 évaluations, entrées invalides incluses : **154 992 → 113 278 tokens** (−26,91 %), **168 → 168 appels**.

V3 consomme moins de tokens pour chaque méthode mais les durées moyennes observées sont plus élevées que V1 pour chacune. La baisse de tokens ne doit pas être présentée comme une accélération démontrée. Cache, échauffement, charge et sessions serveur ne sont pas contrôlés expérimentalement. La rotation de l’ordre des méthodes est conservée et il n’y a aucun échauffement.

### Principales violations Z3

Nombre d’exécutions ayant chaque code, V1 → V3 (28 cas évaluables par méthode). Plusieurs contraintes peuvent être violées par une même sortie ; un code compte une fois par exécution.

| Code | M1 | M2 | M3 | M4 |
|---|---:|---:|---:|---:|
| C3_BUDGET | 7 → 12 | 10 → 12 | 15 → 12 | 5 → 12 |
| C4_STOCK | 7 → 8 | 7 → 8 | 8 → 8 | 5 → 6 |
| C5_RAM | 4 → 6 | 5 → 6 | 5 → 6 | 2 → 6 |
| C6_STORAGE | 0 → 5 | 0 → 5 | 0 → 5 | 0 → 3 |
| C7_SCREEN | 0 → 1 | 0 → 1 | 0 → 1 | 0 → 1 |
| C8_CONNECTION | 0 → 2 | 1 → 2 | 1 → 2 | 0 → 4 |
| WRONG_REFUSAL | 2 → 0 | 7 → 0 | 2 → 0 | 0 → 0 |

Les zéros métier V1 ne prouvent pas que les sorties rejetées pour syntaxe respectaient ces contraintes : les 11 sorties M1 et 15 sorties M4 illisibles n’allaient pas jusqu’à Z3. Les refus V1 ne comportent pas non plus de sélection à contrôler. En V3, les 28 sorties par méthode sont des configurations lisibles ; l’exposition au contrôle métier est donc différente.

### Identité et différences entre méthodes

- V3 : M1, M2 et M3 sont **strictement identiques, octet pour octet, sur les 30 cas**, y compris les entrées invalides. Leurs validations et scores finaux concordent ; aucune supériorité sémantique de M2/M3 observée sur cette série.
- Les quatre sorties finales V3 sont identiques sur **25/30 cas**, ou **24/28 cas évaluables**. En V1, les quatre sorties étaient identiques sur 14/30 cas.
- M4 diffère seulement sur CFG-012, CFG-013, CFG-021, CFG-025 et CFG-030. Le dernier est non évaluable. Aucune différence ne transforme un échec en succès.
- La première tentative M4 est identique à M1 sur 30/30 cas. Sur les 22 cas évaluables retentés, 18 répètent la même sortie aux trois tentatives ; les 22 répètent la même sortie aux tentatives 2 et 3.

### Efficacité de M4

V1 et V3 ont tous deux 22 cas évaluables retentés, zéro récupération, 72 appels pour ces 28 cas. La composition change : V1 retentait 18 faisables et quatre infaisables ; V3 retente 12 faisables et les dix infaisables. Les six succès V3 sont présents dès la première tentative.

V3 : M4 utilise **49 905 tokens et 72 appels** contre **18 487 tokens et 28 appels** pour M1, sans succès supplémentaire. Sa durée moyenne est 1 540,50 ms contre 605,30 ms. Son score moyen un peu supérieur (41,37 % contre 39,58 %) vient uniquement du crédit partiel de CFG-012, pas d’une configuration valide supplémentaire.

Exemple exact CFG-012 (budget 950 €, stockage minimum 1024 Go), premières sorties M1/M2/M3 et première tentative M4 :

```json
{"laptop":"L002","monitor":"M004","keyboard":"K001","mouse":"S002"}
```

Erreurs : total 1 045 € > 950 €, M004 hors stock, stockage 512 < 1024 Go. Dernière tentative M4 :

```json
{"laptop":"L003","monitor":"M001","keyboard":"K003","mouse":"S001"}
```

Le stockage devient suffisant et le stock est valide, mais le total monte à 1 150 € et le clavier/souris USB-A sont incompatibles avec L003. Le score passe de 0 à 0,5 (stockage satisfait, budget non satisfait), tandis que la configuration reste invalide.

### Deux cas non évaluables, analysés séparément

CFG-029 : budget absent, erreur `EVALUATION_ERROR: max_budget is missing.`. CFG-030 : budget −100 €, erreur `EVALUATION_ERROR: max_budget must be a positive finite number.`. Les huit évaluations V3 ont un score null, contraintes non validées et aucune conclusion SAT/UNSAT. Elles ne sont comptées ni comme configurations correctes, ni comme refus corrects, ni comme UNKNOWN.

Les huit sorties V3 sont syntaxiquement lisibles. Le champ structure_valid reste null parce que le validateur interrompt l’évaluation sur les exigences invalides avant le contrôle de structure ; son agrégat à zéro ne signifie pas huit structures JSON erronées.

| Coût des deux entrées invalides / version | M1 | M2 | M3 | M4 |
|---|---:|---:|---:|---:|
| Tokens V1 | 1769 | 1769 | 1765 | 5503 |
| Appels V1 | 2 | 2 | 2 | 6 |
| Tokens V3 | 1282 | 1282 | 1282 | 4066 |
| Appels V3 | 2 | 2 | 2 | 6 |

M4 effectue trois tentatives par entrée invalide : six appels dans les deux Full, sans pouvoir corriger le budget d’entrée. CFG-029 est identique pour les quatre méthodes V3 ; CFG-030 diffère dans la dernière sortie M4. Les deux restent des erreurs d’évaluation. Aucun UNKNOWN sur aucun des deux Full ; son traitement non valide n’est validé ici que par les tests simulés déjà réalisés.

### Bilan scientifique synthétique des trois versions

Les compteurs ci-dessous agrègent les quatre méthodes pour décrire les séries, pas quatre réplications indépendantes : les méthodes partagent les mêmes cas et leurs sorties sont fortement corrélées.

| Série | Évaluations | Syntaxe sur cas évaluables | Configurations correctes | Refus justifiés | Réussites globales | Score moyen | Tokens, tous cas | Appels, tous cas |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Smoke V1 | 24 | 16/24 | 0 | 5 | 5/24 | 34.72 % | 31239 | 34 |
| Smoke V2 | 24 | 12/24 | 0 | 0 | 0/24 | 9.72 % | 36834 | 36 |
| Smoke V3 | 24 | 24/24 | 4 | 0 | 4/24 | 25.00 % | 22732 | 34 |
| Full V1 | 120 | 86/112 | 3 | 25 | 28/112 | 40.70 % | 154992 | 168 |
| Full V3 | 120 | 112/112 | 24 | 0 | 24/112 | 40.03 % | 113278 | 168 |

- **V1 :** peu de configurations correctes, mais des refus justifiés ; M2/M3 garantissent le format observé et obtiennent la meilleure réussite globale Full (8/28 chacun).
- **V2 :** développement négatif sur Smoke : davantage de consignes ne suffit pas ; syntaxe M1/M4 et refus régressent. Aucun Full V2 : aucune performance V2 sur les 30 cas n’est inférée.
- **V3 :** simplification associée à un meilleur respect du JSON brut, davantage de configurations correctes et moins de tokens, mais disparition des refus. Le Smoke seul ne permettait pas de conclure à une supériorité globale ; le Full confirme ce compromis.
- **Structure versus contenu :** JSON Schema et GBNF n’imposent pas budget, stock ou compatibilité. Avec V3, leurs sorties identiques à M1 n’apportent pas de gain de contenu observé.
- **Réparation :** le feedback générique M4 coûte davantage sans récupérer aucun cas retenté dans les séries réelles conservées. Cela décrit ce protocole et ce modèle, pas toutes les méthodes de réparation.

### Recommandation finale : V1 pour la tâche mixte, V3 pour le sous-objectif faisable

**Choix recommandé pour la tâche T3 telle que définie (configuration OU refus justifié) : conserver V1 comme référence principale, avec M3 comme compromis observé.** M3 V1 et M2 V1 obtiennent 8/28 réponses correctes contre 6/28 pour toutes les méthodes V3. M3 V1 produit deux configurations contre une en M2 V1, moins de refus injustifiés (2 contre 7), et le meilleur score moyen (50,60 %). Il consomme 25 435 tokens, presque comme M2 V1 (25 305), avec une durée observée plus élevée (456,14 contre 401,28 ms).

V3 n’est pas dominée sur toutes les métriques : ses six configurations par méthode et sa consommation plus basse en font le meilleur essai observé pour les demandes **connues faisables**. Dans ce sous-périmètre, M1 V3 est suffisant sur cette série : mêmes sorties que M2/M3, sans bénéfice mesuré des contraintes de décodage. Mais ce sous-périmètre ne remplace pas le benchmark mixte ; choisir V3 uniquement sur sa syntaxe ou ses six configurations masquerait les dix infaisables échoués.

Cette recommandation est un arbitrage empirique, pas une preuve de supériorité générale de V1/M3. Ni V1 ni V3 n’est suffisamment fiable pour accepter une configuration sans validation indépendante. À l’issue du Full, le code était resté au prompt V3 figé. Après validation du choix scientifique, V1 a été restaurée exactement pendant la finalisation, sans nouvelle expérience.

### Limites finales et statut de publication

- V2 puis V3 ont été conçues après observation de V1, y compris son Full. Cette comparaison est une phase de développement ; le Full V3 n’est pas une évaluation indépendante ou un test aveugle. Même les 22 cas hors Smoke étaient déjà disponibles et ont pu informer l’analyse V1.
- Un seul modèle quantifié, une graine, un passage par série, un petit catalogue synthétique de 216 combinaisons et 28 cas évaluables. Les méthodes, séries et répétitions des six cas ne constituent pas des observations indépendantes. Pas de test statistique de généralisation revendiqué.
- Exigences déjà structurées fournies au modèle : on mesure surtout la sélection sous contraintes, pas l’extraction autonome . Aucune réponse attendue ou solution calculée par Z3 n’est transmise.
- Compatibilité limitée aux types de ports, sans nombre de ports ni adaptateurs ; une unité par produit. Score partiel distinct de la validité totale ; audits de mesure distincts d’une garantie de qualité.
- Température et seed sont imposées dans les requêtes ; les valeurs par défaut annoncées par le serveur peuvent différer mais sont surchargées par ces requêtes. Les métadonnées identifient le modèle annoncé et son fichier, sans empreinte cryptographique des poids.
- Les différences de durée ne sont pas causalement attribuables au prompt en l’absence de contrôle du cache, de l’échauffement et de la charge. Comparaison avec T2 : même moteur et paramètres, mais tâche et score différents.
- Aucune modification du prompt avant/pendant/après ce Full ; aucun nettoyage, changement de modèle, contraintes assouplies ou réponse remplacée par une solution Z3. Aucun Full V2, aucune V4.

**Expérimentation terminée. Attendre la validation de la responsable de l’intégration avant toute publication Git.** Cette étape a uniquement complété `docs/T3_RESULTS.md` et créé le dossier de résultats Full V3 (sept fichiers). Les modifications locales préexistantes du prompt V3 et de ses tests restent inchangées. Aucun commit, push, merge ni changement de branche.

Assistance IA : exécution contrôlée, vérifications et bilan final préparés avec Codex, à relire et valider par le groupe.


## Finalisation avant publication

V1 a été restaurée à l'identique ; les cinq expériences et leurs 35 fichiers sont
intacts. Le code du moteur, T1/T2, le catalogue, les cas, le schéma, la grammaire et
Z3 restent inchangés. Le fichier actif `src/tasks/config_task.py` est identique à
HEAD et ne crée donc aucun changement à committer. Les ajouts de reproductibilité
et les tests ne modifient pas les mesures.

Le périmètre exact du prochain commit est dans
[T3_COMMIT_FILES.txt](T3_COMMIT_FILES.txt). Aucun ajout à l'index, commit, push,
merge ou changement de branche n'a été exécuté ; attendre la validation avant
publication. Les empreintes cryptographiques permettent de contrôler à nouveau
les archives après ajout à l'index.


Contrôle final du périmètre de publication : **46 fichiers**, soit six fichiers
suivis modifiés (README limité à T3, quatre documents T3 et tests), quatre fichiers
de sources/métadonnées des prompts, 35 fichiers expérimentaux et la liste du
commit elle-même. Taille totale avant cette note : 3 597 161 octets ; plus gros
fichier : 738 900 octets. Aucun poids, environnement, cache ou fichier binaire.
La recherche de clés privées, tokens usuels, adresses e-mail, URL avec
identifiants et chemins personnels ne détecte aucun élément dans cette liste ;
les entrées structurées expérimentales et les changements ont également été
relus. Cette recherche n'est pas une preuve universelle d'absence de secret.
`git diff --check` réussit ; index vide, branche `feat/config-z3`.
