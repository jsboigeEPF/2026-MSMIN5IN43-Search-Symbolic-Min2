"""Baselines simples : la méthode du « calculateur Factorio » + arrondi au supérieur.

* ``min_machines`` : on remonte l'arbre depuis les cibles. Pour chaque item on choisit une
  recette productrice fixe (la première, règle métier), on calcule le débit de recette
  nécessaire, on propage aux entrées, puis chaque groupe reçoit ⌈besoin⌉ machines du type
  le plus rapide encore disponible. Les sous-produits sont jetés (aucune optimisation).
* ``max_output`` : on calcule le plan pour un débit unitaire, puis on cherche par dichotomie
  le plus grand débit λ dont le plan arrondi respecte le parc de machines et les ressources.
"""
from __future__ import annotations

import time
from math import ceil
from typing import Dict, Optional

from .model import Problem, Solution, MIN_MACHINES

EPS = 1e-9


def _choose_recipe(problem: Problem, item: str):
    prods = problem.producers(item)
    if not prods:
        return None
    # règle métier : recette « principale » = celle dont l'item est la seule sortie, sinon la 1re
    single = [r for r in prods if len(r.outputs) == 1]
    return (single or prods)[0]


def unit_plan(problem: Problem, demand: Dict[str, float]) -> Optional[Dict[str, float]]:
    """Débits de recettes (crafts/s) pour satisfaire ``demand`` par propagation descendante.

    Itère jusqu'à stabilisation (gère les DAG où un item intermédiaire est partagé).
    Retourne None si un cycle empêche la convergence.
    """
    rates: Dict[str, float] = {}
    supply: Dict[str, float] = {}
    for _ in range(200):
        need = dict(demand)
        for rn, x in rates.items():
            for it, a in problem.recipes[rn].inputs.items():
                need[it] = need.get(it, 0.0) + a * x
        new_rates, new_supply = {}, {}
        for it, q in need.items():
            if q <= EPS:
                continue
            r = _choose_recipe(problem, it)
            if r is None or it in problem.supply:   # ressource brute
                new_supply[it] = new_supply.get(it, 0.0) + q
                continue
            new_rates[r.name] = max(new_rates.get(r.name, 0.0), q / problem.gain(r, it))
        if all(abs(new_rates.get(k, 0) - rates.get(k, 0)) < 1e-12 for k in set(new_rates) | set(rates)):
            rates, supply = new_rates, new_supply
            return {"rates": rates, "supply": supply}  # type: ignore[return-value]
        rates, supply = new_rates, new_supply
    return None


def _assign_machines(problem: Problem, rates: Dict[str, float]) -> Optional[Dict[str, Dict[str, int]]]:
    """Affecte ⌈besoin⌉ machines par groupe, type par type.

    En mode min_machines on prend d'abord le type au meilleur rapport coût/vitesse ;
    en mode max_output (parc limité) d'abord le plus rapide, pour économiser les machines.
    """
    if problem.mode == MIN_MACHINES:
        order = lambda m: (m.cost / m.speed, -m.speed)
    else:
        order = lambda m: (-m.speed, m.cost)
    left = {m.name: (m.limit if m.limit is not None else 10 ** 9) for m in problem.machines.values()}
    total_left = problem.machine_limit_total if problem.machine_limit_total is not None else 10 ** 9
    out: Dict[str, Dict[str, int]] = {}
    for rn, x in sorted(rates.items(), key=lambda kv: -kv[1] * problem.recipes[kv[0]].time):
        r = problem.recipes[rn]
        work = x * r.time  # « vitesse × machines » nécessaire
        d: Dict[str, int] = {}
        for m in sorted(problem.allowed_machines(r), key=order):
            if work <= EPS:
                break
            n = min(ceil(work / m.speed - 1e-9), left[m.name], total_left)
            if n <= 0:
                continue
            d[m.name] = n
            left[m.name] -= n
            total_left -= n
            work -= n * m.speed
        if work > EPS:
            return None
        if d:
            out[rn] = d
    return out


def _make_solution(problem, plan, machines, outputs, t0, status="FEASIBLE") -> Solution:
    sol = Solution(method="baseline", status=status, integral=True)
    sol.rates = {r: plan["rates"].get(r, 0.0) for r in problem.recipes}
    sol.machines = machines
    sol.supply = {i: plan["supply"].get(i, 0.0) for i in problem.supply}
    sol.outputs = outputs
    if problem.belts:
        prod: Dict[str, float] = {}
        for r in problem.recipes.values():
            for it in r.outputs:
                prod[it] = prod.get(it, 0.0) + problem.gain(r, it) * sol.rates[r.name]
        for it, q in sol.supply.items():
            prod[it] = prod.get(it, 0.0) + q
        cheapest = min(problem.belts, key=lambda b: b.cost / b.capacity)
        for it, q in prod.items():
            if q > EPS and not problem.items[it].fluid:
                sol.belts[it] = {cheapest.name: ceil(q / cheapest.capacity - 1e-9)}
    sol.solve_time = time.perf_counter() - t0
    sol.objectives = {"cout": sol.machine_cost(problem), "machines": sol.total_machines()}
    return sol


def _supply_ok(problem, plan) -> bool:
    for it, q in plan["supply"].items():
        cap = problem.supply.get(it)
        if cap is not None and q > cap + 1e-9:
            return False
    return True


def solve_baseline(problem: Problem) -> Solution:
    t0 = time.perf_counter()
    if problem.mode == MIN_MACHINES:
        plan = unit_plan(problem, dict(problem.targets))
        if plan is None or not _supply_ok(problem, plan):
            return Solution(method="baseline", status="INFEASIBLE")
        machines = _assign_machines(problem, plan["rates"])
        if machines is None:
            return Solution(method="baseline", status="INFEASIBLE")
        return _make_solution(problem, plan, machines, dict(problem.targets), t0)

    # max_output : dichotomie sur λ
    def attempt(lam):
        plan = unit_plan(problem, {i: lam * v for i, v in problem.targets.items()})
        if plan is None or not _supply_ok(problem, plan):
            return None
        m = _assign_machines(problem, plan["rates"])
        return None if m is None else (plan, m)

    lo, hi = 0.0, 1.0
    while attempt(hi) is not None and hi < 1e6:
        lo, hi = hi, hi * 2
    best = attempt(lo) if lo > 0 else None
    for _ in range(60):
        mid = (lo + hi) / 2
        res = attempt(mid)
        if res is not None:
            lo, best = mid, res
        else:
            hi = mid
    if best is None:
        return Solution(method="baseline", status="INFEASIBLE")
    plan, machines = best
    sol = _make_solution(problem, plan, machines, {i: lo * v for i, v in problem.targets.items()}, t0)
    sol.objectives["debit"] = lo
    return sol
