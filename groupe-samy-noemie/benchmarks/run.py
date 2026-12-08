"""Run reproducible CSP and CP-SAT comparisons and write raw CSV."""

import argparse
import csv
import json
import math
import os
import platform
from collections import defaultdict
from pathlib import Path
from statistics import median
from time import perf_counter

from benchmarks.cp_sat import build, outcome
from csp.solver import SolverOptions, Status, solve
from instances.catalog import catalog

CONFIGS = {
    "reference": (False, False, False),
    "propagation": (True, False, False),
    "heuristics": (False, True, False),
    "propagation_heuristics": (True, True, False),
    "full": (True, True, True),
}
FIELDS = (
    "id", "family", "parameters", "configuration", "repeat", "repetitions",
    "status", "solve_s", "build_s", "limit_s", "propagation", "heuristics",
    "learning", "nogood_limit", "seed", "workers", "nodes", "backtracks",
    "nogoods_added", "nogood_hits", "cp_branches", "cp_conflicts",
    "python", "ortools", "machine", "logical_cpus",
)


def measurements(cases, repeats, limit, seed, cp, version):
    for case in cases:
        seen = {}
        start = perf_counter()
        model, variables = build(case.problem, cp) if cp is not None else (None, None)
        cp_build = perf_counter() - start
        common = dict(
            id=case.id, family=case.family, parameters=json.dumps(case.parameters, sort_keys=True),
            repetitions=repeats, limit_s=limit, python=platform.python_version(),
            ortools=version, machine=f"{platform.platform()} / {platform.processor()}",
            logical_cpus=os.cpu_count(),
        )
        for repeat in range(1, repeats + 1):
            for name in (*CONFIGS, "cp_sat"):
                row = dict(common, configuration=name, repeat=repeat)
                assignment = None
                if name != "cp_sat":
                    prop, heur, learn = CONFIGS[name]
                    options = SolverOptions(
                        time_limit_s=limit, propagation=prop, heuristics=heur, learning=learn,
                    )
                    result = solve(case.problem, options)
                    status, assignment = result.status, result.assignment
                    stats = result.stats
                    row.update(
                        solve_s=stats.elapsed_s, propagation=prop, heuristics=heur, learning=learn,
                        nogood_limit=options.nogood_limit, nodes=stats.nodes,
                        backtracks=stats.backtracks, nogoods_added=stats.nogoods_added,
                        nogood_hits=stats.nogood_hits,
                    )
                elif cp is None:
                    status = "BLOCKED"
                else:
                    solver = cp.CpSolver()
                    solver.parameters.max_time_in_seconds = limit
                    solver.parameters.num_search_workers = 1
                    solver.parameters.random_seed = seed
                    start = perf_counter()
                    code = solver.solve(model)
                    elapsed = perf_counter() - start
                    status, assignment = outcome(cp, solver, code, variables)
                    row.update(solve_s=elapsed, build_s=cp_build, seed=seed, workers=1,
                               cp_branches=solver.num_branches, cp_conflicts=solver.num_conflicts)
                if status == Status.SAT and not case.verify(assignment):
                    raise RuntimeError(f"Invalid solution for {case.id} ({name})")
                if status in (Status.SAT, Status.UNSAT):
                    seen[name, repeat] = status
                    if len(set(seen.values())) > 1:
                        raise RuntimeError(f"Status mismatch for {case.id}: {seen}")
                yield dict(row, status=status)


def summarize(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row["id"], row["configuration"]].append(row)
    for (instance, configuration), group in groups.items():
        resolved = [row for row in group if row["status"] in (Status.SAT, Status.UNSAT)]
        timeouts = sum(row["status"] == Status.TIMEOUT for row in group)
        blocked = sum(row["status"] == "BLOCKED" for row in group)
        duration = f"{median(row['solve_s'] for row in resolved):.6f}s" if resolved else "--"
        print(f"{instance:16} {configuration:24} median={duration} "
              f"resolved={len(resolved)} timeout={timeouts} blocked={blocked}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--limit", type=float, default=1.0)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--case", action="append", help="Repeat to select specific instance IDs")
    parser.add_argument("--allow-missing-ortools", action="store_true")
    args = parser.parse_args()
    if args.repeats < 1 or not math.isfinite(args.limit) or args.limit <= 0:
        parser.error("Use positive repetitions and a finite positive time limit")
    cases = catalog()
    if args.case:
        unknown = set(args.case) - {case.id for case in cases}
        if unknown:
            parser.error(f"Unknown cases: {', '.join(sorted(unknown))}")
        cases = tuple(case for case in cases if case.id in args.case)
    try:
        import ortools
        from ortools.sat.python import cp_model
    except ModuleNotFoundError as error:
        if not args.allow_missing_ortools or error.name != "ortools":
            raise SystemExit(f"Install benchmarks/requirements.txt ({error})") from error
        cp_model, version = None, None
    else:
        version = ortools.__version__

    rows = list(measurements(cases, args.repeats, args.limit, args.seed, cp_model, version))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    summarize(rows)


if __name__ == "__main__":
    main()
