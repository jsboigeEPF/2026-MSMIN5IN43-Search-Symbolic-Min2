# Références scientifiques et techniques

Sources officielles consultées le 6 décembre 2026. Les titres bibliographiques restent dans leur langue originale. Une ressource citée n’est pas nécessairement un composant implémenté ou évalué.

## Décodage contraint et sorties structurées

1. Brandon T. Willard et Rémi Louf (2023), *Efficient Guided Generation for Large Language Models*, [arXiv:2307.09702](https://arxiv.org/abs/2307.09702). Référence conceptuelle sur la génération guidée par des contraintes formelles.
2. Yixin Dong et al. (2024, version révisée 2025), *XGrammar: Flexible and Efficient Structured Generation Engine for Large Language Models*, [arXiv:2411.15100](https://arxiv.org/abs/2411.15100). Contexte des moteurs de génération structurée ; XGrammar n’est pas une méthode mesurée dans ConstrainAI.
3. llama.cpp, [grammaires GBNF](https://github.com/ggml-org/llama.cpp/blob/171527522610996f5f0acf12334e185156ca8f44/grammars/README.md) et [serveur](https://github.com/ggml-org/llama.cpp/blob/171527522610996f5f0acf12334e185156ca8f44/tools/server/README.md). Implémentation réellement utilisée pour M2/M3 ; ces contraintes portent sur les formes autorisées et ne prouvent pas la fidélité aux références.
4. [JSON Schema 2020-12](https://json-schema.org/draft/2020-12) et [documentation jsonschema](https://python-jsonschema.readthedocs.io/). Schémas et validation T1, distincts des contraintes métier et de la comparaison des champs.

Outlines et XGrammar constituent des références de contexte, pas des dépendances ou des résultats expérimentaux de ce projet. Le protocole compare le moteur commun M1–M4 sur un seul serveur llama.cpp.

## Modèle et outils

- Qwen, [Qwen2.5-1.5B-Instruct-GGUF](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF) : provenance du modèle, quantification Q4_K_M et licence. Le nom du fichier ne prouve pas l’identité historique des poids.
- [Lark](https://lark-parser.readthedocs.io/) : analyse syntaxique du DSL ; l’exécution sur le catalogue et l’équivalence sont des contrôles supplémentaires propres au projet.
- [Z3](https://github.com/Z3Prover/z3) : satisfaisabilité et vérification des contraintes de configuration ; `unknown` n’est pas assimilé à une preuve.
- [Streamlit](https://docs.streamlit.io/), [Jupyter](https://docs.jupyter.org/), [pandas](https://pandas.pydata.org/docs/) et [Matplotlib](https://matplotlib.org/stable/) : démonstration et analyse hors ligne.

## Ressources du cours

- [03c_Constrained_Decoding_Python.ipynb](https://github.com/jsboige/CoursIA/blob/main/MyIA.AI.Notebooks/GenAI/Texte/03c_Constrained_Decoding_Python.ipynb).
- [03_Structured_Outputs.ipynb](https://github.com/jsboige/CoursIA/blob/main/MyIA.AI.Notebooks/GenAI/Texte/03_Structured_Outputs.ipynb).

## Preuves propres à ConstrainAI

Les résultats annoncés proviennent des 15 expériences protégées, pas des articles : [définitions et traçabilité](BENCHMARK.md), [analyse globale](../reports/BENCHMARK_RESULTS.md), rapports [T1](T1_RESULTS.md), [T2](T2_RESULTS.md), [T3](T3_RESULTS.md). Les versions de prompts sont des itérations de développement après observation ; elles ne constituent pas une évaluation indépendante. Voir également [les licences](LICENCES.md) et [les limites de reproduction](INSTALLATION.md).
