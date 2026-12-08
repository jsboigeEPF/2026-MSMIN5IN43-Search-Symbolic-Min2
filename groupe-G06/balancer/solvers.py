"""Traduction du :class:`LinearModel` vers OR-Tools : CP-SAT, GLOP (PL continue) et SCIP (PLNE).

Les objectifs sont optimisés de façon lexicographique : après chaque phase, la valeur optimale
est figée par une contrainte puis la phase suivante est résolue.
"""
from __future__ import annotations

import time
from fractions import Fraction
from math import lcm
from typing import Dict, Optional

from ortools.linear_solver import pywraplp
from ortools.sat.python import cp_model

from .formulation import LinearModel, build, extract
from .model import Problem, Solution


# ============================================================================ CP-SAT
def _int_row(coeffs: Dict[str, Fraction], rhs: Fraction = Fraction(0)):
    """Multiplie une ligne par le PPCM des dénominateurs pour obtenir des entiers."""
    d = 1
    for c in list(coeffs.values()) + [rhs]:
        d = lcm(d, c.denominator)
    return {k: int(v * d) for k, v in coeffs.items()}, int(rhs * d)


def solve_cpsat(problem: Problem, time_limit: float = 30.0, workers: int = 8,
                lm: Optional[LinearModel] = None, scale: Optional[int] = None) -> Solution:
    """Résolution exacte en nombres entiers.

    CP-SAT ne manipule que des entiers : les débits sont discrétisés au pas 1/``scale``.
    Par défaut l'échelle est choisie automatiquement (:func:`auto_scale`) pour que le plus
    petit débit utile de la relaxation continue soit représenté avec ~4 chiffres significatifs.
    """
    if lm is None:
        lm = build(problem, scale or auto_scale(problem))
    t0 = time.perf_counter()
    model = cp_model.CpModel()
    v = {}
    for name, var in lm.vars.items():
        v[name] = model.NewIntVar(int(var.lb), int(var.ub), name)
    for c in lm.cons:
        co, rhs = _int_row(c.coeffs, c.rhs)
        expr = sum(a * v[k] for k, a in co.items())
        if c.sense == "<=":
            model.Add(expr <= rhs)
        elif c.sense == ">=":
            model.Add(expr >= rhs)
        else:
            model.Add(expr == rhs)

    status_name, values = "UNKNOWN", {}
    for obj in lm.objectives:
        co, _ = _int_row(obj.coeffs)
        expr = sum(a * v[k] for k, a in co.items())
        if obj.sense == "max":
            model.Maximize(expr)
        else:
            model.Minimize(expr)
        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = max(1.0, time_limit / len(lm.objectives))
        solver.parameters.num_workers = workers
        solver.parameters.random_seed = 0
        st = solver.Solve(model)
        if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            if not values:
                status_name = solver.StatusName(st)
            break
        phase_status = solver.StatusName(st)
        status_name = phase_status if status_name in ("UNKNOWN", "OPTIMAL") else status_name
        values = {k: float(solver.Value(x)) for k, x in v.items()}
        best = int(round(solver.ObjectiveValue()))
        # on fige la valeur atteinte (≥ pour max, ≤ pour min) et on garde l'indice de départ
        if obj.sense == "max":
            model.Add(expr >= best)
        else:
            model.Add(expr <= best)
        model.ClearHints()
        for k, x in v.items():
            model.AddHint(x, solver.Value(x))

    sol = extract(problem, values, "cpsat", status_name, integral=True, scale=lm.scale)
    sol.solve_time = time.perf_counter() - t0
    _fill_objectives(problem, lm, values, sol)
    return sol


def auto_scale(problem: Problem, digits: int = 4, lo: int = 1_000, hi: int = 1_000_000) -> int:
    """Puissance de 10 telle que le débit de sortie de la PL vaille ≥ 10^digits unités.

    Trop grande, l'échelle ralentit CP-SAT (domaines immenses) ; trop petite, la
    discrétisation coûte du débit. On se cale donc sur la grandeur qui compte : la sortie.
    """
    from math import ceil, log10
    rel = solve_lp(problem, time_limit=5)
    vals = [v for v in rel.outputs.values() if v > 1e-9]
    if not rel.feasible or not vals:
        return 10_000
    s = 10 ** ceil(log10(10 ** digits / min(vals)))
    return int(min(hi, max(lo, s)))


