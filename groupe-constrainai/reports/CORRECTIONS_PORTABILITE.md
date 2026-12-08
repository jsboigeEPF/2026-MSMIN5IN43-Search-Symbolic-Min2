# Corrections de portabilité après retour du professeur

## Périmètre et état initial

7 décembre 2026. Branche de correction : `fix/constrainai-cross-platform`, créée depuis la base `fa65dedba903bc000a347a5889ac794faf4b449b`. La PR professeur nº 4 a été fusionnée. Les corrections techniques ont été publiées sur le fork dans le commit `fdbc19a`, puis vérifiées sous macOS et Windows. Toutes les modifications restent limitées à `groupe-constrainai/`.

Les empreintes de tous les fichiers suivis du groupe ont été relevées avant modification dans un répertoire temporaire extérieur au projet. Les archives, inventaires, prompts, données, références, grammaires, validateurs et métriques sont protégés ; les vérifications sont réalisées sur leurs véritables contenus.

## Diagnostic précis et correction

### Chemins d’inventaire

Dans `src/analysis/archives.py`, `load_experiment` construisait les noms avec `str(p.relative_to(folder))`. Exemple : `sources/src/llm.py` sur POSIX devenait `sources\src\llm.py` sous Windows. Les clés des inventaires figés étaient toutes POSIX. `_equal` refusait donc à juste titre deux dictionnaires aux clés différentes, avant même la comparaison de leurs empreintes.

La correction utilise `p.relative_to(folder).as_posix()`. Le dictionnaire comparé strictement est ensuite réutilisé, trié, dans `verification.file_sha256` ; les mêmes fichiers et SHA-256 restent contrôlés. Il n’y a ni normalisation du contenu, ni liste de fichiers ignorés, ni régénération des inventaires. Les régressions vérifient explicitement le refus des fichiers manquants, supplémentaires et modifiés pour les deux styles de chemins.

### `KeyError: 'benchmark_task'`

Erreur reproduite séparément avec AppTest avant correction :

1. La simulation Windows provoque l’`ArchiveError` dans `history()`.
2. `src/ui/pages/benchmark.py:render` appelle ce chargeur **avant** de créer `st.selectbox(..., key='benchmark_task')`.
3. `src/app.py:main` intercepte l’erreur et affiche le message d’intégrité ; aucun sélecteur n’est créé.
4. Les tests qui recherchent ensuite `app.selectbox(key='benchmark_task')` obtiennent un `KeyError`.

Il ne s’agit pas d’une clé de données ou de métadonnée manquante dans les archives. Le chemin de cascade est confirmé ; faute de trace complète des 49 incidents Windows du professeur, on ne prétend pas attribuer chacun d’eux à cette cause. Aucun défaut indépendant du sélecteur n’a été reproduit. Les tests vérifient maintenant le message d’erreur avant toute recherche de widget et testent aussi sa création et les trois sélections après correction. Aucune valeur par défaut arbitraire, aucun masquage d’archive invalide.

### Autres risques de portabilité traités

- UTF-8 explicite pour CSS Streamlit, cas de l’interface, exports JSON/JSONL et SVG ; même correction d’entrée/sortie dans le runner DSL actif et dans les lectures de preuves des tests et outils de grammaire. Le CP1252 peut sinon altérer les accents ou provoquer une erreur de décodage/encodage. Aucun prompt ni logique d’évaluation n’est modifié.
- `.gitattributes` dans le groupe : conversion de fins de ligne désactivée sur `results/**`, `data/**` et `docs/prompts/**` ; sources `src/**` en LF. Cela évite qu’un clone Windows avec `core.autocrlf=true` change les octets hachés. Aucun fichier existant n’est renormalisé. Un test utilise `git check-attr` en lecture seule avec ce réglage.
- Les autres lectures héritées des ressources DSL concernent des fichiers ASCII (grammaires et catalogue) : elles ne nécessitent pas de modifier un validateur figé pour fonctionner avec CP1252. Les données, schémas et contraintes restent inchangés.
- Commandes Python/PowerShell documentées sans exiger d’activation de l’environnement ni d’assouplissement de la politique du système. Les commandes Bash historiques restent identifiées. Les répertoires temporaires ne sont pas soumis.

## Tests et plateformes

