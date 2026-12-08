# Tester des validateurs avec Z3 Strings et regex

Projet individuel du cours d'Intelligence Artificielle (IA symbolique, SMT).
Auteur : <ton nom> · Rendu : 24 novembre 2026

## Objectif

Spécifier quatre formats (plaque SIV, IPv4, NIR, email) avec la théorie des
chaînes de Z3, générer automatiquement des entrées valides et invalides, et
les confronter à des regex de production pour trouver des bugs de validation.

## Installation

Avec uv (environnement créé par PyCharm) :

    uv pip install -r requirements.txt

Ou avec pip :

    python -m venv .venv
    .venv\Scripts\activate
    python -m pip install -r requirements.txt

## Utilisation

Depuis la racine du dépôt, se placer d'abord dans le dossier du projet
(à faire aussi avant l'installation) :

    cd groupe-G04

Puis :

    python -m pytest -v --timeout=300   # tests unitaires (1 à 3 minutes)
    python main.py                      # génération, confrontation, rapport (environ 6 minutes)
    python diagnostic.py                # vérifie une entrée règle par règle (quelques secondes)

Les résultats sont écrits dans `resultats/divergences.csv` et
`resultats/resume.md`. La démonstration est dans `notebooks/demo.ipynb`.

## Structure

- `src/specs/` : les quatre spécifications Z3
- `src/generateur.py` : entrées valides, quasi-valides et mutantes
- `src/cibles.py` : regex et parseurs testés
- `src/harness.py` : comparaison avec Z3 comme référence
- `src/rapport.py`, `src/mesures.py` : export et temps de résolution
- `diagnostic.py` : outil de débogage des spécifications
- `tests/` : tests pytest
- `rapport/` : rapport final

## Remarque

La spécification IPv4 est écrite uniquement avec des expressions régulières.
Une première version utilisait des variables auxiliaires et `StrToInt` :
Z3 tournait alors sans fin (plus de 13 minutes) lors de la génération des
quasi-valides. Ce point est discuté dans la partie « Limites » du rapport.

## Références

- Czerwinski et al., Strings in SMT, 2021
- Documentation Z3 (théorie des chaînes)
- CoursIA : notebooks Z3-03 et Z3-04

## Vérificateur

Z3 sert d'oracle : `est_valide(chaine)` vérifie qu'une chaîne respecte toutes
les contraintes de la spécification. Les tests vérifient que chaque entrée
générée a bien le statut attendu (valides acceptées, quasi-valides refusées),
et `diagnostic.py` vérifie une chaîne règle par règle.

## Résultats

533 entrées générées, 412 divergences sur 11 validateurs. Toutes les regex
testées ont des bugs ; seul le parseur `ipaddress` est sans divergence.

| Format | Entrées | Génération (s) | Divergences |
|---|---|---|---|
| plaque | 150 | 3,3 | 140 |
| ipv4 | 127 | 15,7 | 78 |
| email | 126 | 181,0 | 124 |
| nir | 130 | 125,2 | 70 |

Pièges récurrents : `$` accepte un `\n` final, `\d` accepte les chiffres
Unicode, `re.match` sans ancrage, bornes numériques et clé NIR non vérifiées.

## Comparaison avec une approche simple

`python baseline.py` (environ 5 s) génère 150 entrées par format sans solveur,
en aléatoire pur ou structuré, et les juge comme main.py (voir
`resultats/baseline.md`). L'aléatoire pur ne trouve presque rien. L'aléatoire
structuré trouve beaucoup de divergences très vite, mais ne produit aucune
IPv4 ni aucun NIR valide : il ne peut pas révéler une regex trop stricte.
Z3 est plus lent, mais garantit des entrées valides et des entrées qui violent
une règle précise.

## Limites

- StrToInt mêlé aux équations de chaînes : la première spec IPv4 bloquait Z3
  plus de 13 minutes ; réécrite en regex pure, elle passe en quelques secondes.
- Temps instables et dépendants de l'ordre des calculs (délais portés à 20 s
  pour le NIR et 30 s pour l'email).
- Le test ne vaut que ce que vaut la spécification : une divergence avec OWASP
  a révélé une erreur dans la spec email.
- Z3 produit des solutions peu variées.

## Répartition du travail

Projet individuel (@HarleyHare) : spécifications, générateur, harness,
tests, analyse des résultats, rapport et slides.

Un assistant de code (Claude, Anthropic) a été utilisé : première version du
code, aide au débogage, et aide à la rédaction du rapport et des slides.
J'ai retapé, exécuté et débogué le code, et analysé les résultats.