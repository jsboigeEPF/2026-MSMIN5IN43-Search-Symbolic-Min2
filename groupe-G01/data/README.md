# Données

Le projet n'utilise **aucune donnée externe** et aucune donnée personnelle.

| Source | Contenu | Licence |
|---|---|---|
| `data/examples/*.adf` | 8 petits ADF écrits pour illustrer le support, l'attaque conjointe, le seuil, l'auto-support, le ou exclusif, le cycle impair. `tweety_example.adf` reprend l'exemple livré avec TweetyProject (`adf_example.txt`). | MIT (comme le dépôt) ; exemple Tweety : LGPL-3.0 |
| `adf_g01.generators` | ADF et AF **aléatoires à graine fixe** pour les tests et les mesures (`random_adf`, `random_bipolar_adf`, `random_af`). | générés |
| `results/*.csv` | Mesures produites par le notebook (régénérées à chaque exécution). | générés |

Les JAR TweetyProject ne sont pas des données. Ils ne sont pas commités : on les récupère avec `python scripts/download_tweety.py`.

## Format des fichiers `.adf`

C'est le format k++ADF / DIAMOND, que Tweety lit aussi :

```text
% commentaire
s(a). s(b). s(c).
ac(a, c(v)).              % a est un fait (⊤)
ac(b, a).                 % a soutient b
ac(c, neg(and(a, b))).    % attaque conjointe de a et b sur c
```
