"""
Projet D4 : ASP (Clingo) vs CP-SAT (OR-Tools)
Deux problemes :
  1. Selection de projets sous budget (optimisation, #maximize)
  2. Emploi du temps d'examens sans conflit, nombre de creneaux minimal (#minimize)
Pour chaque probleme : baseline gloutonne, ASP, CP-SAT, et un verificateur
independant qui recompte les contraintes violees.
Donnees : instances synthetiques generees avec une graine (reproductible).
"""
import random
import time

import clingo
from ortools.sat.python import cp_model

TIME_LIMIT = 10  # secondes par solveur


# ============================================================
# Generateurs d'instances (synthetiques, reproductibles)
# ============================================================
def gen_projects(n, seed=1):
    rnd = random.Random(seed)
    projects = [(i, rnd.randint(5, 30), rnd.randint(10, 60)) for i in range(1, n + 1)]
    budget = sum(c for _, c, _ in projects) // 3
    conflicts = set()
    while len(conflicts) < n // 2:
        a, b = rnd.sample(range(1, n + 1), 2)
        conflicts.add((min(a, b), max(a, b)))
    return projects, budget, sorted(conflicts)


def gen_exams(n, p=0.2, seed=1):
    rnd = random.Random(seed)
    courses = list(range(1, n + 1))
    conflicts = [(a, b) for a in courses for b in courses if a < b and rnd.random() < p]
    return courses, conflicts


# ============================================================
# Verificateurs independants (recomptent les contraintes violees)
# ============================================================
def verify_projects(selected, projects, budget, conflicts):
    sel = set(selected)
    cost = sum(c for i, c, _ in projects if i in sel)
    value = sum(v for i, _, v in projects if i in sel)
    violations = (1 if cost > budget else 0)
    violations += sum(1 for a, b in conflicts if a in sel and b in sel)
    return violations, value


def verify_exams(assign, courses, conflicts):
    violations = sum(1 for c in courses if c not in assign)
    violations += sum(1 for a, b in conflicts
                      if a in assign and b in assign and assign[a] == assign[b])
    return violations, len(set(assign.values()))


# ============================================================
# Baselines gloutonnes
# ============================================================
def greedy_projects(projects, budget, conflicts):
    bad = {}
    for a, b in conflicts:
        bad.setdefault(a, set()).add(b)
        bad.setdefault(b, set()).add(a)
    chosen, spent = [], 0
    for i, c, v in sorted(projects, key=lambda p: p[2] / p[1], reverse=True):
        if spent + c <= budget and not (bad.get(i, set()) & set(chosen)):
            chosen.append(i)
            spent += c
    return chosen


def greedy_exams(courses, conflicts):
    adj = {c: set() for c in courses}
    for a, b in conflicts:
        adj[a].add(b)
        adj[b].add(a)
    assign = {}
    for c in sorted(courses, key=lambda x: len(adj[x]), reverse=True):
        used = {assign[n] for n in adj[c] if n in assign}
        s = 1
        while s in used:
            s += 1
        assign[c] = s
    return assign


# ============================================================
# ASP (Clingo)
# ============================================================
def run_clingo(program):
    """Lance Clingo en optimisation, renvoie (atomes du dernier modele, optimal?)."""
    ctl = clingo.Control(["--opt-mode=opt", "--warn=none"])
    ctl.add("base", [], program)
    ctl.ground([("base", [])])
    out = {"atoms": [], "optimal": False}

    def on_model(m):
        out["atoms"] = list(m.symbols(shown=True))

    with ctl.solve(on_model=on_model, async_=True) as h:
        h.wait(TIME_LIMIT)
        h.cancel()
        res = h.get()
    out["optimal"] = bool(res.exhausted) and not res.interrupted
    return out


ASP_PROJECTS = """
{ select(P) : project(P) }.
:- #sum { C,P : select(P), cost(P,C) } > B, budget(B).
:- conflict(P,Q), select(P), select(Q).
#maximize { V,P : select(P), value(P,V) }.
#show select/1.
"""

ASP_EXAMS = """
slot(1..K) :- maxslots(K).
1 { assign(C,S) : slot(S) } 1 :- course(C).
:- conflict(A,B), assign(A,S), assign(B,S).
used(S) :- assign(_,S).
#minimize { 1,S : used(S) }.
#show assign/2.
"""


