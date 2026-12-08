# Interface ConstrainAI — utilisation et démonstration

## Lancement

Depuis `groupe-constrainai/`, avec l’environnement Python du projet :

```sh
python -m pip install -r requirements.txt
python -m streamlit run src/app.py --server.address 127.0.0.1 --server.port 8501
```

Ouvrir http://127.0.0.1:8501. Les cinq pages sont **Vue d'ensemble**, **Démonstration interactive**, **Expérimentations**, **Analyse comparative** et **Méthodologie**. Les demandes originales et sorties brutes conservent leur langue d’origine : ces preuves ne sont ni traduites ni modifiées.

Aucune dépendance ajoutée. Les graphiques interactifs utilisent Altair, déjà requis par Streamlit. Le thème local et la désactivation de la télémétrie d’usage sont dans `.streamlit/config.toml`.

## Priorité au fonctionnement hors ligne

Aucun serveur de modèle n’est nécessaire pour lancer l’application, naviguer, consulter les 15 expériences et 936 évaluations, examiner les preuves, comparer les séries finales ou lire la méthodologie. Chaque résultat historique est marqué **Résultats archivés**. Le chargeur et les statistiques utilisent l’API validée `src.analysis`, inchangée. La sélection reste JSON Full V3, DSL Full V3 et Z3 Full V1 ; les compteurs viennent du chargeur.

Filtres : tâche, version, expérience, cas, méthode, résultat et périmètre principal/particulier. L’inspecteur présente demande, sortie brute, sortie interprétée, validation, référence, prompts exacts, tentatives, tokens, latence et provenance. Téléchargement JSON possible. La provenance limitée du premier Smoke T2 V1 reste signalée.
Le chargeur est mis en cache comme une photographie vérifiée en lecture seule ; redémarrer l’application pour recharger les archives. Un échec d’intégrité est affiché, sans sélection de remplacement.

L’analyse comparative utilise les agrégats communs, sans réimplémenter les scores. Elle conserve le F1 conditionnel et sa couverture, le dénominateur complet de structure, les groupes faisables/infaisables et les cas exclus. Les coûts portent sur tous les cas exécutés ; le périmètre principal reste disponible. Aucune moyenne sémantique entre tâches. Smoke et Full restent séparés, sans point inventé pour une version non mesurée. Les valeurs inconnues restent indisponibles.

## Démonstration interactive

Seuls **Générer une réponse** et **Générer la comparaison** appellent le modèle. **Vérifier le serveur local** effectue des requêtes GET de santé, modèle et propriétés, sans génération.
Le chargement, les filtres, le choix de méthode, le téléchargement ou un rerun Streamlit ne génèrent rien. Les séries terminées restent consultables en session, sans être écrites dans `results/`. Elles disparaissent à la fermeture de session ou du serveur ; télécharger le JSON si nécessaire. Aucune répétition automatique.

Les cas prédéfinis restent exacts. Les demandes JSON/DSL personnalisées réutilisent les prompts finaux. T3 nécessite un budget positif et des exigences RAM/stockage/écran optionnelles positives ; un champ vide est omis, sans valeur par défaut. Les exigences structurées font foi et **ne sont pas extraites automatiquement du langage naturel**. Les cas prédéfinis aux exigences invalides restent consultables dans Expérimentations, mais la génération directe est désactivée pour eux.

Le service utilise GenerationEngine et les validateurs existants. Entrée assainie : expected=None ; contexte vide pour JSON/DSL, seules exigences publiques pour Z3. Toutes les références sont évaluées après les générations de la série demandée. La comparaison utilise le même prompt métier ; l’instruction d’enveloppe JSON M2 DSL reste la transformation prévue du moteur. L’enveloppe brute et la requête extraite sont distinguées. Aucun retrait de balises Markdown ni nettoyage.

Les demandes personnalisées n’ont ni score ni réussite stricte de référence : valeurs indisponibles, jamais zéro. Z3 peut néanmoins vérifier indépendamment exigences, faisabilité et refus. Son score partiel d’exigences est distingué d’un score de référence externe. UNKNOWN n’est jamais accepté ; les vérifications partielles ou omises ne sont pas déclarées satisfaites.

Paramètres historiques : Qwen2.5-1.5B Q4_K_M, `http://127.0.0.1:8080/v1`, température 0, graine 42, 512 tokens, délai 120 s. M4 est instancié avec **trois tentatives au total**, même si MAX_RETRIES local diffère ; `.env` reste inchangé. Les autres paramètres sont refusés. Exemple de valeurs propres au processus, sans éditer `.env` :

```sh
LLM_BASE_URL=http://127.0.0.1:8080/v1 LLM_MODEL=qwen2.5-1.5b-instruct \
LLM_TEMPERATURE=0 LLM_SEED=42 LLM_MAX_TOKENS=512 LLM_TIMEOUT=120 \
python -m streamlit run src/app.py --server.address 127.0.0.1 --server.port 8501
```

