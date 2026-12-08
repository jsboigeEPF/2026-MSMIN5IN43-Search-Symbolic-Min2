"""Encodage de Tseitin et appels SAT (bibliothèque PySAT, solveur CaDiCaL/Glucose).

Utilisé à deux endroits :
* décider si une formule (déjà simplifiée) est valide / insatisfiable lorsque
  trop de variables restent indécises pour une énumération exhaustive ;
* calculer les modèles à deux valeurs d'un ADF (encodage direct s ↔ φ_s).
"""
from __future__ import annotations

from typing import Dict, Iterator, List, Tuple

from pysat.solvers import Solver

from .formula import And, Const, Formula, Iff, Imp, Not, Or, Var, Xor

SOLVER_NAME = "g4"  # Glucose 4 : disponible dans toutes les roues PySAT


class CNFBuilder:
    """Accumule des clauses DIMACS et attribue les numéros de variables."""

    def __init__(self) -> None:
        self.clauses: List[List[int]] = []
        self.var_ids: Dict[str, int] = {}
        self.top = 0

    def new_var(self) -> int:
        self.top += 1
        return self.top

    def var(self, name: str) -> int:
        if name not in self.var_ids:
            self.var_ids[name] = self.new_var()
        return self.var_ids[name]

    def encode(self, f: Formula) -> int:
        """Retourne un littéral équivalent à ``f`` (transformation de Tseitin)."""
        if isinstance(f, Var):
            return self.var(f.name)
        if isinstance(f, Const):
            x = self.new_var()
            self.clauses.append([x if f.value else -x])
            return x
        if isinstance(f, Not):
            return -self.encode(f.operand)
        if isinstance(f, (And, Or)):
            lits = [self.encode(o) for o in f.operands]
            x = self.new_var()
            if isinstance(f, And):  # x ↔ ∧ l_i
                for l in lits:
                    self.clauses.append([-x, l])
                self.clauses.append([x] + [-l for l in lits])
            else:  # x ↔ ∨ l_i
                for l in lits:
                    self.clauses.append([x, -l])
                self.clauses.append([-x] + lits)
            return x
        if isinstance(f, Imp):
            return self.encode(Or((Not(f.left), f.right)))
        if isinstance(f, (Iff, Xor)):
            a, b = self.encode(f.left), self.encode(f.right)
            x = self.new_var()  # x ↔ (a ↔ b)
            self.clauses += [[-x, -a, b], [-x, a, -b], [x, a, b], [x, -a, -b]]
            return -x if isinstance(f, Xor) else x
        raise TypeError(f"Formule inconnue : {f!r}")  # pragma: no cover


def satisfiable(f: Formula) -> bool:
    """La formule a-t-elle un modèle ?"""
    b = CNFBuilder()
    root = b.encode(f)
    with Solver(name=SOLVER_NAME, bootstrap_with=b.clauses) as s:
        return s.solve(assumptions=[root])


def two_valued_models_sat(adf) -> Iterator[Tuple[bool, ...]]:
    """Énumère les modèles à deux valeurs : v(s) = v(φ_s) pour tout s.

    Encodage : pour chaque argument s, la variable x_s et la contrainte
    x_s ↔ Tseitin(φ_s) ; chaque modèle trouvé est bloqué par une clause.
    """
    b = CNFBuilder()
    xs = [b.var(a) for a in adf.arguments]
    for a, x in zip(adf.arguments, xs):
        r = b.encode(adf.condition(a))
        b.clauses += [[-x, r], [x, -r]]
    with Solver(name=SOLVER_NAME, bootstrap_with=b.clauses) as s:
        while s.solve():
            model = set(l for l in s.get_model() if abs(l) <= b.top)
            values = tuple(x in model for x in xs)
            yield values
            s.add_clause([-x if val else x for x, val in zip(xs, values)])
