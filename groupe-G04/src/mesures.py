

import time

from z3 import Solver, SolverFor, String
from src.generateur import enumerer


def comparer_solveurs(module, n=20, timeout_ms=10000):
    resultats = {}
    for nom, fabrique in [('Solver()', Solver), ("SolverFor('QF_SLIA')", lambda: SolverFor('QF_SLIA'))]:
        s = String('s')
        t0 =time.perf_counter()
        modeles = enumerer(s, module.spec(s), n, timeout_ms, fabrique())
        resultats[nom] = (len(modeles), time.perf_counter() - t0)
    return resultats