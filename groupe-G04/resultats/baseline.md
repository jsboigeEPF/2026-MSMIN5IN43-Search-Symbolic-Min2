# Comparaison avec une approche aléatoire

| Format | Méthode | Entrées | Valides | Divergences | Cibles prises en défaut |
|---|---|---|---|---|---|
| plaque | aléatoire pur | 150 | 0 | 0 | 0/3 |
| plaque | aléatoire structuré | 150 | 96 | 108 | 2/3 |
| plaque | **Z3 (main.py)** | 150 | – | 140 | 3/3 |
| ipv4 | aléatoire pur | 150 | 0 | 0 | 0/3 |
| ipv4 | aléatoire structuré | 150 | 0 | 151 | 2/3 |
| ipv4 | **Z3 (main.py)** | 127 | – | 78 | 2/3 |
| nir | aléatoire pur | 150 | 0 | 9 | 2/2 |
| nir | aléatoire structuré | 150 | 0 | 117 | 2/2 |
| nir | **Z3 (main.py)** | 130 | – | 70 | 2/2 |
| email | aléatoire pur | 150 | 1 | 2 | 2/3 |
| email | aléatoire structuré | 150 | 101 | 108 | 3/3 |
| email | **Z3 (main.py)** | 126 | – | 124 | 3/3 |
