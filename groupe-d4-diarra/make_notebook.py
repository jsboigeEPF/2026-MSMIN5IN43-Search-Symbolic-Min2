"""Genere d4_analyse.ipynb (notebook explicatif du projet D4)."""
import json

cells = []


def md(text):
    cells.append({"cell_type": "markdown", "metadata": {},
                  "source": text.strip("\n").splitlines(True)})


def code(text):
    cells.append({"cell_type": "code", "metadata": {}, "outputs": [],
                  "execution_count": None,
                  "source": text.strip("\n").splitlines(True)})


md(r'''
# Projet D4 : programmation par ensembles de réponses (Clingo) face à CP-SAT

Ce notebook présente deux problèmes d'optimisation combinatoire modélisés en ASP (Clingo) et en programmation par contraintes (CP-SAT, OR-Tools), sur les mêmes instances synthétiques générées avec une graine fixe.

1. **Sélection de projets sous budget** : maximiser la valeur totale, sous contrainte de budget et de conflits entre projets (`#maximize`).
2. **Emploi du temps d'examens** : minimiser le nombre de créneaux, deux cours en conflit ne pouvant partager un créneau (`#minimize`).

Chaque solution est contrôlée par un **vérificateur indépendant** qui recompte les contraintes violées, et comparée à une **baseline gloutonne**.
''')

code(r'''
import os
import sys

import matplotlib.pyplot as plt
import pandas as pd

sys.path.insert(0, os.getcwd())
import d4_asp_vs_cpsat as d4
''')

md(r'''
## 1. Les modèles ASP

Les deux modèles tiennent en quelques lignes : une règle de choix, des contraintes d'intégrité, un agrégat `#sum` et une directive d'optimisation.
''')

code(r'''
print("--- Projets sous budget ---", d4.ASP_PROJECTS)
print("--- Emploi du temps d'examens ---", d4.ASP_EXAMS)
''')

md(r'''
## 2. Expériences

On exécute le glouton, ASP et CP-SAT sur trois tailles d'instances par problème (limite de 10 s par solveur). L'exécution dure environ 20 secondes.
''')

code(r'''
rows = []


def add(probleme, n, methode, violations, score, optimal, temps):
    rows.append(dict(probleme=probleme, n=n, methode=methode,
                     violations=violations, score=score,
                     optimal=optimal, temps_s=round(temps, 4)))


# Problème 1 : projets
for n in (15, 30, 45):
    projects, budget, conflicts = d4.gen_projects(n)
    g, t = d4.timed(d4.greedy_projects, projects, budget, conflicts)
    v, s = d4.verify_projects(g, projects, budget, conflicts)
    add("Projets", n, "Glouton", v, s, None, t)
    (a, opt), t = d4.timed(d4.asp_projects, projects, budget, conflicts)
    v, s = d4.verify_projects(a, projects, budget, conflicts)
    add("Projets", n, "ASP", v, s, opt, t)
    (c, opt), t = d4.timed(d4.cpsat_projects, projects, budget, conflicts)
    v, s = d4.verify_projects(c, projects, budget, conflicts)
    add("Projets", n, "CP-SAT", v, s, opt, t)

# Problème 2 : examens
for n in (15, 25, 40):
    courses, conflicts = d4.gen_exams(n)
    g, t = d4.timed(d4.greedy_exams, courses, conflicts)
    v, s = d4.verify_exams(g, courses, conflicts)
    add("Examens", n, "Glouton", v, s, None, t)
    maxslots = s
    (a, opt), t = d4.timed(d4.asp_exams, courses, conflicts, maxslots)
    v, s = d4.verify_exams(a, courses, conflicts)
    add("Examens", n, "ASP", v, s, opt, t)
    (c, opt), t = d4.timed(d4.cpsat_exams, courses, conflicts, maxslots)
    v, s = d4.verify_exams(c, courses, conflicts)
    add("Examens", n, "CP-SAT", v, s, opt, t)

df = pd.DataFrame(rows)
df
''')

md(r'''
## 3. Qualité des solutions

À gauche, la valeur des projets sélectionnés (à maximiser) ; à droite, le nombre de créneaux d'examens (à minimiser).
''')

