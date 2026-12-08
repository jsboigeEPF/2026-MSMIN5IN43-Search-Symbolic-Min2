# Intégration du benchmark et du notebook — rapport de vérification

## Livraison

Le benchmark est exclusivement hors ligne ; aucune génération, aucun changement
du modèle ou des paramètres expérimentaux. La sélection est explicitement T1 Full
V3, T2 Full V3 et T3 Full V1. Le chargeur commun est utilisable par le notebook et
l’interface Streamlit intégrée. Les archives, prompts, validateurs, moteur et données restent
inchangés. Aucun git add/commit/push/merge/changement de branche.

## Résultats finaux recalculés

|Tâche|Méthode|n principal|Syntaxe|Opérationnel|Réussite stricte|Score spécifique moyen|
|---|---|---|---|---|---|---|
|json|M1|30|25|25|1|0.683333|
|json|M2|30|30|30|2|0.816667|
|json|M3|30|30|30|2|0.816667|
|json|M4|30|26|26|1|0.686667|
|dsl|M1|28|28|28|23|0.833333|
|dsl|M2|28|21|21|19|0.690476|
|dsl|M3|28|28|28|23|0.833333|
|dsl|M4|28|28|28|23|0.833333|
|config|M1|28|17|6|6|0.333333|
|config|M2|28|28|8|8|0.455357|
|config|M3|28|28|8|8|0.505952|
|config|M4|28|13|6|6|0.333333|

Les scores sont distincts : accord aux dix champs T1, synthèse F1/équivalence T2,
fraction d'exigences demandées T3. Aucun classement ou moyenne sémantique globale.
T3 inclut les refus justifiés ; sur les 18 faisables, ses configurations correctes
sont 0,1,2,0 ; sur les 10 infaisables, ses refus justifiés sont 6,7,6,6. La réduction
des hallucinations T1 n'efface pas la régression syntaxique M1/M4. Le F1 T2 M2
est conditionnel à 21 requêtes, et non une réussite globale sur 28 recherches.

## Coûts et nouvelles tentatives (tous les cas exécutés)

|Tâche|Méthode|Demandes|Tokens cumulés|Latence moyenne ms|Latence médiane ms|Appels|Retentés|Récupérations opérationnelles|Récupérations strictes|
|---|---|---|---|---|---|---|---|---|---|
|json|M1|30|18197|1930.162|1277.038|30|0|0|0|
|json|M2|30|18199|1743.935|1283.990|30|0|0|0|
|json|M3|30|18178|1947.237|1253.951|30|0|0|0|
|json|M4|30|24593|2616.361|1307.731|39|5|1|0|
|dsl|M1|30|16736|490.991|193.837|30|0|0|0|
|dsl|M2|30|17064|437.145|413.270|30|0|0|0|
|dsl|M3|30|16736|500.050|207.826|30|0|0|0|
|dsl|M4|30|16736|493.823|198.226|30|0|0|0|
|config|M1|30|27074|383.433|409.839|30|0|0|0|
|config|M2|30|27074|398.651|384.954|30|0|0|0|
|config|M3|30|27200|447.575|553.505|30|0|0|0|
|config|M4|30|73644|1256.346|1495.211|78|24|0|0|

Périmètre des coûts : 30 demandes par tâche et méthode, cas particuliers inclus.
Les trois expériences finales totalisent 417 appels et 301431 tokens. Les coûts
principaux et particuliers restent disponibles séparément dans les exports.
La latence inclut les validations/nouvelles tentatives M4 mais pas l'évaluation de référence
ni l'écriture des résultats. Aucune causalité de vitesse n'est affirmée.

## Tests et exécution

- Suite complète : **455 tests réussis en 30,90 s**, soit 409 existants + 46 nouveaux.
- Tests des trois adaptateurs et des quinze rapports, sélection explicite, périmètres,
  doublons, archives manquantes/incomplètes, données/schémas/validateurs altérés,
  empreintes, audits recalculés, tokens inconnus, UNKNOWN et distinction nouvelles tentatives.
- Test d'intégration dans un sous-processus dont les connexions réseau sont
  interdites : chargement et export des 936 évaluations sans serveur LLM.
- 15 séries / 936 évaluations, 5616 contrôles de mesure recalculés, tous les
  agrégats historiques publiés concordants. Les trois Full contiennent 360 lignes,
  344 principales et 16 particulières. L'historique contient 904 principales et
  32 particulières, sans fusion statistique des itérations.
- Notebook exécuté intégralement : 9 cellules de code, 11 sections pédagogiques,
  aucune cellule en erreur ; 15 figures, 30 fichiers PNG/SVG. Contrôle visuel des
  figures de validité T1, sémantique T2, faisabilité T3, coût et évolution des Full.
- 205 fichiers protégés identiques au relevé initial ; seul results/README.md est
  actualisé comme documentation de répertoire, sans toucher aux sous-archives.
- git diff --check réussi ; branche groupe-constrainai et index vide.

Les exports JSON/JSONL/CSV vérifiés sont présents localement sous
outputs/benchmark_final_release et outputs/benchmark_history_release (ignorés
par Git, régénérables). Leur contenu a été comparé aux calculs de la version
finale du chargeur. Les figures réutilisables sont dans reports/figures/.

## Reproduction

Depuis le dossier groupe avec l'environnement Python activé :

```sh
python -m src.benchmark
python -m src.benchmark --output outputs/benchmark_review_01
python -m src.benchmark --history --output outputs/benchmark_history_review_01
python -m jupyter nbconvert --to notebook --execute \
  --ExecutePreprocessor.timeout=180 --inplace notebooks/benchmark_analysis.ipynb
python -m pytest -q
```

Choisir des dossiers d'export encore absents ; aucun écrasement. Le notebook
régénère uniquement les figures dérivées, jamais les archives expérimentales.
Le noyau Jupyter communique localement ; cela n'est pas un accès au modèle.

## Limites conservées

Développement après observation, cas synthétiques connus, modèle unique,
absence de répétitions indépendantes, cache/ordre/charge non contrôlés, proximité
M2/M3, validité opérationnelle de sens différent selon les tâches. Le premier
Smoke T2 V1 ne possède pas de copie séparée du runner/gabarit de prompt ; ses prompts
par tentative et mesures restent présents. Les fingerprints assurent l'intégrité
à partir de cette livraison, pas une authentification externe.

Ce rapport décrit la livraison initiale du benchmark. L’interface Streamlit et l’inventaire des licences ont depuis été finalisés ; les slides finales restent à préparer. Aucune V4, aucune nouvelle expérience, aucun changement aux choix de prompts validés. Voir [BENCHMARK.md](../docs/BENCHMARK.md) pour l’API, les définitions, valeurs inconnues et contrôles détaillés.

## Mise à jour de présentation, sans nouvelle mesure

La finalisation ordonne les méthodes M1, M2, M3, M4 dans les tableaux et distingue les sorties brutes du LLM des sorties interprétées du moteur dans le notebook. Les nombres et archives restent identiques. Les 455 tests indiqués plus haut décrivent la phase initiale du benchmark ; le résultat courant et les contrôles ultérieurs sont dans [FINALISATION.md](FINALISATION.md).