Les instructions complètes du serveur et les limites de reproduction historique sont dans [INSTALLATION.md](INSTALLATION.md), en complément de Z3.md et des rapports des tâches. Aucun poids, clé ou chemin personnel n’est inclus. Indisponibilité, délai dépassé, erreur du serveur ou sortie invalide sont affichés sans être transformés en réussite. Les séries précédentes restent accessibles.

## Architecture

- `src/app.py` : navigation, styles locaux, erreurs d’archives contrôlées.
- `src/ui/data.py` : cache en lecture seule, cas, filtres et API commune.
- `src/ui/services.py` : séries explicites, entrées assainies, enregistrement et évaluation postérieure via les validateurs et le normaliseur existants.
- `src/ui/components.py` : preuves, valeurs inconnues et libellés de contraintes.
- `src/ui/charts.py` : vues interactives des agrégats déjà calculés.
- `src/ui/pages/` : cinq modules de pages indépendants.
- `src/ui/style.css`, `.streamlit/config.toml` : identité visuelle et thème.
- `src/ui/french.py` : libellés français, sans changer les identifiants internes.

Les petites données graphiques sont intégrées en JSON natif dans une couche Vega-Lite, pour éviter les différences de transport Arrow entre versions. C’est une adaptation de présentation, pas un nouveau calcul scientifique. Le normaliseur du benchmark reste réutilisé sans modification.

## Tests et vérifications visuelles

```sh
python -m pytest -q
python -m pytest tests/test_ui_services.py tests/test_app.py -q
```

La suite par défaut n’appelle aucun LLM. AppTest vérifie navigation, compteurs/filtres hors ligne, champs optionnels, comparaison des quatre méthodes, absence d’appel lors des reruns, erreurs et persistance. Les services couvrent M2 DSL brut, séparation des références, récupérations/épuisement M4, tokens inconnus, UNKNOWN, configuration valide et refus justifiés/injustifiés.
Les preuves manuelles antérieures restent dans `reports/ui/demo_checks/`, hors archives expérimentales : elles ne sont pas rejouées lors de la francisation.

Les captures réelles des cinq pages sont dans `reports/ui/screenshots/`, avec un contrôle responsive à 390 px. Voir [UI_VERIFICATION.md](UI_VERIFICATION.md), le rapport de francisation et [DEMO_SCRIPT.md](DEMO_SCRIPT.md).
Les champs techniques des JSON, demandes, prompts, sorties et erreurs originales restent disponibles comme preuves.


## Finition visuelle et ergonomique

Les graphiques conservent les valeurs vérifiées et les couleurs initiales. Leurs légendes et groupes imposent M1, M2, M3, M4. Les libellés sont répartis sur plusieurs lignes, sans suppression automatique ; les taux utilisent initialement une échelle de 0 à 100 %. Le défilement normal de la page ne zoome plus les graphiques. Le zoom vertical reste disponible avec **Maj + molette**, et le double-clic réinitialise la sélection.

Les tableaux et l’inspecteur présentent les méthodes dans le même ordre, par cas ou expérience. Les preuves JSON et téléchargements conservent leurs identifiants originaux. Les tableaux simples s’adaptent à l’ordinateur ; les grandes matrices restent défilables horizontalement avec une indication explicite. Les cartes utilisent une grille adaptative, deux colonnes à 390 px, et des hauteurs homogènes.

La navigation propose le parcours vue d’ensemble → archives → analyse. Sur mobile, une indication rappelle l’emplacement du menu. Les mécanismes et limites des quatre méthodes sont présentés dans des panneaux dépliables pour éviter les phrases coupées dans un tableau.Les preuves techniques originales restent accessibles dans un panneau séparé.

Le contrôle des cinq pages à 1440 × 1000 et 390 × 844 est documenté dans [le rapport de finition](../reports/ui/FINITION_VISUELLE.md). Les captures de présentation sont actualisées ; les preuves d’anciennes générations restent inchangées. Aucun appel au modèle n’a été réalisé pendant cette finition.

## Clarifications de livraison

Les largeurs des colonnes tiennent compte de leurs valeurs, notamment les noms des suites complètes, sans changer les données. Le filtre de périmètre de l’analyse comparative concerne seulement l’onglet Validité et fidélité. Une sélection vide laisse les onglets Coûts et Évolution accessibles ; les coûts utilisent toujours les 30 cas exécutés. Le zoom T3 est explicitement indépendant de ce filtre : 18 demandes faisables et 10 infaisables, toutes aux exigences valides ; les deux exigences invalides ne reçoivent pas de score de référence. Ces comportements sont testés hors ligne et contrôlés dans le navigateur lors de la finalisation.