code(r'''
ordre = ["Glouton", "ASP", "CP-SAT"]
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
titres = {"Projets": "Projets : valeur obtenue (plus haut = mieux)",
          "Examens": "Examens : nombre de créneaux (plus bas = mieux)"}
for ax, pb in zip(axes, ["Projets", "Examens"]):
    d = df[df.probleme == pb].pivot(index="n", columns="methode", values="score")[ordre]
    d.plot.bar(ax=ax, rot=0)
    ax.set_title(titres[pb])
    ax.set_xlabel("n (taille de l'instance)")
    ax.set_ylabel("score")
plt.tight_layout()
plt.show()
''')

md(r'''
## 4. Temps de résolution

Échelle logarithmique, le glouton étant quasi instantané. La barre ASP de 10 s pour n = 45 projets correspond à la limite de temps atteinte sans preuve d'optimalité.
''')

code(r'''
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
for ax, pb in zip(axes, ["Projets", "Examens"]):
    d = (df[(df.probleme == pb) & (df.methode != "Glouton")]
         .pivot(index="n", columns="methode", values="temps_s")[["ASP", "CP-SAT"]])
    d.plot.bar(ax=ax, rot=0, logy=True)
    ax.set_title(pb + " : temps de résolution (s, échelle log)")
    ax.set_xlabel("n (taille de l'instance)")
    ax.set_ylabel("secondes")
plt.tight_layout()
plt.show()
''')

md(r'''
## 5. Le vérificateur détecte-t-il vraiment les erreurs ?

Un vérificateur n'a de valeur que s'il rejette les solutions invalides. On lui soumet une solution correcte, puis deux solutions volontairement fausses.
''')

code(r'''
projects, budget, conflicts = d4.gen_projects(15)
bonne, _ = d4.cpsat_projects(projects, budget, conflicts)
tous = [p[0] for p in projects]
print("Solution CP-SAT (violations, valeur)      :", d4.verify_projects(bonne, projects, budget, conflicts))
print("Tous les projets (invalide)               :", d4.verify_projects(tous, projects, budget, conflicts))

courses, conflits_ex = d4.gen_exams(15)
un_seul_creneau = {c: 1 for c in courses}
print("Examens, tous au même créneau (invalide)  :", d4.verify_exams(un_seul_creneau, courses, conflits_ex))
''')

md(r'''
## 6. Analyse

**Qualité.** Quand les deux solveurs prouvent l'optimalité, ils obtiennent le même score, et aucune méthode ne viole de contrainte. Le glouton est sous-optimal sur certaines instances (par exemple 527 contre 538 pour 30 projets, et 5 créneaux contre 4 pour 40 cours), ce qui justifie le recours à un solveur exact.

**Performance.** Sur la sélection de projets, qui combine une somme pondérée et une optimisation, CP-SAT est nettement plus rapide et prouve l'optimum pour 45 projets en quelques millisecondes, alors que Clingo n'y parvient pas dans la limite de 10 s. Sur la coloration d'examens, purement combinatoire, ASP est plus rapide sur les instances testées.

**Modélisation.** Le modèle ASP est plus court et plus proche de l'énoncé (relations, choix, contraintes d'intégrité, règle dérivée `used/1`). CP-SAT demande de déclarer explicitement variables et contraintes, mais offre une arithmétique entière native et des contraintes globales.

**Conclusion.** ASP convient à la modélisation symbolique rapide et aux problèmes de nature logique ; CP-SAT convient à l'optimisation numérique et aux instances plus grandes.

**Limites.** Instances synthétiques de petite taille, une seule graine, mesures de temps uniques (les écarts de quelques millisecondes ne sont pas significatifs). La mention « non optimal » signifie que l'optimalité n'est pas prouvée dans le temps imparti, non que la solution est mauvaise. Le raisonnement par défaut (exceptions), point fort de l'ASP, n'est pas traité.
''')

nb = {"cells": cells,
      "metadata": {"kernelspec": {"display_name": "Python 3",
                                  "language": "python", "name": "python3"},
                   "language_info": {"name": "python"}},
      "nbformat": 4, "nbformat_minor": 4}

with open("d4_analyse.ipynb", "w", encoding="utf-8") as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)
print("d4_analyse.ipynb généré")