| Vérification réellement exécutée | Résultat |
|---|---|
| Suite avant correction sur macOS, Python 3.10.13 | 519 réussis, 14 avertissements, 51,57 s |
| 40 nouvelles régressions ciblées | 40 réussis, 3,61 s |
| Suite complète après correction sur macOS | 559 réussis, 14 avertissements, 55,85 s ; dernier passage final : 52,34 s |
| Suite complète avec chemins `PureWindowsPath` et encodage par défaut CP1252 simulés | 559 réussis, 14 avertissements, 57,19 s |
| Environnement Python neuf, dépendances de `requirements.txt` | 559 réussis, 14 avertissements, 58,11 s ; `pip check` sans dépendance cassée |
| Windows natif | 559 réussis, 0 échec, 0 erreur, 14 avertissements, 127,65 s |
| Linux natif | Non testé |
Aucun test supprimé, désactivé ou affaibli. Les assertions d’interface ont été renforcées. Les avertissements sont ceux des dépendances Matplotlib/Pyparsing ; aucune dépendance n’est changée pour les masquer. La simulation valide des comportements de chemins et d’encodage, pas le système Windows, ses binaires ni ses politiques réseau. Les 470 réussites, 23 échecs et 26 erreurs du professeur sont son résultat rapporté, pas une exécution Windows réalisée ici.
### Validation native Windows par @aya-aitelcadi

La première exécution sur un ancien clone Windows a révélé un second problème de portabilité : certains fichiers de données, archives T2 et sources conservaient des fins de ligne CRLF, alors que les fichiers enregistrés dans Git utilisaient LF.

La configuration système Git utilisait `core.autocrlf=true`. Les nouveaux attributs Git ne suffisaient pas à restaurer automatiquement les octets des fichiers déjà présents dans cette ancienne copie.

Un nouveau clone de la branche `fix/constrainai-cross-platform` a donc été créé avec `core.autocrlf=false`. Les contrôles des fins de ligne ont confirmé l’absence de fichiers CRLF ou mixtes dans les répertoires protégés vérifiés.

Résultats obtenus le 7 décembre 2026 :

- 559 tests réussis, aucun échec, aucune erreur.
- 14 avertissements Matplotlib/Pyparsing non bloquants.
- Durée totale : 127,65 secondes.
- Benchmark final : 3 expériences, 360 évaluations, 344 principales et 16 particulières.
- Benchmark historique : 15 expériences, 936 évaluations, 904 principales et 32 particulières.
- Agrégats des expériences vérifiés avec succès.
- Les cinq pages Streamlit ont été consultées et leur fonctionnement confirmé.
- L’indisponibilité du serveur llama.cpp est correctement signalée dans la démonstration interactive.

Aucune archive expérimentale, empreinte SHA-256, référence ou métrique n’a été modifiée. Aucune nouvelle campagne de génération n’a été exécutée.

La génération LLM en direct sous Windows et l’exécution native sous Linux restent non testées.

La procédure de reproduction est disponible dans [INSTALLATION.md](../docs/INSTALLATION.md).

## Benchmark, notebook et figures

Commandes exécutées : `python -m src.benchmark`, `python -m src.benchmark --history` et export historique vers un répertoire temporaire nouveau. Les 15 expériences et 936 évaluations sont chargées, avec 5 616 contrôles de mesure. Le bundle numérique est strictement identique à la photographie prise avant correction, pour toutes ses métriques : scores, latences, tokens et retries compris. Les 744 comparaisons numériques des tableaux détaillés des rapports T1/T2/T3 ont aussi été réexécutées : aucune discordance.

Comparaison finale explicitement épinglée : T1 Full V3, T2 Full V3, T3 Full V1 ; **360 évaluations, 344 principales et 16 particulières**, **417 appels et 301 431 tokens** sur les 360 cas exécutés.

| Tâche et métrique principale | M1 | M2 | M3 | M4 |
|---|---:|---:|---:|---:|
| T1 syntaxe et validité opérationnelle, /30 | 25 | 30 | 30 | 26 |
| T1 réussite stricte, /30 | 1 | 2 | 2 | 1 |
| T2 validité opérationnelle, /28 | 28 | 21 | 28 | 28 |
| T2 réussite stricte, /28 | 23 | 19 | 23 | 23 |
| T3 syntaxe, /28 | 17 | 28 | 28 | 13 |
| T3 réussite stricte, /28 | 6 | 8 | 8 | 6 |

