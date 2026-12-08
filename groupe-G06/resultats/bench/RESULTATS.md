# Résultats des expériences

Durée totale : 182 s

## E1 — scénarios Factorio

| scenario | methode | statut | objectif | machines | temps_ms | statique_ok | simulation_ok | debit_simule |
|---|---|---|---|---|---|---|---|---|
| red-science | baseline | FEASIBLE | 33 | 22 | 0.08 | True | True | 1.0 |
| red-science | glop | OPTIMAL | 31.6 | 20.6 | 3.71 | True | True | 1.0 |
| red-science | scip | OPTIMAL | 33 | 22 | 5.7 | True | True | 1.0 |
| red-science | cpsat | OPTIMAL | 33 | 22 | 13.67 | True | True | 1.0 |
| red-green | baseline | FEASIBLE | 103.0 | 62 | 0.12 | True | True | 1.0 |
| red-green | glop | OPTIMAL | 91.0333 | 60.5 | 1.42 | True | True | 1.0 |
| red-green | scip | OPTIMAL | 103.0 | 61 | 7.94 | True | True | 1.0 |
| red-green | cpsat | OPTIMAL | 103.0 | 60 | 20.68 | True | True | 1.0 |
| red-green-lossy | baseline | FEASIBLE | 103 | 69 | 0.1 | True | True | 1.0001 |
| red-green-lossy | glop | OPTIMAL | 93.0883 | 63.754 | 1.03 | True | True | 1.0 |
| red-green-lossy | scip | OPTIMAL | 103 | 69 | 9.87 | True | True | 1.0001 |
| red-green-lossy | cpsat | OPTIMAL | 103 | 65 | 15.76 | True | True | 1.0208 |
| electronic-limited | baseline | FEASIBLE | 6.6667 | 51 | 1.48 | True | True | 6.6666 |
| electronic-limited | glop | OPTIMAL | 6.75 | 58.875 | 2.05 | True | True | 6.75 |
| electronic-limited | scip | OPTIMAL | 6.6667 | 59 | 8.6 | True | True | 6.667 |
| electronic-limited | cpsat | OPTIMAL | 6.6666 | 59 | 17.97 | True | True | 6.667 |
| science-mix-limited | baseline | FEASIBLE | 2.0 | 60 | 3.63 | True | True | 2.0 |
| science-mix-limited | glop | OPTIMAL | 2.1898 | 60.0 | 2.2 | True | True | 2.1898 |
| science-mix-limited | scip | OPTIMAL | 2.0 | 60 | 27.27 | True | True | 2.0 |
| science-mix-limited | cpsat | OPTIMAL | 2.0 | 60 | 48.14 | True | True | 2.0 |
| plastic | baseline | FEASIBLE | 145 | 17 | 0.04 | True | True | 10.0 |
| plastic | glop | OPTIMAL | 101.4706 | 14.412 | 0.59 | True | True | 10.0 |
| plastic | scip | OPTIMAL | 105 | 15 | 6.2 | True | True | 10.0 |
| plastic | cpsat | OPTIMAL | 105 | 15 | 9.28 | True | True | 10.0 |
| chemical-science | baseline | FEASIBLE | 158 | 84 | 0.14 | True | True | 0.5 |
| chemical-science | glop | OPTIMAL | 133.4132 | 79.59 | 1.39 | True | True | 0.5 |
| chemical-science | scip | OPTIMAL | 148 | 84 | 12.02 | True | True | 0.5 |
| chemical-science | cpsat | OPTIMAL | 148 | 83 | 29.35 | True | True | 0.5 |


## E2 — instances générées (moyennes)

| mode | methode | temps_moyen_s | temps_max_s | verif_statique | simulation |
|---|---|---|---|---|---|
| min_machines | baseline | 0.0001 | 0.0006 | 30/30 | 30/30 |
| min_machines | glop | 0.0012 | 0.0059 | 30/30 | - |
| min_machines | scip | 0.0223 | 0.1718 | 30/30 | - |
| min_machines | cpsat | 0.1277 | 1.7051 | 30/30 | 30/30 |
| max_output | baseline | 0.0045 | 0.0320 | 30/30 | 30/30 |
| max_output | glop | 0.0018 | 0.0068 | 30/30 | - |
| max_output | scip | 0.2595 | 3.8712 | 30/30 | - |
| max_output | cpsat | 0.9862 | 16.9524 | 30/30 | 30/30 |


## E3 — pertes

| perte | cout_cpsat | machines_cpsat | cout_glop | minerai_fer | minerai_cuivre | simulation_ok |
|---|---|---|---|---|---|---|
| 0.0 | 92 | 60 | 89.00000889999998 | 7.5 | 2.5 | True |
| 0.01 | 102 | 64 | 91.00232426546404 | 7.7729 | 2.5982 | True |
| 0.02 | 103 | 65 | 93.08831277289772 | 8.0568 | 2.7012 | True |
| 0.03 | 104 | 66 | 95.26277982737936 | 8.3541 | 2.8099 | True |
| 0.05 | 107 | 71 | 99.89811584099022 | 8.9945 | 3.0471 | True |
| 0.08 | 119 | 77 | 107.6562101011743 | 10.0794 | 3.4579 | True |
| 0.1 | 124 | 80 | 113.44511625737945 | 10.8992 | 3.7753 | True |


## E4 — parc limité

| budget | baseline | glop | cpsat | simulation_ok | goulot_principal |
|---|---|---|---|---|---|
| 15 | 0.3333 | 0.5429 | 0.3333 | True | logistic-science-pack |
| 20 | 0.5000 | 0.6857 | 0.5000 | True | logistic-science-pack |
| 25 | 0.6667 | 0.8286 | 0.7500 | True | logistic-science-pack |
| 30 | 0.8333 | 0.9714 | 0.9000 | True | automation-science-pack |
| 35 | 1.0000 | 1.1143 | 1.0000 | True | logistic-science-pack |
| 40 | 1.1667 | 1.2571 | 1.1666 | True | logistic-science-pack |
| 45 | 1.2500 | 1.4000 | 1.3333 | True | logistic-science-pack |
| 50 | 1.5000 | 1.5429 | 1.5000 | True | logistic-science-pack |
| 55 | 1.5000 | 1.6857 | 1.5833 | True | logistic-science-pack |
| 60 | 1.7500 | 1.8286 | 1.7500 | True | logistic-science-pack |
| 65 | 1.8333 | 1.9714 | 1.9166 | True | logistic-science-pack |
| 70 | 2.0000 | 2.1143 | 2.0000 | True | logistic-science-pack |
| 75 | 2.1250 | 2.2571 | 2.2000 | True | iron-gear-wheel |
| 80 | 2.2500 | 2.4000 | 2.3333 | True | logistic-science-pack |
| 85 | 2.4167 | 2.5429 | 2.5000 | True | logistic-science-pack |
| 90 | 2.5833 | 2.6857 | 2.6250 | True | logistic-science-pack |
| 95 | 2.7500 | 2.8286 | 2.7500 | True | logistic-science-pack |
| 100 | 2.9167 | 2.9714 | 2.9166 | True | logistic-science-pack |
| 105 | 3.0000 | 3.1143 | 3.0000 | True | logistic-science-pack |
| 110 | 3.0833 | 3.2571 | 3.1500 | True | automation-science-pack |
| 115 | 3.2500 | 3.4000 | 3.3000 | True | automation-science-pack |
| 120 | 3.4167 | 3.5429 | 3.5000 | True | logistic-science-pack |