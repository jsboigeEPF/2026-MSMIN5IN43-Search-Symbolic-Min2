# ConstrainAI — Architecture

## 1. Présentation du projet

ConstrainAI est un assistant de recherche et de configuration d’équipements informatiques utilisant la génération contrainte par LLM.
Le projet étudie l’effet des méthodes de génération sur la validité des sorties, la qualité sémantique, la latence et la consommation de tokens.
Il compare quatre méthodes sur trois tâches à format contraignant, avec des vérificateurs indépendants.

## 2. Tâches de génération

### Tâche 1 — Extraction JSON

Transformer une description de produit en langage naturel en objet JSON conforme à un JSON Schema prédéfini. La sortie est validée indépendamment avec jsonschema.

### Tâche 2 — Génération de requêtes mini-DSL

Transformer une demande de recherche en requête conforme à une grammaire formelle. Lark analyse la requête ; celle-ci est exécutée sur le catalogue synthétique et ses identifiants de produits sont comparés aux résultats attendus.

### Tâche 3 — Configuration sous contraintes

Générer une configuration respectant budget, stock, RAM, taille d’écran, équipements obligatoires et compatibilité des connexions.
Z3 vérifie indépendamment les produits réellement sélectionnés par le LLM, sans les remplacer silencieusement par une autre configuration valide.

## 3. Méthodes de génération

### M1 — Génération par prompt simple

Générer une sortie à partir d’un prompt simple, sans imposer de schéma ni de grammaire pendant le décodage.

### M2 — Sorties structurées

Contraindre la structure par JSON Schema. Pour le mini-DSL, la requête est placée dans un objet JSON puis sa grammaire est validée indépendamment.

### M3 — Décodage guidé par grammaire

Restreindre les tokens autorisés avec une grammaire explicite. L’implémentation utilise llama.cpp et GBNF.

### M4 — Post-validation et nouvelles tentatives

Générer, valider indépendamment et retenter une sortie invalide avec un retour correctif. Le maximum est de trois tentatives au total.

## 4. Chaîne commune

1. Charger un cas de benchmark.
2. Construire le prompt de la tâche.
3. Choisir une des quatre méthodes.
4. Générer la sortie du LLM.
5. Appliquer le vérificateur indépendant.
6. Évaluer la correction sémantique.
7. Enregistrer latence, tokens, tentatives et erreurs.
8. Exporter les résultats.
9. Analyser et visualiser les résultats dans Jupyter.

### Analyse hors ligne après intégration

Les trois scripts d’expériences réalisent la génération ci-dessus. `python -m src.benchmark` **ne génère rien** : il charge les archives immuables via `src.analysis`, vérifie empreintes et audits, recalcule les agrégats historiques et exporte JSON/CSV.

La sélection principale explicite est JSON Full V3, DSL Full V3 et Z3 Full V1 : 360 évaluations, 344 principales et 16 particulières. L’historique conserve les 15 expériences et 936 évaluations séparément. Aucune moyenne sémantique globale ; les valeurs inconnues, prompts bruts, sorties, tentatives et manifests sont conservés.

Le notebook réutilise le chargeur et produit des figures PNG/SVG. L’interface Streamlit réutilise la même API sans modèle actif. `src/app.py` distribue cinq pages dans `src/ui/pages/`. Seules des actions explicites de la démonstration interactive appellent le moteur inchangé via `src/ui/services.py`. Les références sont retirées des entrées du moteur puis évaluées après la série demandée.
Voir [STREAMLIT.md](STREAMLIT.md), [DEMO_SCRIPT.md](DEMO_SCRIPT.md) et [BENCHMARK.md](BENCHMARK.md).

## 5. Interfaces communes

Les membres utilisent les structures de `src/contracts.py`.
Chaque module de tâche fournit :

    def build_prompt(case: TestCase) -> str:

Chaque validateur fournit :

    def validate(output: str, case: TestCase) -> ValidationResult:

La réponse attendue est réservée à l’évaluation et exclue du prompt de génération. Le moteur commun implémente les quatre méthodes ; les tâches ne créent pas de moteur LLM distinct.

## 6. Données communes

`data/catalog.json` contient 16 produits fictifs dans quatre catégories techniques : `laptop`, `monitor`, `keyboard`, `mouse`. Les prix sont en euros.
La compatibilité est limitée aux types de connexion ; le nombre de ports physiques et les détails matériels sont hors périmètre initial.

## 7. Métriques du benchmark

- Taux de validité syntaxique.
- Taux de satisfaction des contraintes.
- Validité globale.
- Score sémantique entre 0 et 1, propre à chaque tâche.
- Latence totale en millisecondes.
- Tokens en entrée, en sortie et au total.
- Nombre de tentatives de génération.
- Échecs de génération et de validation.

Pour M4, les coûts incluent toutes les tentatives. Une mesure indisponible reste null, sans valeur inventée. Les méthodes utilisent le même modèle, les mêmes cas et des paramètres comparables.

## 8. Stratégie de test

Chaque membre implémente et teste sa tâche. Les tests couvrent sorties valides ou invalides, champs absents, valeurs inattendues, bornes et échecs pertinents. T3 couvre aussi les exigences infaisables et les erreurs du solveur.
Le moteur traite indisponibilité, délais et erreurs de génération. Les tests d’intégration vérifient le fonctionnement des trois tâches avec la chaîne commune.

## 9. Livrables

- Code Python et vérificateurs indépendants.
- Jeux synthétiques et cas de benchmark.
- Tests pytest exécutables et résultats de benchmark.
- Notebook Jupyter avec analyse et visualisations comparatives.
- Démonstration fonctionnelle et README complet.
- Instructions reproductibles d’installation et d’exécution ; présentation finale disponible dans `slides/ConstrainAI_Presentation.pdf`.

## 10. Reproductibilité et sécurité

Les dépendances directes sont épinglées ; les dépendances transitives ne sont pas verrouillées. Les métadonnées historiques du modèle sont conservées, mais son empreinte de poids n’a pas été archivée. Voir [INSTALLATION.md](INSTALLATION.md) et [LICENCES.md](LICENCES.md).
Ne jamais committer clés API, identifiants secrets, fichiers d’environnement réels, poids, environnements virtuels ou caches.
Prévoir un plan B si le modèle ou un service manque. Toute démonstration simulée est explicitement identifiée et n’est pas présentée comme une expérience réelle.

## 11. Références

- Notebooks du cours : 03c_Constrained_Decoding_Python.ipynb et 03_Structured_Outputs.ipynb.
- Willard et Louf, *Efficient Guided Generation for Large Language Models*, arXiv:2307.09702 (titre bibliographique original).
- Documentations llama.cpp/GBNF, JSON Schema, Lark et Z3.

L’inventaire bibliographique complet est dans [REFERENCES.md](REFERENCES.md). Le seul correctif actif du client LLM pendant la finalisation concerne les valeurs de configuration vides ; il ne modifie ni les paramètres explicites ni les archives.

La correction complémentaire de portabilité est décrite dans [CORRECTIONS_PORTABILITE.md](../reports/CORRECTIONS_PORTABILITE.md) : clés POSIX, UTF-8 explicite et conservation des octets scientifiques. La PR professeur nº 4 a été fusionnée ; aucune métrique ni méthode scientifique ne change.
