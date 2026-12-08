# ConstrainAI — Jeu de données

## Provenance

Le jeu est entièrement synthétique et a été créé pour ce projet académique. Il représente un catalogue fictif d’ordinateurs portables, moniteurs, claviers et souris. Les noms, prix, caractéristiques et stocks sont fictifs.

## Fichiers

- `catalog.json` : catalogue commun de produits.
- `product_schema.json` : JSON Schema des descriptions de produits.
- `json_cases.json` : cas d’extraction JSON et références.
- `dsl_cases.json` : cas de requêtes mini-DSL.
- `config_cases.json` : cas de configuration sous contraintes.

## Licence

Le jeu synthétique est diffusé sous [licence MIT](../LICENSE), conformément à l’accord transmis par @Yousra-ai-dotcom pour les contributions du groupe. La notice amont est conservée.

## Téléchargement

Aucun jeu externe ni script de téléchargement n’est nécessaire.

## Utilisation

Le catalogue sert à l’exécution des requêtes DSL et à la validation indépendante Z3. Les produits en rupture et différents types de connexion permettent de tester échecs et contraintes. Tous les prix sont en euros.

Pour les demandes JSON, la convention publique est 1 TB = 1024 GB. Chaque référence JSON contient tous les champs de `product_schema.json` ; les valeurs absentes ou non applicables sont explicitement `null`. Les unités techniques et contenus des données originales restent inchangés.