# ============================================================================ pywraplp
def _solve_mp(problem: Problem, backend: str, relax: bool, time_limit: float,
              lm: Optional[LinearModel] = None) -> Solution:
    lm = lm or build(problem)
    t0 = time.perf_counter()
    solver = pywraplp.Solver.CreateSolver(backend)
    if solver is None:
        raise RuntimeError(f"solveur {backend} indisponible")
    solver.SetTimeLimit(int(time_limit * 1000))
    inf = solver.infinity()
    v = {}
    for name, var in lm.vars.items():
        if var.integer and not relax:
            v[name] = solver.IntVar(float(var.lb), float(var.ub), name)
        else:
            v[name] = solver.NumVar(float(var.lb), float(var.ub), name)
    cons = {}
    for c in lm.cons:
        lo, hi = -inf, inf
        if c.sense in ("<=", "=="):
            hi = float(c.rhs)
        if c.sense in (">=", "=="):
            lo = float(c.rhs)
        ct = solver.Constraint(lo, hi, c.name)
        for k, a in c.coeffs.items():
            ct.SetCoefficient(v[k], float(a))
        cons[c.name] = ct

    status_name, values = "UNKNOWN", {}
    duals: Dict[str, float] = {}
    names = {pywraplp.Solver.OPTIMAL: "OPTIMAL", pywraplp.Solver.FEASIBLE: "FEASIBLE",
             pywraplp.Solver.INFEASIBLE: "INFEASIBLE", pywraplp.Solver.UNBOUNDED: "UNBOUNDED",
             pywraplp.Solver.ABNORMAL: "ABNORMAL", pywraplp.Solver.NOT_SOLVED: "NOT_SOLVED"}
    for idx, obj in enumerate(lm.objectives):
        o = solver.Objective()
        o.Clear()
        for k, a in obj.coeffs.items():
            o.SetCoefficient(v[k], float(a))
        if obj.sense == "max":
            o.SetMaximization()
        else:
            o.SetMinimization()
        st = solver.Solve()
        if st not in (pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE):
            if not values:
                status_name = names.get(st, str(st))
            break
        status_name = names[st] if status_name in ("UNKNOWN", "OPTIMAL") else status_name
        values = {k: x.solution_value() for k, x in v.items()}
        if idx == 0 and relax:
            duals = {n: ct.dual_value() for n, ct in cons.items()}
        best = o.Value()
        tol = 1e-7 * max(1.0, abs(best))
        ct = solver.Constraint(best - tol if obj.sense == "max" else -inf,
                               best + tol if obj.sense == "min" else inf, f"lex_{obj.name}")
        for k, a in obj.coeffs.items():
            ct.SetCoefficient(v[k], float(a))

    method = "glop" if backend == "GLOP" else backend.lower()
    sol = extract(problem, values, method, status_name, integral=not relax, scale=lm.scale)
    sol.solve_time = time.perf_counter() - t0
    _fill_objectives(problem, lm, values, sol)
    sol.duals = duals  # type: ignore[attr-defined]  (prix duaux de la 1re phase, GLOP)
    return sol


def solve_lp(problem: Problem, time_limit: float = 30.0, lm=None) -> Solution:
    """Relaxation continue (GLOP) : ratios idéaux, machines fractionnaires, borne de référence."""
    return _solve_mp(problem, "GLOP", relax=True, time_limit=time_limit, lm=lm)


def solve_mip(problem: Problem, time_limit: float = 30.0, lm=None) -> Solution:
    """PLNE avec SCIP (machines et convoyeurs entiers, débits continus)."""
    return _solve_mp(problem, "SCIP", relax=False, time_limit=time_limit, lm=lm)


def _fill_objectives(problem: Problem, lm: LinearModel, values: Dict[str, float], sol: Solution):
    if not values:
        return
    sol.objectives["cout"] = sol.machine_cost(problem)
    sol.objectives["machines"] = sol.total_machines()
    if "L" in lm.vars:
        sol.objectives["debit"] = values.get("L", 0.0) / lm.scale


SOLVERS = {"cpsat": solve_cpsat, "glop": solve_lp, "scip": solve_mip}
