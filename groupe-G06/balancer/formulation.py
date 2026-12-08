"""Formulation linéaire (en nombres mixtes) du problème d'équilibrage.

Le modèle est construit une seule fois sous forme abstraite (:class:`LinearModel`, coefficients
rationnels exacts) puis traduit vers chaque solveur (CP-SAT, GLOP, SCIP).

Unités internes : tous les débits sont multipliés par ``SCALE`` (millièmes d'unité par seconde)
pour que CP-SAT, qui ne manipule que des entiers, puisse les représenter.

Variables
---------
  X[r]       débit de la recette r (crafts/s × SCALE)
  N[r,m]     nombre de machines de type m affectées à r              (entier)
  S[i]       approvisionnement en ressource brute i (items/s × SCALE)
  O[i]       sortie de l'item cible i (items/s × SCALE)
  L          débit commun « lambda » des cibles (mode max_output, × SCALE)
  B[i,t]     nombre de convoyeurs du palier t portant l'item solide i (entier)

Contraintes
-----------
  (bilan, flot généralisé)  Σ_r g[r,i]·X[r] + S[i]  ≥  Σ_r a[r,i]·X[r] + O[i]          ∀ i
       avec g[r,i] = b[r,i]·(1+prod_r)·(1-loss_i)  (gains et pertes sur l'arc producteur→bus)
  (capacité)                time_r · X[r]  ≤  SCALE · Σ_m speed_m · N[r,m]               ∀ r
  (ressources)              S[i] ≤ SCALE · cap_i
  (parc de machines)        Σ_r N[r,m] ≤ limit_m ;   Σ_{r,m} N[r,m] ≤ limit_total
  (convoyeurs, paliers)     Σ_r g[r,i]·X[r] + S[i] ≤ SCALE · Σ_t cap_t · B[i,t]          ∀ i solide
  (demande, min_machines)   O[i] ≥ SCALE · d_i
  (ratio,   max_output)     O[i] ≥ ratio_i · L

Le coût de transport est une fonction en escalier (non linéaire) du débit : il est linéarisé
par les variables entières B[i,t] (chaque convoyeur apporte une marche de capacité cap_t).
Il en va de même du nombre de machines, fonction en escalier ⌈débit·time/speed⌉.

Objectifs (lexicographiques)
----------------------------
  min_machines : (1) min Σ coût_m·N[r,m] + Σ coût_t·B[i,t]   (2) min Σ S[i] + surplus total
  max_output   : (1) max L                                  (2) min coût   (3) min S + surplus
"""
from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from math import ceil
from typing import Dict, List, Tuple

from .model import Problem, MIN_MACHINES, MAX_OUTPUT

SCALE = 1000
BIG_RATE = 10 ** 5  # borne sup. (items/s) quand une ressource est illimitée


def frac(x: float) -> Fraction:
    return Fraction(str(x)).limit_denominator(10 ** 6)


@dataclass
class Var:
    name: str
    lb: Fraction
    ub: Fraction
    integer: bool          # entier « par nature » (machines, convoyeurs)
    kind: str              # X, N, S, O, L, B


@dataclass
class Constraint:
    name: str
    coeffs: Dict[str, Fraction]
    sense: str             # "<=", ">=", "=="
    rhs: Fraction


@dataclass
class Objective:
    name: str
    sense: str             # "min" | "max"
    coeffs: Dict[str, Fraction]


@dataclass
class LinearModel:
    vars: Dict[str, Var] = field(default_factory=dict)
    cons: List[Constraint] = field(default_factory=list)
    objectives: List[Objective] = field(default_factory=list)
    scale: int = SCALE

    def add_var(self, name, lb, ub, integer, kind):
        self.vars[name] = Var(name, Fraction(lb), Fraction(ub), integer, kind)
        return name

    def add(self, name, coeffs, sense, rhs):
        coeffs = {k: Fraction(v) for k, v in coeffs.items() if v != 0}
        self.cons.append(Constraint(name, coeffs, sense, Fraction(rhs)))


def xname(r): return f"X[{r}]"
def nname(r, m): return f"N[{r},{m}]"
def sname(i): return f"S[{i}]"
def oname(i): return f"O[{i}]"
def bname(i, t): return f"B[{i},{t}]"