Les coûts portent sur 30 cas par tâche/méthode ; les scores principaux sur 30/28/28. Aucun score sémantique global entre tâches. T3 comporte 18 demandes faisables, 10 infaisables et deux exigences invalides hors score principal. M4 T3 ne récupère aucun cas : 22 retentés sur 28 principaux, 24 sur les 30 exécutés. Sur les trois Full finaux, les récupérations M4 opérationnelles sont 1/0/0 pour T1/T2/T3 et les récupérations sémantiques strictes sont toutes nulles.

Le notebook a été exécuté intégralement dans une copie temporaire : **9 cellules de code sans erreur**, 15 PNG et 15 SVG générés. Les quinze PNG sont identiques pixel par pixel aux figures publiées et tous les SVG sont analysables. Le notebook original et les trente figures du projet ne sont pas réécrits. Seul le chemin de sortie des figures de la copie temporaire est redirigé ; les données et calculs restent ceux du notebook.

## Interface réellement vérifiée

Les cinq pages ont été parcourues dans le navigateur : Vue d’ensemble (compteurs et graphiques), Démonstration interactive (cas prédéfinis, formulaire personnalisé et mode quatre méthodes sans génération automatique), Expérimentations (réponse et référence T1 M2), Analyse comparative (trois tâches, coûts et graphiques), Méthodologie (limites et définitions).

AppTest et les tests d’intégration interdisent les connexions réseau lors de la consultation hors ligne, vérifient les filtres/cas particuliers, l’indisponibilité du serveur simulée, la persistance, les références absentes et les comparaisons M1–M4. Il n’a pas été nécessaire d’arrêter le serveur de l’utilisateur pour ces tests. Aucun appel à une API externe n’est nécessaire à la consultation.

Le serveur local a été confirmé : Qwen2.5-1.5B-Instruct Q4_K_M, build b12774-171527522, quatre emplacements de contexte 4 096. Les requêtes clientes utilisent température 0, graine 42, 512 tokens, délai 120 s. Trois clics explicites de démonstration, un par tâche, ont été réalisés dans la session Streamlit, sans écrire dans les archives :

| Démonstration nouvelle, hors expérience | Résultat affiché | Tokens | Appels | Durée autour du moteur |
|---|---|---:|---:|---:|
| JSON `json-01`, M2 | Syntaxe/opérationnel valides ; stricte fausse, score 0,7 | 626 | 1 | 2 251,4 ms |
| DSL `DSL-001`, M2 | Enveloppe `{ "query": "FIND laptop" }`, requête extraite et stricte valides | 557 | 1 | 343,0 ms |
| Z3 `CFG-001`, M3 | Syntaxe valide ; budget/connectique rejetés, stricte fausse | 904 | 1 | 737,1 ms |

La configuration réellement générée est L004/M001/K001/S001, soit 1 430 € pour un budget de 700 €. Le vérificateur de sélection indique UNSAT, alors que la demande est faisable (SAT). Ces résultats négatifs sont conservés dans le bilan, pas transformés en succès ni ajoutés aux 936 évaluations. La comparaison des quatre méthodes avec clients simulés est couverte par les tests ; aucune nouvelle campagne de quatre méthodes n’a été lancée.

## Exemple T1 réel à montrer

**Full historique** `results/json_full_20261206T133044Z/runs.jsonl`, cas **json-01**, méthode technique **structured (M2)**. La réponse brute est aussi conservée dans `generations.jsonl` et l’évaluation dans `evaluations.json`. Les références sont dans `data/json_cases.json`. Il s’agit du Full V3 original, pas du contrôle direct ci-dessus.

Demande originale :

> Describe a laptop with 16 GB RAM, 512 GB storage, and a price of 799 euros.

Réponse réellement générée, recopiée sans nettoyage :

```json
{
  "id": null,
  "name": "HP Pavilion 15",
  "category": "laptop",
  "price": 799,
  "ram_gb": 16,
  "storage_gb": 512,
  "ports": ["USB-A", "USB-C", "HDMI"],
  "screen_inches": null,
  "connection": "USB-A",
  "stock": null
}
```

Réponse de référence :

```json
{
  "id": null,
  "name": null,
  "category": "laptop",
  "price": 799,
  "ram_gb": 16,
  "storage_gb": 512,
  "ports": null,
  "screen_inches": null,
  "connection": null,
  "stock": null
}
```

Syntaxe valide : **vrai**. Conformité au schéma et validité opérationnelle : **vrai**. Réussite stricte / `exact_match` : **faux**. Score historique : **0,7 (7/10 champs)**. Score sur les champs renseignés : **1 (4/4)**. Trois champs inventés : `name="HP Pavilion 15"`, `ports=["USB-A","USB-C","HDMI"]`, `connection="USB-A"`, tous attendus à `null` car absents de la demande. Les faits fournis sont conservés, mais enrichis sans justification.

