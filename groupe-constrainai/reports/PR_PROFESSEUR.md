# Proposition locale pour la PR professeur #4

**Titre proposé :** G1 — ConstrainAI : comparaison reproductible de quatre méthodes de génération contrainte sur JSON, DSL et Z3

Proposition uniquement : [la PR #4](https://github.com/jsboigeEPF/2026-MSMIN5IN43-Search-Symbolic-Min2/pull/4) reste en brouillon sur GitHub ; ce document n’y a pas été publié. Les cases ci-dessous décrivent le dossier local vérifié. Elles devront être réévaluées sur le diff effectivement publié. La case des slides reste volontairement vide.

---

## Groupe et sujet

- **Dossier :** `groupe-constrainai`
- **Sujet :** G1 — ConstrainAI, génération structurée et validation indépendante sous contraintes.
- **Membres :** @Yousra-ai-dotcom, @adamazouzi, @aya-aitelcadi.
- **Issue(s) d’accompagnement éventuelle(s) :** aucune issue additionnelle déclarée ici. PR internes intégrées : T2 #1, T3 #2, T1 #3 dans le fork du groupe.

## Résumé

ConstrainAI compare M1 génération par prompt simple, M2 sorties structurées, M3 décodage guidé par grammaire et M4 post-validation/nouvelles tentatives sur trois tâches : extraction JSON, mini-DSL de recherche et configuration vérifiée par Z3. Le MVP réunit moteur partagé, client llama.cpp, validateurs indépendants, 90 demandes synthétiques, analyse reproductible et cinq pages Streamlit  avec consultation hors ligne.

Les 15 expériences contiennent 936 évaluations. La comparaison finale épingle **T1 Full V3, T2 Full V3, T3 Full V1**, soit 360 évaluations, dont 344 principales et 16 particulières. Syntaxe valide M1/M2/M3/M4 : T1 **25/30, 30/30, 30/30, 26/30** ; T2 **28/28, 21/28, 28/28, 28/28** ; T3 **17/28, 28/28, 28/28, 13/28**. Réussite sémantique stricte : T1 **1/30, 2/30, 2/30, 1/30** ; T2 **23/28, 19/28, 23/28, 23/28** ; T3 **6/28, 8/28, 8/28, 6/28**. Les coûts finaux couvrent tous les cas exécutés : **417 appels et 301 431 tokens**.

La génération contrainte améliore surtout la forme et ne garantit ni fidélité ni contraintes métier. Les scores sémantiques des trois tâches ne sont pas moyennés. Les comparaisons de prompts sont du développement après observation, pas une évaluation indépendante. V2 T3 est négative ; V3 T3 améliore certaines configurations mais échoue sur les refus ; M4 ne récupère aucun cas T3. Les limites de cache/latence, de provenance du premier Smoke T2 et d’absence d’empreinte historique des poids sont conservées dans les rapports.


**Contributions et organisation du travail :**

- @adamazouzi : développement initial de T1 JSON, schéma, prompts, grammaire, validateur et benchmark.
- @Yousra-ai-dotcom : conception de l'architecture commune, moteur M1–M4, développement de T2 DSL, corrections et campagnes T1, vérification de la finalisation T3, intégration des trois tâches, benchmark global, notebook et interface Streamlit.
- @aya-aitelcadi : développement initial de T3 Z3, formalisation des contraintes, grammaire, validateur, cas expérimentaux et tests.

Le travail collaboratif est traçable à travers les branches individuelles, les commits progressifs et les trois Pull Requests internes intégrées au projet.

**Assistance IA :** ChatGPT et Codex ont été utilisés par @Yousra-ai-dotcom, Codex par @adamazouzi et Claude par @aya-aitelcadi, comme outils d'assistance au développement, à la résolution de problèmes techniques, aux tests et à la documentation.

Les membres du groupe ont participé aux choix techniques, à la définition du protocole expérimental, à l'exécution des expériences, à l'interprétation des résultats et à la validation du projet. Les résultats présentés reposent sur des exécutions réelles et sont conservés dans les archives expérimentales.

Les contributions individuelles, les décisions techniques et les preuves expérimentales sont documentées dans le README et les rapports du projet.


## Vérifications

- [x] Cette PR ne modifie qu’un dossier de groupe et aucun travail d’un autre groupe — à reconfirmer sur le diff publié.
- [x] Le dossier n’est présent qu’une fois dans le dépôt.
- [x] Le README explique installation, exécution, tests, résultats, limites et contributions.
- [ ] Le code, le notebook ou la démonstration et les slides sont présents — code, notebook et démonstration disponibles ; **slides finales non créées**.
- [x] Les tests ont été exécutés et leur commande est documentée ; voir le rapport local de finalisation pour le résultat exact.
- [x] Le diff ne contient ni `.env`, ni clé, token, mot de passe, cookie ou donnée confidentielle selon les contrôles exécutés.
- [x] Aucun environnement virtuel, `node_modules`, poids de modèle ou artefact lourd n’est ajouté.
- [x] Les licences des modèles, données, bibliothèques et médias sont documentées et respectées dans ce périmètre ; aucune redistribution de dépendances ou de poids.
- [x] La branche a été synchronisée sans supprimer ou remplacer le contenu du dépôt amont — base amont vérifiée ; contrôle à renouveler avant soumission définitive.
- [ ] Les éventuels blocages ont été signalés avant la dernière semaine — l’antériorité d’un signalement n’est pas attestée par ce contrôle. À compléter humainement si applicable.

## Démonstration

Depuis le dossier `groupe-constrainai/`, avec Python 3.10 installé :

```sh
python3.10 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
python -m src.benchmark --history
python -m streamlit run src/app.py --server.address 127.0.0.1 --server.port 8501
```

Parcours : Vue d’ensemble → Expérimentations → Analyse comparative → Méthodologie. Inspecter une réponse T1, l’enveloppe brute M2 T2 et une configuration/refus T3. Les tentatives et références restent distinctes ; aucun score global artificiel n’est affiché. La page Démonstration interactive est disponible si le serveur conforme au guide d’installation est prêt.

**Plan B :** garder le serveur LLM arrêté et utiliser les archives locales, le notebook exécuté et les 15 figures. Cette consultation est un résultat archivé explicitement identifié, pas une génération en direct. Elle ne requiert aucun appel LLM ni Internet après installation. Les paramètres et instructions de serveur sont dans `docs/INSTALLATION.md` ; ne pas relancer les expériences pour une simple démonstration.

Avant sortie du brouillon : joindre les slides, confirmer les modalités et horaires de dépôt/soutenance, relire les changements, renouveler le contrôle de synchronisation puis publier seulement après validation du groupe.
