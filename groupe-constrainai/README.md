# ConstrainAI — génération structurée sous contraintes

**Projet P1 · G1 · EPF — Intelligence Artificielle II**

## Groupe

| Membre | Contribution principale |
|---|---|
| [@Yousra-ai-dotcom](https://github.com/Yousra-ai-dotcom) | T2 DSL, moteur commun, intégration et interface |
| [@adamazouzi](https://github.com/adamazouzi) | T1 JSON : extraction structurée |
| [@aya-aitelcadi](https://github.com/aya-aitelcadi) | T3 Z3 : configuration sous contraintes |

## Sujet

- **Identifiant du catalogue :** G1 — Décodage contraint : forcer un LLM à produire des sorties valides.
- **Problématique :** Comment contraindre un modèle de langage à produire des sorties structurellement valides, tout en préservant leur fidélité sémantique et leur conformité aux contraintes métier ?
- **MVP :** Comparer quatre méthodes de génération sur trois tâches complémentaires, avec des validateurs indépendants, un benchmark expérimental et une interface interactive Streamlit.

ConstrainAI utilise le modèle **Qwen2.5-1.5B-Instruct Q4_K_M**, exécuté localement avec llama.cpp, dans le domaine de la recherche et de la configuration de matériel informatique.

### Trois tâches, quatre méthodes

| Tâche | Entrée et sortie | Vérification indépendante | Prompt final |
|---|---|---|---|
| T1 JSON | Description → objet produit, sans enrichissement | JSON Schema ; fidélité aux dix champs de référence après génération | V3 `json-extract-v3` |
| T2 DSL | Recherche → requête dans un mini-langage | Lark et exécution sur le catalogue ; résultats et conditions logiques | V3 |
| T3 Z3 | Besoin et exigences publiques → configuration ou refus `no_solution` | Contraintes de budget, stock, matériel et connectique ; faisabilité Z3 | V1 |

| Méthode | Principe | Limite |
|---|---|---|
| M1 — Génération par prompt simple | Consignes textuelles | Aucune garantie de forme |
| M2 — Sorties structurées | JSON Schema envoyé au serveur | Le schéma n’impose pas la fidélité sémantique ; T2 utilise une enveloppe JSON |
| M3 — Décodage guidé par grammaire | Grammaire GBNF envoyée au serveur | La forme ne garantit pas les contraintes métier |
| M4 — Post-validation et nouvelles tentatives | Validation opérationnelle et correction générique, trois tentatives au total | Aucun accès aux réponses attendues ; une réponse acceptée peut rester sémantiquement fausse |

Les réponses de référence sont réservées à l’évaluation ultérieure. Les entrées du moteur sont assainies ; T3 conserve seulement ses exigences publiques. Les réponses brutes, y compris les balises Markdown et erreurs, ne sont pas nettoyées.

## Architecture

ConstrainAI repose sur une architecture modulaire séparant la génération des réponses, leur validation indépendante et l’analyse des résultats expérimentaux.

### Flux de données

```mermaid
flowchart TD
    A["Demande utilisateur"] --> B["Sélection de la tâche"]
    B --> C["Moteur de génération M1–M4"]
    C --> D["Qwen2.5-1.5B-Instruct / llama.cpp"]
    D --> E["Réponse générée"]

    E --> F["Validation T1 — JSON Schema"]
    E --> G["Validation T2 — Lark et catalogue"]
    E --> H["Validation T3 — Z3"]

    F --> I["Résultat de validation"]
    G --> I
    H --> I

    I -->|"M4 : échec et tentatives restantes"| C
    I --> J["Évaluation indépendante"]

    K["Références expérimentales"] --> J
    J --> L["Archives expérimentales"]
    L --> M["Benchmark"]
    M --> N["Notebook et graphiques"]
    M --> O["Interface Streamlit"]
```

### Organisation du code

```text
src/llm.py, methods.py          Client LLM et quatre méthodes partagées
src/tasks/, validators/        Tâches et vérifications indépendantes
data/, src/grammars/            Catalogue, cas, schémas et grammaires
src/analysis/, benchmark.py     Analyse des archives et métriques
src/ui/, app.py                 Interface Streamlit
results/                       Archives expérimentales
notebooks/, reports/figures/    Analyses et graphiques
tests/                         Tests automatisés
docs/                          Documentation technique
slides/                        Supports de soutenance
```

Voir [l’architecture détaillée](docs/ARCHITECTURE.md),
[la documentation de l’interface](docs/STREAMLIT.md)
et les spécifications [JSON](docs/TASK_JSON.md),
[DSL](docs/TASK_DSL.md) et [Z3](docs/TASK_Z3.md).



## Installation

### Prérequis

- Python 3.10
- Git
- Dépendances Python définies dans `requirements.txt`
- llama.cpp et le modèle Qwen2.5-1.5B-Instruct Q4_K_M pour la génération en direct

### Installation des dépendances

Depuis le dossier `groupe-constrainai` :

```bash
python3.10 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
```

### Configuration du modèle

Pour utiliser la génération en direct, copier le fichier de configuration :

```bash
cp .env.example .env
```

Renseigner les paramètres locaux si nécessaire. Le fichier `.env` ne doit jamais être commité.

Le guide [INSTALLATION.md](docs/INSTALLATION.md) décrit
l’installation de llama.cpp, l’acquisition du modèle GGUF,
le démarrage du serveur et les paramètres de génération.

Aucun poids de modèle n’est inclus dans le dépôt.
La consultation des archives, le benchmark hors ligne
et les tests ne nécessitent pas de serveur LLM.



## Utilisation

### Interface interactive Streamlit

Pour lancer l’application depuis le dossier `groupe-constrainai` :

```bash
python -m streamlit run src/app.py --server.address 127.0.0.1 --server.port 8501
```

Ouvrir http://127.0.0.1:8501 dans un navigateur.

L’application propose cinq pages :

- **Vue d’ensemble** : présentation du projet et résultats principaux.
- **Démonstration interactive** : génération et validation des réponses.
- **Expérimentations** : consultation des expériences archivées.
- **Analyse comparative** : comparaison des méthodes et des métriques.
- **Méthodologie** : protocole expérimental, définitions et limites.

Les archives, graphiques et filtres sont accessibles sans modèle. Seule la génération en direct nécessite un serveur LLM.

### Benchmark

Pour analyser les expériences finales :

```bash
python -m src.benchmark
```

Pour analyser l’ensemble des expériences historiques :

```bash
python -m src.benchmark --history
```

Pour exporter les résultats dans un nouveau dossier :

```bash
python -m src.benchmark --history --output outputs/analyse_livraison
```

Le dossier de sortie doit être nouveau afin d’éviter tout écrasement.

Le benchmark vérifie les empreintes, audits et agrégats des archives. Il refuse les archives absentes, incomplètes ou incohérentes. Les exports JSON, JSONL et CSV conservent les valeurs inconnues, les tentatives et les informations de provenance.

### Notebook d’analyse

Pour réexécuter le notebook :

```bash
python -m jupyter nbconvert --to notebook --execute \
    --ExecutePreprocessor.timeout=300 \
    --inplace notebooks/benchmark_analysis.ipynb
```

Le notebook utilise la même source de données que le benchmark, présente onze sections d’analyse et exporte [15 figures PNG/SVG](reports/figures/README.md).

Sa réexécution régénère les figures dérivées, sans modifier les archives expérimentales.


## Tests

Pour exécuter l’ensemble des tests automatisés de manière non interactive :

```bash
python -m pytest -q
```

**Vérification complémentaire du 7 décembre 2026 : 559 tests réussis sous macOS et Windows**, dont 40 nouveaux tests de régression de portabilité. Les 519 tests annoncés à la livraison décrivaient la vérification initiale sur Mac ; le professeur a ensuite révélé un défaut sous Windows. La suite actuelle passe également avec une simulation des chemins Windows et de l’encodage CP1252, ainsi que dans un environnement Python neuf.

La validation native sous Windows a été réalisée sur un nouveau clone avec `core.autocrlf=false` : 559 tests réussis, aucun échec, aucune erreur et 14 avertissements non bloquants. Voir [CORRECTIONS_PORTABILITE.md](reports/CORRECTIONS_PORTABILITE.md).

Les tests couvrent notamment :

- Les quatre méthodes de génération avec des clients LLM simulés.
- Les validateurs indépendants JSON, DSL et Z3.
- Les cas limites et les entrées invalides.
- La séparation des références et des données de génération.
- La gestion des erreurs et des nouvelles tentatives.
- L’intégrité des archives et le benchmark hors ligne.
- La configuration du modèle.
- Les cinq pages de l’interface Streamlit.

Les tests ne nécessitent pas de serveur LLM réel.

Le [rapport de finalisation](reports/FINALISATION.md) présente les vérifications exécutées et leurs limites.


## Résultats et évaluation

### Protocole expérimental

La méthode M1, fondée uniquement sur des consignes textuelles, constitue la baseline de comparaison.

Les méthodes M2, M3 et M4 sont comparées à cette baseline sur les trois tâches, avec le même modèle et des paramètres de génération communs.

L’évaluation repose sur les métriques suivantes :

- **Validité syntaxique** : conformité de la sortie au format attendu.
- **Validité opérationnelle** : conformité aux règles vérifiées par les validateurs.
- **Réussite sémantique** : fidélité à la demande et aux références expérimentales.
- **Consommation de tokens** : coût de génération.
- **Latence** : durée de génération et de traitement.
- **Nouvelles tentatives** : coût et efficacité de la post-validation.

### Résultats mesurés

**15 expériences, 936 évaluations réelles**, conservées avec leurs tentatives. La comparaison principale repose sur trois expériences complètes explicitement sélectionnées :

| Tâche | Expérience finale | Périmètre principal par méthode | Cas particuliers par méthode |
|---|---|---:|---:|
| T1 | `json_full_20261206T133044Z` | 30 | 0 |
| T2 | `t2_full_20261204T171906Z` | 28 recherches | 2 demandes nécessitant une clarification |
| T3 | `t3_full_20261205T235341Z` | 28 exigences valides | 2 exigences invalides |

Cela représente **360 évaluations finales : 344 principales et 16 particulières**. Les coûts incluent les 30 cas de chaque tâche et méthode, exclusions comprises.

Dans le tableau suivant, les valeurs sont dans l’ordre **M1 / M2 / M3 / M4** :

| Tâche | Syntaxe valide | Validité opérationnelle | Réussite sémantique stricte |
|---|---|---|---|
| T1, n = 30 | 25 / 30 / 30 / 26 | 25 / 30 / 30 / 26 | 1 / 2 / 2 / 1 |
| T2, n = 28 | 28 / 21 / 28 / 28 | 28 / 21 / 28 / 28 | 23 / 19 / 23 / 23 |
| T3, n = 28 | 17 / 28 / 28 / 13 | 6 / 8 / 8 / 6 | 6 / 8 / 8 / 6 |

T3 : configurations correctes sur 18 demandes faisables = **0 / 1 / 2 / 0** ; refus justifiés sur 10 demandes infaisables = **6 / 7 / 6 / 6**.

Ces deux résultats doivent être lus séparément. V3 améliore la syntaxe et certaines configurations, mais dégrade les refus ; V1 a été retenue pour la tâche complète. V2 est une expérience négative documentée.

Les 360 évaluations finales représentent **417 appels LLM et 301 431 tokens**.

Aucune moyenne sémantique globale n’est calculée : T1 mesure l’extraction de champs, T2 des requêtes et T3 des configurations/refus. Les scores partiels et leurs dénominateurs restent disponibles, ainsi que les hallucinations, le F1 conditionnel, les faux refus et les valeurs inconnues.

Voir [les résultats globaux](reports/BENCHMARK_RESULTS.md), les rapports détaillés [T1](docs/T1_RESULTS.md), [T2](docs/T2_RESULTS.md), [T3](docs/T3_RESULTS.md) et [les définitions du benchmark](docs/BENCHMARK.md).

Les récupérations M4 sont distinguées en opérationnelles et sémantiques ; M4 n’a récupéré aucun cas dans les expériences T3.

### Interprétation des résultats

- **T1 — JSON :** les méthodes M2 et M3 atteignent 100 % de validité opérationnelle. Cependant, seules deux réponses sur trente sont entièrement fidèles à la référence pour chacune de ces méthodes. La conformité au schéma ne garantit donc pas l’exactitude du contenu.

- **T2 — DSL :** les méthodes M1, M3 et M4 atteignent 28/28 en validité opérationnelle et 23/28 en réussite sémantique stricte avec le prompt final V3. L’amélioration du prompt joue également un rôle important dans la qualité des résultats.

- **T3 — Z3 :** les méthodes M2 et M3 atteignent 28/28 en validité syntaxique, mais seulement 8/28 en validité opérationnelle et en réussite sémantique stricte. Une configuration correctement structurée ne respecte pas nécessairement les contraintes métier.

- **M4 — Post-validation :** les nouvelles tentatives peuvent augmenter la consommation de tokens et la latence sans garantir une amélioration sémantique.

Ces résultats montrent qu’une sortie structurellement valide n’est pas nécessairement fidèle à la demande ni correcte au regard des contraintes métier.

### Visualisation des résultats

#### T1 — Validité des sorties JSON

![Validité des sorties JSON](reports/figures/t1_validity.png)

#### T2 — Validité des requêtes DSL

![Validité des requêtes DSL](reports/figures/t2_validity.png)

#### T3 — Validité des configurations

![Validité des configurations Z3](reports/figures/t3_validity.png)

L’ensemble des graphiques, notamment ceux portant sur la qualité sémantique, la latence, les tokens et les nouvelles tentatives, est disponible dans [le dossier des figures](reports/figures/README.md).


## Limites et plan B

### Limites scientifiques et techniques
- Les prompts V2/V3 ont été conçus après observation des résultats précédents : ce sont des expériences de développement, **pas une évaluation indépendante**. Les cas complémentaires au Smoke ne constituent pas un jeu de test indépendant.
- Un seul petit modèle, une quantification et un catalogue synthétique de taille limitée ont été étudiés. La génération contrainte améliore surtout la forme ; la fidélité et le raisonnement métier restent fragiles.
- Les scores T1, T2 et T3 ont des définitions différentes. Le F1 T2 est conditionnel aux requêtes analysables ; les coûts comprennent les cas exclus des conclusions principales. Un résultat Z3 `unknown` n’est jamais une preuve de validité.
- Les latences sont descriptives : ordre, cache, charge et compilation serveur ne sont pas contrôlés. Les tokens sont ceux remontés par le serveur ; les valeurs inconnues ne deviennent pas zéro.
- Le premier Smoke T2 V1 conserve ses prompts exacts par tentative, mais pas de copie autonome complète du gabarit et du runner. L’empreinte historique des poids et la commande exacte de démarrage du serveur n’ont pas été archivées ; une reproduction bit à bit n’est pas garantie.
- L’interface ne déduit pas automatiquement les exigences structurées Z3 du texte libre. Les nouvelles générations de démonstration sont conservées en session, pas ajoutées aux archives.

### Plan B pour la démonstration

En cas d’indisponibilité du serveur LLM, de problème matériel ou de connexion, la démonstration peut être réalisée à partir des résultats expérimentaux archivés.

```bash
python -m streamlit run src/app.py --server.address 127.0.0.1 --server.port 8501
```

L’interface permet de consulter les réponses réellement générées, leurs validations, les métriques et les graphiques comparatifs sans effectuer de nouveaux appels LLM.

Le notebook d’analyse et les figures constituent également des supports de démonstration indépendants du serveur LLM.

Voir le [scénario de démonstration](docs/DEMO_SCRIPT.md).


## Répartition du travail

### Contributions individuelles
| Compte | Contributions |
|---|---|
| @adamazouzi | Implémentation initiale de T1 JSON : extraction, schéma, grammaire, validateur et benchmark |
| @Yousra-ai-dotcom | T2 DSL, moteur partagé M1–M4 ; corrections et campagnes T1, intégration des trois tâches, benchmark, notebook, interface, documentation et vérifications |
| @aya-aitelcadi | T3 configuration Z3 : tâche, contraintes, grammaire, cas, tests, runner et documentation initiale |


### Organisation et collaboration

Le développement a été réalisé sur des branches individuelles :

- `feat/json` : développement de la tâche T1.
- `feat/llm-dsl` : développement de la tâche T2 et du moteur commun.
- `feat/config-z3` : développement de la tâche T3.

Les contributions ont été intégrées progressivement dans la branche commune `groupe-constrainai` à travers trois Pull Requests internes, suivies de vérifications et de tests d’intégration.

Les campagnes T3 et leur finalisation ont également été vérifiées avec @Yousra-ai-dotcom.

Les historiques Git et les Pull Requests préservent la traçabilité des contributions. Les comptes de commits ne mesurent pas la quantité de travail.


### Utilisation de l'IA et traçabilité du travail

Le projet ConstrainAI a été développé dans le cadre d'un travail collaboratif entre les trois membres du groupe, avec l'assistance d'outils d'intelligence artificielle.

- @Yousra-ai-dotcom : ChatGPT et Codex.
- @adamazouzi : Codex.
- @aya-aitelcadi : Claude.

Ces outils ont été utilisés pour accompagner l'implémentation, la résolution de problèmes techniques, les tests et la rédaction de la documentation.

Le groupe a participé à la conception du projet, aux choix techniques, à la définition du protocole expérimental, à l'exécution des expériences, à l'analyse des résultats et à l'intégration des différentes contributions.

La démarche de développement est documentée par :

- [L'historique des commits](https://github.com/Yousra-ai-dotcom/2026-MSMIN5IN43-Search-Symbolic-Min2/commits/groupe-constrainai/groupe-constrainai/).
- Les branches individuelles et les Pull Requests internes.
- Les différentes versions des prompts et leurs résultats.
- Les [archives expérimentales](results/).
- Les [tests automatisés](tests/).
- Les [rapports d'analyse](reports/).

Les résultats présentés proviennent d'expériences réellement exécutées sur le modèle local. Les membres du groupe restent responsables des choix techniques, de la vérification des résultats et de la maîtrise du projet.

## Licence et références

### Licence

Le code, la documentation originale et les données synthétiques du groupe sont distribués sous [licence MIT](LICENSE).

La notice MIT du dépôt amont est conservée. Les modèles et bibliothèques utilisés conservent leurs licences propres.

Voir [les licences détaillées](docs/LICENCES.md).

### Références principales

- [Qwen2.5-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct)
- [llama.cpp](https://github.com/ggml-org/llama.cpp)
- [JSON Schema](https://json-schema.org/)
- [Lark](https://lark-parser.readthedocs.io/)
- [Z3](https://github.com/Z3Prover/z3)
- [Streamlit](https://docs.streamlit.io/)

La liste complète des ressources utilisées est disponible dans [REFERENCES.md](docs/REFERENCES.md).

## Présentation du projet

La présentation de soutenance est disponible au format PDF :

[Présentation ConstrainAI](slides/ConstrainAI_Presentation.pdf)

### Livraison

Le projet comprend le code source, les données synthétiques, les tests automatisés, les archives expérimentales, le benchmark, le notebook d’analyse et l’interface Streamlit.

La soumission initiale est réalisée via la [Pull Request n° 4](https://github.com/jsboigeEPF/2026-MSMIN5IN43-Search-Symbolic-Min2/pull/4), fusionnée par le professeur. Les corrections complémentaires de portabilité sont disponibles sur la branche `fix/constrainai-cross-platform` et ont été validées sous macOS et Windows.

### Exemple réel : JSON valide mais infidèle

Dans le Full T1 V3, `json-01` avec M2 produit un objet JSON conforme au schéma mais invente `name`, `ports` et `connection`. La réussite stricte est fausse et l’accord sur dix champs est de 0,7. Le [rapport de portabilité](reports/CORRECTIONS_PORTABILITE.md#exemple-t1-réel-à-montrer) reproduit la demande, la réponse brute, la référence et le parcours Streamlit. Cet exemple vient des archives historiques, pas des nouvelles démonstrations.

La correction complémentaire des chemins, de l’encodage, les régressions et les vérifications ont été réalisées avec l’assistance de ChatGPT/Codex. Les prompts finaux restent sélectionnés après observation ; aucun jeu de test indépendant n’a été ajouté et les résultats ne mesurent pas une généralisation indépendante.

### Validation multiplateforme — 7 décembre 2026

À la suite du retour du professeur, les problèmes de portabilité liés aux séparateurs de chemins et aux fins de ligne LF/CRLF ont été traités.

| Vérification | macOS | Windows |
|---|---|---|
| Tests automatisés | 559 réussis | 559 réussis |
| Benchmark historique | 936 évaluations vérifiées | 936 évaluations vérifiées |
| Benchmark final | 360 évaluations vérifiées | 360 évaluations vérifiées |
| Interface Streamlit | 5 pages vérifiées | 5 pages vérifiées |

La validation native sous Windows a été réalisée par @aya-aitelcadi sur un nouveau clone avec `core.autocrlf=false`. La suite de tests a donné 559 réussites, aucun échec, aucune erreur et 14 avertissements non bloquants, en 127,65 secondes.

Les archives expérimentales et leurs empreintes SHA-256 sont conservées. Aucune nouvelle campagne de génération n'a été nécessaire.

La génération interactive a été vérifiée sous macOS, mais n'a pas été testée sous Windows. Le fonctionnement hors ligne ne nécessite ni serveur llama.cpp ni modèle LLM.

Pour plus de détails, consulter le [rapport de correction de portabilité](reports/CORRECTIONS_PORTABILITE.md).