JSON Schema contrôle clés, types et bornes ; il ne sait pas si ce nom ou ces ports ont été mentionnés. Une sortie peut donc être parfaitement exploitable et pourtant infidèle. M4 n’aurait pas à relancer cette sortie, car sa validation opérationnelle est positive et il ne voit pas la référence.

**Parcours Streamlit :** Expérimentations → T1 Extraction JSON → expérience `json_full_20261206T133044Z` → méthode M2 Sorties structurées → évaluation `json-01`. Ouvrir Résultat, Validation puis Référence. Le parcours et les verdicts ont été vérifiés dans le navigateur. Les références ne sont jamais injectées dans le prompt.

## Présentation PDF et limites à garder visibles

Le PDF n’a pas été modifié. Son texte complet a été extrait et les pages physiques 5 (T1), 8 (évaluation) et 10 (conclusion) ont été rendues et inspectées. Les nombres T1 100 % / 81,7 % / 2 sur 30, les graphiques de validité/réussite, 936/360/417 et les coûts T3 sont cohérents avec les archives. Le rapport de tokens M4/M3 est 73 644/27 200 ≈ 2,7 ; les durées sur 30 cas sont 447,57 → 1 256,35 ms, conformément aux arrondis 448 → 1 256 ms du PDF.

Modifications de slides proposées **uniquement à l’utilisateur**, sans édition automatique :

- Page physique 5, section « 04 / TÂCHE 1 » : conserver l’exemple explicitement illustratif, mais ajouter ou montrer dans Streamlit l’exemple historique json-01/M2 ci-dessus. Texte court : « Réponse réelle json-01/M2 : nom, ports et connexion inventés ; JSON Schema valide, fidélité stricte fausse, score 7/10. »
- Page physique 10, section « 09 / CONCLUSION » : remplacer « Prompts ajustés sur des cas connus. » par « Prompts sélectionnés après observation ; aucun jeu de test indépendant : pas d’estimation indépendante de généralisation. »
- Même page : la mention « 519 tests réussis au dernier audit » reste vraie historiquement, mais peut désormais être actualisée en « 559 tests réussis sous macOS et Windows, dont 40 nouvelles régressions de portabilité ». La validation Windows a été réalisée sur un nouveau clone avec `core.autocrlf=false`.

Ces expériences portent sur un seul petit modèle quantifié et des données synthétiques. Les latences dépendent du matériel, de l’ordre, du cache et de la charge ; elles ne sont pas une mesure causale de vitesse. Aucun jeu de test indépendant n’a été ajouté après sélection des prompts.

## Intégrité, fichiers et préparation de PR

Voir la liste exacte des fichiers ci-dessous et les commandes manuelles. Les vérifications finales portent sur les empreintes, le périmètre Git, les fichiers indésirables, les liens et `git diff --check`. Aucun inventaire historique ni fichier d’archive n’est régénéré. Le seul changement du runner DSL actif est l’encodage explicite de ses entrées/sorties ; ses copies archivées restent exactes. Assistance IA : ChatGPT/Codex pour diagnostic, correctifs, régressions, vérifications et rédaction, sous la responsabilité du groupe.

La validation native Windows est désormais réalisée avec succès pour les tests automatisés, les benchmarks hors ligne et l’interface Streamlit. La génération LLM en direct sous Windows et l’exécution native sous Linux restent non testées. Les dépendances transitives ne sont pas verrouillées. La correction ne constitue donc pas une certification de fonctionnement sur tous les environnements possibles.


### Vérifications finales réalisées

**241 fichiers scientifiques/de présentation protégés sont identiques octet pour octet**, dont les **173 fichiers expérimentaux** et l’inventaire global des 15 expériences. Aucun prompt final, validateur, schéma, grammaire, cas, référence, méthode de génération, formule de métrique, PDF, notebook ou figure existante n’a changé. Le runner DSL est identique au niveau AST après retrait des seuls arguments `encoding` ajoutés aux E/S.

Lors de l’audit initial, la branche et le commit étaient inchangés et l’index était vide. Les corrections techniques ont ensuite été enregistrées et publiées dans le commit `fdbc19a`. Le périmètre des modifications reste limité au dossier du groupe. Aucun secret détecté par les motifs contrôlés, chemin personnel, `.env`, environnement virtuel, poids ou fichier lourd n’est proposé. `git diff --check` et les blancs des fichiers nouveaux sont contrôlés. Les sorties de vérification, l’environnement neuf et les copies du notebook/figures sont temporaires, hors dépôt.

