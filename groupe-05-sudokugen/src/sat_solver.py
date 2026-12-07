from itertools import combinations
from functools import lru_cache

UNITS = [[9 * r + c for c in range(9)] for r in range(9)] + [[9 * r + c for r in range(9)] for c in range(9)] + [
    [9 * r + c for r in range(br, br + 3) for c in range(bc, bc + 3)] for br in (0, 3, 6) for bc in (0, 3, 6)]
DIGITS = set(range(1, 10))


def var(i, d): return 9 * i + d


def valid_solution(s):
    return len(s) == 81 and all({s[i] for i in u} == DIGITS for u in UNITS)


def validate(p):
    if len(p) != 81 or any(type(d) != int or not 0 <= d <= 9 for d in p): raise ValueError('81 entiers de 0 à 9 attendus')

@lru_cache(maxsize=1)
def clauses():
    groups = [[var(i, d) for d in range(1, 10)] for i in range(81)]
    groups += [[var(i, d) for i in u] for u in UNITS for d in range(1, 10)]
    return [c for g in groups for c in [g] + [[-a, -b] for a, b in combinations(g, 2)]]


class SAT:
    def __init__(self, solution):
        if not valid_solution(solution): raise ValueError('Solution complète invalide')
        self.solution = list(solution)
        self.block = [-var(i, d) for i, d in enumerate(solution)]

        try:
            from pysat.solvers import Minisat22
            self.solver = Minisat22(bootstrap_with=clauses() + [self.block])
            self.backend = 'MiniSat22'
        except ImportError:
            self.solver = _Z3(clauses() + [self.block])
            self.backend = 'Z3 C (CNF)'

    def unique(self, puzzle):
        validate(puzzle)

        if any(d and d != self.solution[i] for i, d in enumerate(puzzle)): raise ValueError(
            'Indices incompatibles avec la solution témoin')

        return not self.solver.solve(assumptions=[var(i, d) for i, d in enumerate(puzzle) if d])

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.solver.delete()


class _Z3:
    """Secours Linux : même CNF, bibliothèque système libz3, sans module Python."""

    def __init__(self, cnf):
        import ctypes as c
        from ctypes.util import find_library
        path = find_library('z3')
        if not path: raise ImportError('Installer python-sat : pip install python-sat')
        self.z = c.CDLL(path)
        P = c.c_void_p
        I = c.c_int
        S = c.c_char_p

        def bind(n, r, *a):
            f = getattr(self.z, n)
            f.restype = r
            f.argtypes = list(a)
            return f

        cfg = bind('Z3_mk_config', P)()
        self.ctx = bind('Z3_mk_context', P, P)(cfg)
        bind('Z3_del_config', None, P)(cfg)
        self.s = bind('Z3_mk_solver', P, P)(self.ctx)
        bind('Z3_solver_inc_ref', None, P, P)(self.ctx, self.s)
        self.load = bind('Z3_solver_from_string', None, P, P, S)
        self.push = bind('Z3_solver_push', None, P, P)
        self.pop = bind('Z3_solver_pop', None, P, P, c.c_uint)
        self.check = bind('Z3_solver_check', I, P, P)
        self.dec = bind('Z3_solver_dec_ref', None, P, P)
        self.close = bind('Z3_del_context', None, P)
        self.decls = '\n'.join(f'(declare-const x{i} Bool)' for i in range(1, 730))

        def lit(v): return f'x{v}' if v > 0 else f'(not x{-v})'

        self.load(self.ctx, self.s,
                  (self.decls + '\n' + '\n'.join('(assert (or ' + ' '.join(map(lit, k)) + '))' for k in cnf)).encode())

    def solve(self, assumptions):
        self.push(self.ctx, self.s)
        try:
            self.load(self.ctx, self.s, ('\n'.join(f'(assert x{v})' for v in assumptions)).encode())
            result = self.check(self.ctx, self.s)
            if result == 0: raise RuntimeError('SAT inconnu')
            return result == 1
        finally:
            self.pop(self.ctx, self.s, 1)

    def delete(self):
        self.dec(self.ctx, self.s); self.close(self.ctx)
