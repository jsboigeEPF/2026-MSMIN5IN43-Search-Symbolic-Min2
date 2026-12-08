"""Interface en ligne de commande du projet B2 — équilibrage de lignes de production.

Exemples :
    python main.py scenarios
    python main.py solve --scenario red-green --solver all --draw --simulate
    python main.py solve --instance instances/gen.json --solver cpsat --out resultats
    python main.py generate --seed 3 --depth 5 --branching 3 --mode max_output --out instances/g3.json
    python main.py verify --instance instances/g3.json --solution resultats/g3_cpsat.json
    python main.py bench --quick
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from balancer.analysis import analyze
from balancer.baseline import solve_baseline
from balancer.factorio import SCENARIOS, scenario
from balancer.generator import generate
from balancer.model import Problem, Solution, item_balance, MAX_OUTPUT
from balancer.solvers import SOLVERS
from balancer.verifier import check_static, simulate
from balancer.visualize import draw_line

ALL = ["baseline", "glop", "scip", "cpsat"]


def _load_problem(args) -> Problem:
    if args.scenario:
        return scenario(args.scenario)
    if args.instance:
        return Problem.load(args.instance)
    sys.exit("préciser --scenario ou --instance")


def _run(problem: Problem, name: str, time_limit: float) -> Solution:
    if name == "baseline":
        return solve_baseline(problem)
    return SOLVERS[name](problem, time_limit=time_limit)


def print_solution(problem: Problem, sol: Solution) -> None:
    print(f"\n=== {problem.name} · {sol.method} · {sol.status} · {sol.solve_time * 1000:.1f} ms")
    if not sol.feasible:
        return
    for rn, d in sol.machines.items():
        ms = ", ".join(f"{n:g} {m}" if sol.integral else f"{n:.3f} {m}" for m, n in d.items())
        print(f"  {rn:<28} {sol.rates[rn]:8.4f} crafts/s   <- {ms}")
    for i, q in sol.supply.items():
        if q > 1e-9:
            print(f"  [brut]   {i:<20} {q:8.4f}/s")
    for i, q in sol.outputs.items():
        print(f"  [sortie] {i:<20} {q:8.4f}/s")
    for i, d in sol.belts.items():
        print(f"  [convoyeurs] {i:<16} " + ", ".join(f"{n:g}×{t}" for t, n in d.items()))
    surplus = {i: b["surplus"] for i, b in item_balance(problem, sol).items() if b["surplus"] > 1e-3}
    if surplus:
        print("  surplus : " + ", ".join(f"{i} {q:.3f}/s" for i, q in surplus.items()))
    print("  objectifs : " + ", ".join(f"{k}={v:.4g}" for k, v in sol.objectives.items()))


def cmd_solve(args):
    problem = _load_problem(args)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    names = ALL if args.solver == "all" else [args.solver]
    rows = []
    for name in names:
        sol = _run(problem, name, args.time_limit)
        print_solution(problem, sol)
        if not sol.feasible:
            rows.append((name, sol.status, "-", "-", "-", "-"))
            continue
        st = check_static(problem, sol)
        print(f"  vérificateur statique : {'OK' if st.ok else f'{len(st.violations)} violation(s)'}")
        for v in st.violations:
            print(f"    - {v}")
        sim = None
        if args.simulate:
            sim = simulate(problem, sol)
            print(f"  simulation ({sim.horizon:.0f} s, pas {sim.dt:g} s) : "
                  f"{'CONFIRMÉE' if sim.confirmed else 'NON CONFIRMÉE'}")
            for m in sim.messages:
                print(f"    {m}")
        rep = analyze(problem, sol, measured_util=sim.utilization if sim else None)
        bn = rep.bottlenecks()
        print("  goulots : " + (", ".join(sorted(bn)) if bn else "aucun"))
        stem = f"{problem.name}_{name}"
        sol.save(out / f"{stem}.json")
        if args.draw:
            path = draw_line(
                problem, sol, out / f"{stem}.png", rep, util=sim.utilization if sim else None,
                engine=args.engine)
            print(f"  schéma : {path}")
        key = "debit" if problem.mode == MAX_OUTPUT else "cout"
        rows.append((name, sol.status, f"{sol.objectives.get(key, 0):.4g}",
                     f"{sol.total_machines():.4g}", "OK" if st.ok else "KO",
                     ("OK" if sim.confirmed else "KO") if sim else "-"))
    key = "débit" if problem.mode == MAX_OUTPUT else "coût"
    print(f"\n{'méthode':<10}{'statut':<12}{key:>10}{'machines':>10}{'statique':>10}{'simulation':>12}")
    for r in rows:
        print(f"{r[0]:<10}{r[1]:<12}{r[2]:>10}{r[3]:>10}{r[4]:>10}{r[5]:>12}")


def cmd_generate(args):
    p = generate(seed=args.seed, depth=args.depth, branching=args.branching, n_raw=args.raw,
                 share_prob=args.share, alt_prob=args.alt, loss_max=args.loss, n_targets=args.targets,
                 mode=args.mode, belts=args.belts)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    p.save(args.out)
    print(f"{p.name} : {len(p.recipes)} recettes, {len(p.items)} items -> {args.out}")


def cmd_verify(args):
    problem = Problem.load(args.instance)
    sol = Solution.load(args.solution)
    st = check_static(problem, sol)
    print(f"contrôle statique : {'OK' if st.ok else 'ÉCHEC'} ({len(st.violations)} violation(s))")
    for v in st.violations:
        print("  -", v)
    sim = simulate(problem, sol)
    print(f"simulation : {'CONFIRMÉE' if sim.confirmed else 'NON CONFIRMÉE'}")
    for m in sim.messages:
        print("  ", m)
    sys.exit(0 if st.ok and sim.confirmed else 1)


def cmd_bench(args):
    from experiments.run_benchmarks import main as bench_main
    bench_main(quick=args.quick, out=args.out)


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):   # console Windows : éviter les erreurs d'encodage
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="Équilibrage de lignes de production (projet B2)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("scenarios", help="liste les scénarios Factorio").set_defaults(
        func=lambda a: print("\n".join(SCENARIOS)))

    s = sub.add_parser("solve", help="résout un scénario ou une instance JSON")
    s.add_argument("--scenario", choices=SCENARIOS)
    s.add_argument("--instance")
    s.add_argument("--solver", default="all", choices=ALL + ["all"])
    s.add_argument("--time-limit", type=float, default=30.0)
    s.add_argument("--out", default="resultats")
    s.add_argument("--draw", action="store_true")
    s.add_argument("--engine", default="auto", choices=["auto", "graphviz", "matplotlib"])
    s.add_argument("--simulate", action="store_true")
    s.set_defaults(func=cmd_solve)

    g = sub.add_parser("generate", help="génère une instance « arbre de production »")
    g.add_argument("--seed", type=int, default=0)
    g.add_argument("--depth", type=int, default=4)
    g.add_argument("--branching", type=int, default=3)
    g.add_argument("--raw", type=int, default=3)
    g.add_argument("--share", type=float, default=0.3)
    g.add_argument("--alt", type=float, default=0.15)
    g.add_argument("--loss", type=float, default=0.0)
    g.add_argument("--targets", type=int, default=1)
    g.add_argument("--mode", default="min_machines", choices=["min_machines", "max_output"])
    g.add_argument("--belts", action="store_true")
    g.add_argument("--out", default="instances/generated.json")
    g.set_defaults(func=cmd_generate)

    v = sub.add_parser("verify", help="vérifie une solution JSON (statique + simulation)")
    v.add_argument("--instance", required=True)
    v.add_argument("--solution", required=True)
    v.set_defaults(func=cmd_verify)

    b = sub.add_parser("bench", help="campagne d'expériences")
    b.add_argument("--quick", action="store_true")
    b.add_argument("--out", default="resultats/bench")
    b.set_defaults(func=cmd_bench)

    args = ap.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