### Liste exacte des fichiers à publier

- `.gitattributes`
- `README.md`
- `docs/ARCHITECTURE.md`
- `docs/BENCHMARK.md`
- `docs/INSTALLATION.md`
- `reports/CORRECTIONS_PORTABILITE.md`
- `src/analysis/archives.py`
- `src/analysis/plots.py`
- `src/app.py`
- `src/benchmark.py`
- `src/check_dsl_live.py`
- `src/ui/data.py`
- `tests/check_dsl_grammars.py`
- `tests/check_json_grammars.py`
- `tests/test_app.py`
- `tests/test_benchmark.py`
- `tests/test_config.py`
- `tests/test_dsl.py`
- `tests/test_dsl_live.py`
- `tests/test_integration.py`
- `tests/test_json.py`
- `tests/test_json_live.py`
- `tests/test_portability.py`
- `tests/test_ui_presentation.py`

Seuls `.gitattributes`, `tests/test_portability.py` et ce rapport sont nouveaux ; les autres fichiers sont modifiés. Les anciens rapports et leurs listes de publication décrivent leurs livraisons antérieures : ils ne sont pas réécrits pour masquer l’historique.

### Commandes Git manuelles après validation

Depuis la racine du dépôt, contrôler d’abord :

```sh
git branch --show-current
git status --short
git diff --check
git diff -- groupe-constrainai
```

La branche doit rester `fix/constrainai-cross-platform`. Ajouter seulement les fichiers listés :

```sh
git add -- \
  groupe-constrainai/.gitattributes \
  groupe-constrainai/README.md \
  groupe-constrainai/docs/ARCHITECTURE.md \
  groupe-constrainai/docs/BENCHMARK.md \
  groupe-constrainai/docs/INSTALLATION.md \
  groupe-constrainai/reports/CORRECTIONS_PORTABILITE.md \
  groupe-constrainai/src/analysis/archives.py \
  groupe-constrainai/src/analysis/plots.py \
  groupe-constrainai/src/app.py \
  groupe-constrainai/src/benchmark.py \
  groupe-constrainai/src/check_dsl_live.py \
  groupe-constrainai/src/ui/data.py \
  groupe-constrainai/tests/check_dsl_grammars.py \
  groupe-constrainai/tests/check_json_grammars.py \
  groupe-constrainai/tests/test_app.py \
  groupe-constrainai/tests/test_benchmark.py \
  groupe-constrainai/tests/test_config.py \
  groupe-constrainai/tests/test_dsl.py \
  groupe-constrainai/tests/test_dsl_live.py \
  groupe-constrainai/tests/test_integration.py \
  groupe-constrainai/tests/test_json.py \
  groupe-constrainai/tests/test_json_live.py \
  groupe-constrainai/tests/test_portability.py \
  groupe-constrainai/tests/test_ui_presentation.py
git diff --cached --stat
git diff --cached --check
git commit -m "Fix ConstrainAI archive portability and UTF-8 I/O"
git push -u origin fix/constrainai-cross-platform
```

Ces commandes de publication des corrections techniques ont été exécutées manuellement par @Yousra-ai-dotcom. Le commit `fdbc19a` est disponible sur la branche distante `fix/constrainai-cross-platform`. Après actualisation de la documentation et vérification du diff, une PR complémentaire sera ouverte du fork `Yousra-ai-dotcom:fix/constrainai-cross-platform` vers `jsboigeEPF:main`, en complément de la PR nº 4 déjà fusionnée.

### Proposition de titre et de description de PR

**Titre :** G1 — Corriger la portabilité Windows du benchmark ConstrainAI

**Description à copier :**

## Groupe et sujet

- Dossier : `groupe-constrainai`.
- Sujet : G1 — ConstrainAI, décodage contraint.
- Membres : @Yousra-ai-dotcom, @adamazouzi, @aya-aitelcadi.
- Complément à la PR professeur nº 4, déjà fusionnée, après le retour de portabilité Windows.

## Résumé

Les chemins relatifs des inventaires étaient sérialisés avec le séparateur natif. Sous Windows, les antislashs rendaient les clés différentes des inventaires POSIX et bloquaient le benchmark. Les clés utilisent désormais `as_posix()` et le dictionnaire vérifié est réutilisé pour la provenance. L’intégrité reste stricte : fichiers absents, supplémentaires ou modifiés toujours refusés, SHA-256 historiques intacts.

