# Licences et provenance des composants

Inventaire vérifié auprès des sources officielles le **6 décembre 2026**, finalisé le 7 décembre. Il distingue les bibliothèques installées, les spécifications et les ressources bibliographiques ; ce n’est pas une redistribution des poids ni des bibliothèques.

## Contributions du groupe et dépôt amont

Le dépôt amont est sous MIT, notice `Copyright (c) 2026 jsboigeEPF`. Cette notice reste inchangée à la racine du dépôt. La [licence du groupe](../LICENSE) la conserve et ajoute les comptes GitHub des trois contributeurs. @Yousra-ai-dotcom a explicitement confirmé MIT pour le code et les données synthétiques du groupe. Les contenus expérimentaux originaux restent archivés, sans réécriture de leurs notices ou empreintes.

MIT autorise utilisation, modification et redistribution, sous réserve de conserver la notice de copyright et le texte de permission dans les copies ou parties substantielles. Cette licence ne remplace pas celles des composants externes.

## Modèle, serveur et vérification

| Composant | Version ou périmètre | Licence officielle et source |
|---|---|---|
| Qwen2.5-1.5B-Instruct-GGUF | Quantification Q4_K_M | Apache-2.0, [fiche officielle Qwen](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF) |
| llama.cpp | Build historique b12774, commit `171527522` | MIT, [licence de cette révision](https://github.com/ggml-org/llama.cpp/blob/171527522610996f5f0acf12334e185156ca8f44/LICENSE) |
| JSON Schema, spécification | Dialecte 2020-12 utilisé par le projet | Choix entre AFL-3.0 et BSD-3-Clause, [licence officielle](https://github.com/json-schema-org/json-schema-spec/blob/main/LICENSE) ; distincte de la bibliothèque Python |
| jsonschema, bibliothèque Python | 4.23.0 | MIT, [COPYING](https://github.com/python-jsonschema/jsonschema/blob/v4.23.0/COPYING) |
| Lark | 1.2.2 | MIT, [LICENSE](https://github.com/lark-parser/lark/blob/1.2.2/LICENSE) |
| Z3 / z3-solver | 4.13.3 / paquet 4.13.3.0 | MIT, [LICENSE.txt](https://github.com/Z3Prover/z3/blob/z3-4.13.3/LICENSE.txt) |

Le GGUF n’est pas inclus dans le livrable. Le guide d’installation renvoie au distributeur officiel ; l’empreinte historique des poids n’est pas connue. Toute redistribution ultérieure d’un modèle ou d’un binaire doit conserver sa licence et les notices applicables. Apache-2.0 impose notamment de fournir la licence, conserver les notices pertinentes et signaler les modifications ; un fichier NOTICE fourni par le composant doit être traité conformément à cette licence.

## Dépendances Python principales

Les dix dépendances directes sont épinglées dans `requirements.txt`. Les composants supplémentaires ci-dessous sont apportés notamment par Streamlit et Jupyter ; leurs versions transitives peuvent varier.

| Bibliothèque | Version directe / source contrôlée | Licence et texte officiel |
|---|---|---|
| Streamlit | 1.41.1 | Apache-2.0, [LICENSE](https://github.com/streamlit/streamlit/blob/1.41.1/LICENSE) |
| pandas | 2.2.3 | BSD-3-Clause, [LICENSE](https://github.com/pandas-dev/pandas/blob/v2.2.3/LICENSE) |
| Matplotlib | 3.10.0 | Licence Matplotlib fondée sur celle de la PSF, avec notices incluses ; [texte complet](https://github.com/matplotlib/matplotlib/blob/v3.10.0/LICENSE/LICENSE) |
| pytest | 8.3.4 | MIT, [LICENSE](https://github.com/pytest-dev/pytest/blob/8.3.4/LICENSE) |
| python-dotenv | 1.0.1 | BSD-3-Clause, [LICENSE](https://github.com/theskumar/python-dotenv/blob/v1.0.1/LICENSE) |
| Requests | 2.32.3 | Apache-2.0, [LICENSE](https://github.com/psf/requests/blob/v2.32.3/LICENSE) |
| Jupyter, métapaquet | 1.1.1 ; texte du dépôt officiel | BSD-3-Clause, [LICENSE](https://github.com/jupyter/jupyter/blob/master/LICENSE) |
| Altair | Source 5.5.0 | BSD-3-Clause, [LICENSE](https://github.com/vega/altair/blob/v5.5.0/LICENSE) |
| NumPy | Source 2.2.6 | BSD-3-Clause et notices des composants distribués, [LICENSE.txt](https://github.com/numpy/numpy/blob/v2.2.6/LICENSE.txt) |
| IPython | Source 8.39.0 | BSD-3-Clause, [COPYING.rst](https://github.com/ipython/ipython/blob/8.39.0/COPYING.rst) |
| nbformat | Texte du dépôt officiel | BSD-3-Clause, [LICENSE](https://github.com/jupyter/nbformat/blob/main/LICENSE) |
| nbclient | Texte du dépôt officiel | BSD-3-Clause, [LICENSE](https://github.com/jupyter/nbclient/blob/main/LICENSE) |

Les paquets installés peuvent comprendre des notices supplémentaires dans leurs distributions. Ils sont installés avec pip, pas copiés dans le dépôt. Les licences MIT/BSD exigent la conservation des notices applicables ; BSD-3-Clause interdit en outre l’utilisation des noms des auteurs pour promouvoir un produit dérivé sans autorisation. La licence Matplotlib doit être consultée dans son intégralité plutôt que résumée comme une simple licence BSD.

## Données, médias et publications

Le catalogue et les 90 demandes sont synthétiques, créés par le groupe, sans téléchargement de jeu externe ni données personnelles de tiers. Les figures et captures sont produites par le projet à partir de ses propres données ; aucun média tiers n’est embarqué. Les textes complets des articles ne sont pas redistribués ; les titres et liens figurent dans [REFERENCES.md](REFERENCES.md).

L’inventaire porte sur les composants principaux utilisés et ne constitue pas un inventaire exhaustif des dépendances transitives de toute installation future. Une redistribution autonome des dépendances, du serveur ou des poids nécessiterait de conserver leurs notices propres ; le présent dépôt ne les embarque pas.
