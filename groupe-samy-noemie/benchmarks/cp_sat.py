"""Translate the same finite-domain problem for CP-SAT."""

from itertools import product

from csp.constraints import AllDifferent, BinaryConstraint, SumEquals
from csp.solver import Status


def build(problem, cp):
    model = cp.CpModel()
    variables = {}
    for name, values in problem.domains.items():
        if values:
            variables[name] = model.new_int_var_from_domain(cp.Domain.from_values(values), name)
        else:
            variables[name] = model.new_int_var(0, 0, name)
            model.add_bool_or([])
    for constraint in problem.constraints:
        scope = [variables[name] for name in constraint.scope]
        if isinstance(constraint, BinaryConstraint):
            tuples = [
                (x, y) for x, y in product(*(problem.domains[name] for name in constraint.scope))
                if constraint.predicate(x, y)
            ]
            model.add_allowed_assignments(scope, tuples)
        elif isinstance(constraint, AllDifferent):
            model.add_all_different(scope)
        elif isinstance(constraint, SumEquals):
            model.add(sum(scope) == constraint.target)
    return model, variables


def outcome(cp, solver, status, variables):
    if status in (cp.FEASIBLE, cp.OPTIMAL):
        return Status.SAT, {name: solver.value(var) for name, var in variables.items()}
    if status == cp.INFEASIBLE:
        return Status.UNSAT, None
    if status == cp.UNKNOWN:
        return Status.TIMEOUT, None
    raise RuntimeError(f"CP-SAT returned {solver.status_name(status)}")