L’erreur `benchmark_task` est reproduite comme conséquence du chargement interrompu avant création du widget, puis de sa recherche par les tests. Les tests vérifient explicitement l’erreur d’archive et la disponibilité du sélecteur après correction. UTF-8 est explicite aux entrées/sorties concernées ; des attributs Git locaux au groupe protègent les octets contre les conversions CRLF.

40 régressions ajoutées ; 559 tests passent sur macOS et Windows natif, ainsi que dans un environnement neuf sur macOS et avec chemins Windows/CP1252 simulés. La validation Windows a été réalisée sur un nouveau clone avec `core.autocrlf=false` : aucun échec ni erreur, 14 avertissements non bloquants, 127,65 secondes.

Les benchmarks hors ligne fonctionnent sur les deux plateformes : 936 évaluations historiques et 360 finales vérifiées. Les résultats scientifiques restent inchangés, avec 417 appels et 301 431 tokens pour la sélection finale.

Le notebook a été exécuté dans une copie temporaire sur macOS, avec 15 figures PNG identiques. Les cinq pages Streamlit fonctionnent sous macOS et Windows. Trois démonstrations génératives ciblées ont été réalisées sur macOS, sans toucher aux archives. La génération en direct sous Windows reste non testée.

Le rapport contient l’exemple réel T1 json-01/M2, syntaxiquement et opérationnellement valide mais infidèle (nom, ports, connexion inventés ; score 0,7, réussite stricte fausse). Les limites de sélection des prompts après observation et d’absence de jeu de test indépendant restent explicites. Assistance ChatGPT/Codex déclarée.

## Vérifications

- [x] Modifications limitées au seul dossier du groupe, sans duplication du dossier.
- [x] README, installation, résultats, limites et contributions documentés.
- [x] Code, notebook, démonstration et présentation PDF présents ; PDF non modifié ici.
- [x] Tests et commandes de vérification documentés, aucun test supprimé/désactivé.
- [x] Aucune archive, empreinte, réponse attendue ou métrique modifiée.
- [x] Aucun secret, environnement virtuel, poids ou artefact lourd ajouté.
- [x] Licences des composants conservées, aucune nouvelle dépendance du projet.
- [x] Validation native Windows : 559 tests réussis, benchmarks final et historique vérifiés, cinq pages Streamlit fonctionnelles sur un nouveau clone.
- [ ] Synchronisation avec l’amont à reconfirmer au moment de publier ; aucune opération Git d’écriture réalisée par l’assistant.
- [ ] Antériorité des signalements de blocage : non attestée par cette session ; le correctif répond au retour du professeur après fusion.

## Démonstration

Depuis le dossier du groupe, après installation des dépendances :

```sh
python -m pytest -q
python -m src.benchmark
python -m src.benchmark --history
python -m streamlit run src/app.py --server.address 127.0.0.1 --server.port 8501
```

Plan B : Expérimentations et Analyse comparative utilisent les archives hors ligne, sans serveur LLM ni API externe. Les nouvelles démonstrations sont identifiées en session et ne font pas partie des mesures historiques. Voir `reports/CORRECTIONS_PORTABILITE.md` pour les preuves, le diagnostic et la reproduction.

## Explication orale proposée

« Le benchmark comparait les noms de fichiers avant leurs empreintes. Sur macOS, les chemins contenaient des slashs ; sur Windows, des antislashs. Nous avons rendu les clés portables avec `as_posix()`, sans modifier les empreintes historiques.

Nous avons également reproduit une erreur secondaire liée au sélecteur `benchmark_task`, dont la création était interrompue par l’erreur d’intégrité.

La validation native Windows a révélé un autre problème : les conversions automatiques LF/CRLF de Git dans un ancien clone. Nous avons protégé les fichiers avec `.gitattributes` et vérifié la correction sur un nouveau clone sans conversion automatique.

Les 559 tests passent désormais sous macOS et Windows. Les 936 évaluations historiques et les 360 évaluations finales sont vérifiées hors ligne sur les deux plateformes.

Scientifiquement, un JSON conforme peut inventer des faits : l’exemple archivé json-01/M2 le montre. Nos prompts ont été sélectionnés sur des cas observés, sans jeu indépendant ; nous ne prétendons donc pas mesurer une généralisation indépendante. »