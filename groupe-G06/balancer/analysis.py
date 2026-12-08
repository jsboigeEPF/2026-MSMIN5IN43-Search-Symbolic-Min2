"""Détection et classement des goulots d'étranglement.

Pour chaque élément limitant e (un groupe de machines affecté à une recette, ou une ressource
brute plafonnée) on calcule par PL la **capacité isolée** λ_e : le débit maximal que la ligne
atteindrait si *seul* e était limité (tous les autres groupes peuvent recevoir autant de
machines que nécessaire, les autres ressources sont illimitées, les ratios entre cibles sont
conservés et les pertes/gains sont pris en compte).

  * la **marge** de e vaut λ_e / λ_actuel − 1 (λ_actuel = 1 en mode demande) ;
  * e est un **goulot** si sa marge est (quasi) nulle : c'est lui qui borne le débit ;
  * le goulot principal est l'élément de plus petite capacité isolée.

On rapporte aussi l'utilisation (planifiée ou mesurée par la simulation) de chaque groupe.
Cette définition reste valable quand plusieurs groupes saturent simultanément, cas où
l'ajout d'une machine à un seul groupe ne change rien (co-goulots).
"""
from __future__ import annotations

import copy
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Dict, Optional

from .formulation import BIG_RATE, SCALE, build, nname, sname
from .model import Problem, Solution, utilization, MAX_OUTPUT, MIN_MACHINES


@dataclass
class BottleneckReport:
    utilization: Dict[str, float]
    current_rate: float                                       # λ actuel (×demande ou ×ratio)
    isolated: Dict[str, float] = field(default_factory=dict)  # élément -> λ_e
    tol: float = 1e-3

    def margin(self, key: str) -> float:
        return self.isolated[key] / self.current_rate - 1 if self.current_rate > 0 else float("inf")

    def bottlenecks(self):
        return {k for k in self.isolated if self.margin(k) <= self.tol}

    def ranking(self):
        return sorted(self.isolated, key=lambda k: self.isolated[k])


def _isolated_rate(problem: Problem, sol: Solution, element: str) -> float:
    from .solvers import _solve_mp
    p = copy.deepcopy(problem)
    if p.mode == MIN_MACHINES:
        p.mode = MAX_OUTPUT     # les demandes deviennent des ratios : λ = 1 <=> demande satisfaite
    p.machine_limit_total = None
    for m in p.machines.values():
        m.limit = None
    lm = build(p)
    lm.cons = [c for c in lm.cons if not c.name.startswith("parc") and not c.name.startswith("convoyeurs")]
    for r in p.recipes.values():
        for m in p.allowed_machines(r):
            v = lm.vars[nname(r.name, m.name)]
            if r.name == element:
                v.lb = v.ub = Fraction(sol.machines.get(r.name, {}).get(m.name, 0)).limit_denominator(10 ** 6)
            else:
                v.lb, v.ub = Fraction(0), Fraction(10 ** 6)
    for r in p.recipes.values():   # relâche les bornes de débit dérivées du parc
        lm.vars[f"X[{r.name}]"].ub = Fraction(SCALE * BIG_RATE)
    for i, cap in problem.supply.items():
        v = lm.vars[sname(i)]
        if element == f"ressource:{i}" and cap is not None:
            v.ub = Fraction(cap * SCALE).limit_denominator(10 ** 6)
        else:
            v.ub = Fraction(SCALE * BIG_RATE)
    lm.objectives = [o for o in lm.objectives if o.name == "debit"]
    s = _solve_mp(p, "GLOP", relax=True, time_limit=10, lm=lm)
    return s.objectives.get("debit", 0.0) if s.feasible else 0.0


def analyze(problem: Problem, sol: Solution,
            measured_util: Optional[Dict[str, float]] = None) -> BottleneckReport:
    util = measured_util or utilization(problem, sol)
    used = {r: u for r, u in util.items() if sol.machines.get(r)}
    if problem.mode == MIN_MACHINES:
        current = min(sol.outputs.get(i, 0.0) / d for i, d in problem.targets.items())
    else:
        current = min(sol.outputs.get(i, 0.0) / r for i, r in problem.targets.items())
    rep = BottleneckReport(utilization=used, current_rate=current)
    if not sol.feasible:
        return rep
    for rn in sol.machines:
        if sol.rates.get(rn, 0.0) > 1e-9:
            rep.isolated[rn] = _isolated_rate(problem, sol, rn)
    for i, cap in problem.supply.items():
        if cap is not None:
            rep.isolated[f"ressource:{i}"] = _isolated_rate(problem, sol, f"ressource:{i}")
    return rep