def build(problem: Problem, scale: int = SCALE) -> LinearModel:
    problem.validate()
    lm = LinearModel(scale=scale)
    P = problem

    # ---------------------------------------------------------------- variables
    max_speed_ub = {}
    for r in P.recipes.values():
        ms = P.allowed_machines(r)
        n_ub_total = 0
        for m in ms:
            ub = P.max_per_group
            if m.limit is not None:
                ub = min(ub, m.limit)
            if P.machine_limit_total is not None:
                ub = min(ub, P.machine_limit_total)
            lm.add_var(nname(r.name, m.name), 0, ub, True, "N")
            n_ub_total += frac(m.speed) * ub
        x_ub = ceil(scale * n_ub_total / frac(r.time))
        max_speed_ub[r.name] = x_ub
        lm.add_var(xname(r.name), 0, x_ub, False, "X")

    for i, cap in P.supply.items():
        ub = ceil(scale * frac(cap)) if cap is not None else scale * BIG_RATE
        lm.add_var(sname(i), 0, ub, False, "S")

    for i in P.targets:
        lm.add_var(oname(i), 0, scale * BIG_RATE, False, "O")
    if P.mode == MAX_OUTPUT:
        lm.add_var("L", 0, scale * BIG_RATE, False, "L")

    # ---------------------------------------------------------------- bilans (flot généralisé)
    for i in P.items:
        co: Dict[str, Fraction] = {}
        for r in P.producers(i):
            g = frac(r.outputs[i]) * (1 + frac(r.productivity)) * (1 - frac(P.items[i].loss))
            co[xname(r.name)] = co.get(xname(r.name), 0) + g
        for r in P.consumers(i):
            co[xname(r.name)] = co.get(xname(r.name), 0) - frac(r.inputs[i])
        if i in P.supply:
            co[sname(i)] = Fraction(1)
        if i in P.targets:
            co[oname(i)] = Fraction(-1)
        if co:
            lm.add(f"bilan[{i}]", co, ">=", 0)

    # ---------------------------------------------------------------- capacité des machines
    for r in P.recipes.values():
        co = {xname(r.name): frac(r.time)}
        for m in P.allowed_machines(r):
            co[nname(r.name, m.name)] = -scale * frac(m.speed)
        lm.add(f"capacite[{r.name}]", co, "<=", 0)

    # ---------------------------------------------------------------- parc de machines
    for m in P.machines.values():
        if m.limit is None:
            continue
        co = {nname(r.name, m.name): 1 for r in P.recipes.values()
              if nname(r.name, m.name) in lm.vars}
        if co:
            lm.add(f"parc[{m.name}]", co, "<=", m.limit)
    if P.machine_limit_total is not None:
        co = {v.name: 1 for v in lm.vars.values() if v.kind == "N"}
        lm.add("parc_total", co, "<=", P.machine_limit_total)

    # ---------------------------------------------------------------- convoyeurs (paliers)
    belt_vars = []
    if P.belts:
        for i, it in P.items.items():
            if it.fluid:
                continue
            co: Dict[str, Fraction] = {}
            for r in P.producers(i):
                g = frac(r.outputs[i]) * (1 + frac(r.productivity)) * (1 - frac(it.loss))
                co[xname(r.name)] = co.get(xname(r.name), 0) + g
            if i in P.supply:
                co[sname(i)] = Fraction(1)
            if not co:
                continue
            for t in P.belts:
                v = lm.add_var(bname(i, t.name), 0, 10 ** 4, True, "B")
                co[v] = -scale * frac(t.capacity)
                belt_vars.append((v, frac(t.cost)))
            lm.add(f"convoyeurs[{i}]", co, "<=", 0)

    # ---------------------------------------------------------------- cibles
    for i, val in P.targets.items():
        if P.mode == MIN_MACHINES:
            lm.add(f"demande[{i}]", {oname(i): 1}, ">=", ceil(scale * frac(val)))
        else:
            lm.add(f"ratio[{i}]", {oname(i): 1, "L": -frac(val)}, ">=", 0)

    # ---------------------------------------------------------------- objectifs
    cost = {}
    for r in P.recipes.values():
        for m in P.allowed_machines(r):
            cost[nname(r.name, m.name)] = frac(m.cost)
    for v, c in belt_vars:
        cost[v] = c
    # surplus total = Σ_i (production + approvisionnement - consommation - sortie)
    waste: Dict[str, Fraction] = {}
    for c in lm.cons:
        if c.name.startswith("bilan["):
            for k, a in c.coeffs.items():
                waste[k] = waste.get(k, 0) + a
    for i in P.supply:  # on pénalise aussi l'extraction de ressources brutes
        waste[sname(i)] = waste.get(sname(i), 0) + 1
    waste = {k: v for k, v in waste.items() if v != 0}

    if P.mode == MAX_OUTPUT:
        lm.objectives.append(Objective("debit", "max", {"L": Fraction(1)}))
    lm.objectives.append(Objective("cout", "min", cost))
    lm.objectives.append(Objective("ressources+surplus", "min", waste))
    return lm


def extract(problem: Problem, values: Dict[str, float], method: str, status: str,
            integral: bool, scale: int = SCALE) -> "Solution":
    from .model import Solution
    sol = Solution(method=method, status=status, integral=integral)
    for r in problem.recipes.values():
        sol.rates[r.name] = values.get(xname(r.name), 0.0) / scale
        d = {}
        for m in problem.allowed_machines(r):
            n = values.get(nname(r.name, m.name), 0.0)
            if n > 1e-9:
                d[m.name] = round(n) if integral else n
        if d:
            sol.machines[r.name] = d
    for i in problem.supply:
        sol.supply[i] = values.get(sname(i), 0.0) / scale
    for i in problem.targets:
        sol.outputs[i] = values.get(oname(i), 0.0) / scale
    if problem.belts:
        for i in problem.items:
            d = {}
            for t in problem.belts:
                n = values.get(bname(i, t.name), 0.0)
                if n > 1e-9:
                    d[t.name] = round(n) if integral else n
            if d:
                sol.belts[i] = d
    return sol
