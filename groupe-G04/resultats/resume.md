# Résumé des divergences

| Format | Entrées | Génération (s) |
|---|---|---|
| plaque | 150 | 3.25 |
| ipv4 | 127 | 15.74 |
| email | 126 | 181.03 |
| nir | 130 | 125.15 |

| Format | Cible | Type | Nombre |
|---|---|---|---|
| email | classique_w | faux negatif | 2 |
| email | classique_w | faux positif | 48 |
| email | non_espaces | faux positif | 63 |
| email | owasp | faux negatif | 2 |
| email | owasp | faux positif | 9 |
| ipv4 | naive | faux positif | 44 |
| ipv4 | stackoverflow | faux positif | 34 |
| nir | avec_mois | faux positif | 30 |
| nir | quinze_chiffres | faux positif | 40 |
| plaque | ancree_dollar | faux positif | 50 |
| plaque | naive_sans_ancrage | faux positif | 80 |
| plaque | presque_stricte | faux positif | 10 |