def asp_projects(projects, budget, conflicts):
    facts = []
    for i, c, v in projects:
        facts.append(f"project({i}). cost({i},{c}). value({i},{v}).")
    facts.append(f"budget({budget}).")
    facts += [f"conflict({a},{b})." for a, b in conflicts]
    out = run_clingo("\n".join(facts) + ASP_PROJECTS)
    return [s.arguments[0].number for s in out["atoms"]], out["optimal"]


def asp_exams(courses, conflicts, maxslots):
    facts = [f"course({c})." for c in courses]
    facts += [f"conflict({a},{b})." for a, b in conflicts]
    facts.append(f"maxslots({maxslots}).")
    out = run_clingo("\n".join(facts) + ASP_EXAMS)
    assign = {s.arguments[0].number: s.arguments[1].number for s in out["atoms"]}
    return assign, out["optimal"]


# ============================================================
# CP-SAT (OR-Tools)
# ============================================================
def cpsat_projects(projects, budget, conflicts):
    m = cp_model.CpModel()
    x = {i: m.NewBoolVar(f"x{i}") for i, _, _ in projects}
    m.Add(sum(c * x[i] for i, c, _ in projects) <= budget)
    for a, b in conflicts:
        m.AddBoolOr([x[a].Not(), x[b].Not()])
    m.Maximize(sum(v * x[i] for i, _, v in projects))
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = TIME_LIMIT
    st = s.Solve(m)
    chosen = [i for i, _, _ in projects if s.Value(x[i])]
    return chosen, st == cp_model.OPTIMAL


def cpsat_exams(courses, conflicts, maxslots):
    m = cp_model.CpModel()
    slots = range(1, maxslots + 1)
    y = {(c, s): m.NewBoolVar(f"y{c}_{s}") for c in courses for s in slots}
    u = {s: m.NewBoolVar(f"u{s}") for s in slots}
    for c in courses:
        m.AddExactlyOne(y[c, s] for s in slots)
        for s in slots:
            m.AddImplication(y[c, s], u[s])
    for a, b in conflicts:
        for s in slots:
            m.AddBoolOr([y[a, s].Not(), y[b, s].Not()])
    m.Minimize(sum(u.values()))
    sol = cp_model.CpSolver()
    sol.parameters.max_time_in_seconds = TIME_LIMIT
    st = sol.Solve(m)
    assign = {c: s for c in courses for s in slots if sol.Value(y[c, s])}
    return assign, st == cp_model.OPTIMAL


# ============================================================
# Experiences
# ============================================================
def timed(f, *args):
    t = time.perf_counter()
    res = f(*args)
    return res, time.perf_counter() - t


def row(name, viol, score, optimal, t):
    opt = "oui" if optimal else ("-" if optimal is None else "non")
    print(f"  {name:<10} violations={viol}  score={score:<5} optimal={opt:<4} temps={t:.3f}s")


def exp_projects():
    print("\n=== PROBLEME 1 : selection de projets sous budget (maximiser la valeur) ===")
    for n in (15, 30, 45):
        projects, budget, conflicts = gen_projects(n)
        print(f"\nInstance n={n} projets, budget={budget}, {len(conflicts)} conflits")
        g, t = timed(greedy_projects, projects, budget, conflicts)
        v, s = verify_projects(g, projects, budget, conflicts)
        row("Glouton", v, s, None, t)
        (a, opt), t = timed(asp_projects, projects, budget, conflicts)
        v, s = verify_projects(a, projects, budget, conflicts)
        row("ASP", v, s, opt, t)
        (c, opt), t = timed(cpsat_projects, projects, budget, conflicts)
        v, s = verify_projects(c, projects, budget, conflicts)
        row("CP-SAT", v, s, opt, t)


def exp_exams():
    print("\n=== PROBLEME 2 : emploi du temps d'examens (minimiser le nb de creneaux) ===")
    for n in (15, 25, 40):
        courses, conflicts = gen_exams(n)
        g, t = timed(greedy_exams, courses, conflicts)
        v, s = verify_exams(g, courses, conflicts)
        maxslots = s  # le glouton donne une borne superieure
        print(f"\nInstance n={n} cours, {len(conflicts)} conflits")
        row("Glouton", v, s, None, t)
        (a, opt), t = timed(asp_exams, courses, conflicts, maxslots)
        v, s = verify_exams(a, courses, conflicts)
        row("ASP", v, s, opt, t)
        (c, opt), t = timed(cpsat_exams, courses, conflicts, maxslots)
        v, s = verify_exams(c, courses, conflicts)
        row("CP-SAT", v, s, opt, t)


if __name__ == "__main__":
    exp_projects()
    exp_exams()
