# Nom du projet

## Groupe

| Membre | Contribution principale |
|---|---|
| À compléter | À compléter |

## Sujet

- **Identifiant du catalogue :** à compléter
- **Problématique :** à compléter
- **MVP :** à compléter

## Architecture

Décrivez les composants, les flux de données, les modèles et services externes. Ajoutez un schéma si utile.

## Installation

```bash
# Commandes reproductibles à compléter
```

Figez les versions dans un fichier de dépendances ou un lockfile adapté à votre écosystème. Copiez `.env.example` vers `.env`, puis renseignez localement les valeurs. Ne commitez jamais `.env`.

### Carnets CoursIA (séries Search et SymbolicAI)

Si votre sujet s'appuie sur les carnets du dépôt de cours [CoursIA](https://github.com/jsboige/CoursIA), clonez-le **à côté** de ce dépôt (deux dossiers voisins), puis vérifiez votre poste **avant** la soutenance, depuis le clone CoursIA :

```bash
python scripts/environment/check_series_environment.py --serie Search
python scripts/environment/check_series_environment.py --serie SymbolicAI --part Lean   # une partie seulement
```

Le contrôle est en lecture seule : il n'installe rien, et chaque ligne `MANQUE` donne sa commande ou sa page d'installation. Procédure complète : [Environnement des séries Search et SymbolicAI](https://github.com/jsboige/CoursIA/blob/main/docs/reference/series-environment.md).

## Utilisation

```bash
# Commande de lancement à compléter
```

## Tests

```bash
# Commande de test non interactive à compléter
```

Indiquez les résultats obtenus et les cas d'échec couverts.

## Résultats et évaluation

Présentez la baseline, le protocole, les métriques, les résultats et leur interprétation. Ne sélectionnez pas uniquement les exemples favorables.

## Limites et plan B

Documentez les limites connues, le coût, les dépendances externes et le mode de démonstration de secours.

## Répartition du travail

Expliquez la contribution de chaque membre et le mode de collaboration.

## Licence et références

Listez les licences du code, des modèles et des données, puis les ressources utilisées.
