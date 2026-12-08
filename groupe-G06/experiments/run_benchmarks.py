"""Campagne d'expériences du projet B2.

  E1  scénarios Factorio : baseline vs GLOP vs SCIP vs CP-SAT (objectif, temps, vérification)
  E2  passage à l'échelle sur instances générées (profondeur 3..7) dans les deux modes
  E3  effet du taux de pertes de manutention (0 → 5 %) sur le coût et le parc
  E4  variante « nombre de machines limité » : débit atteignable selon le budget (front)

Résultats : CSV + figures PNG + un résumé markdown dans ``out``.
Usage : python -m experiments.run_benchmarks [--quick]
"""
from __future__ import annotations

import argparse
import csv
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from balancer.analysis import analyze  # noqa: E402
from balancer.baseline import solve_baseline  # noqa: E402
from balancer.factorio import SCENARIOS, base_problem, scenario  # noqa: E402
from balancer.generator import generate  # noqa: E402
from balancer.model import MAX_OUTPUT, MIN_MACHINES  # noqa: E402
from balancer.solvers import solve_cpsat, solve_lp, solve_mip  # noqa: E402
from balancer.verifier import check_static, simulate  # noqa: E402
from balancer.visualize import draw_line  # noqa: E402

METHODS = {"baseline": lambda p, tl: solve_baseline(p), "glop": lambda p, tl: solve_lp(p, tl),
           "scip": lambda p, tl: solve_mip(p, tl), "cpsat": lambda p, tl: solve_cpsat(p, tl)}
COLORS = {"baseline": "#7f8c8d", "glop": "#3498db", "scip": "#8e44ad", "cpsat": "#e74c3c"}


def _write_csv(path, rows):
    if not rows:
        return
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def _obj(p, s):
    return s.objectives.get("debit" if p.mode == MAX_OUTPUT else "cout", float("nan")) if s.feasible else float("nan")


# ============================================================================ E1
def e1_scenarios(out: Path, tl: float):
    rows = []
    for name in SCENARIOS:
        p = scenario(name)
        for m, f in METHODS.items():
            s = f(p, tl)
            st = check_static(p, s) if s.feasible else None
            sim = simulate(p, s) if s.feasible else None
            rows.append({"scenario": name, "mode": p.mode, "methode": m, "statut": s.status,
                         "objectif": round(_obj(p, s), 4), "machines": round(s.total_machines(), 3),
                         "temps_ms": round(1000 * s.solve_time, 2),
                         "statique_ok": st.ok if st else None,
                         "simulation_ok": sim.confirmed if sim else None,
                         "debit_simule": round(min(sim.outputs.values()), 4) if sim else None})
            if m == "cpsat":
                rep = analyze(p, s, measured_util=sim.utilization)
                draw_line(p, s, out / f"ligne_{name}.png", rep, util=sim.utilization)
        print(f"  E1 {name} ok", flush=True)
    _write_csv(out / "e1_scenarios.csv", rows)
    return rows


# ============================================================================ E2
def e2_scaling(out: Path, tl: float, depths, seeds):
    rows = []
    for mode in (MIN_MACHINES, MAX_OUTPUT):
        for d in depths:
            for seed in seeds:
                p = generate(seed=1000 * d + seed, depth=d, branching=3, mode=mode, loss_max=0.03,
                             alt_prob=0.2, share_prob=0.3)
                res = {m: f(p, tl) for m, f in METHODS.items()}
                for m, s in res.items():
                    ok_st = check_static(p, s).ok if s.feasible else None
                    ok_sim = (simulate(p, s).confirmed if (s.feasible and m in ("cpsat", "baseline")
                                                             and s.total_machines() <= 3000) else None)
                    rows.append({"mode": mode, "profondeur": d, "seed": seed, "recettes": len(p.recipes),
                                 "methode": m, "statut": s.status, "objectif": _obj(p, s),
                                 "temps_s": s.solve_time, "statique_ok": ok_st, "simulation_ok": ok_sim})
                print(f"  E2 {mode} d={d} seed={seed} ({len(p.recipes)} recettes)", flush=True)
    _write_csv(out / "e2_scaling.csv", rows)

    fig, axes = plt.subplots(1, 3, figsize=(17, 4.8))
    for m in METHODS:
        pts = [(r["recettes"], r["temps_s"]) for r in rows if r["methode"] == m]
        axes[0].scatter(*zip(*pts), s=14, alpha=0.7, label=m, color=COLORS[m])
    axes[0].set_yscale("log")
    axes[0].set_xlabel("nombre de recettes")
    axes[0].set_ylabel("temps de résolution (s, log)")
    axes[0].set_title("Passage à l'échelle")
    axes[0].legend()

    def gap(mode, m):
        g = []
        for key in {(r["profondeur"], r["seed"]) for r in rows if r["mode"] == mode}:
            sub = {r["methode"]: r for r in rows if r["mode"] == mode and (r["profondeur"], r["seed"]) == key}
            ref = sub["scip"]["objectif"]
            v = sub[m]["objectif"]
            if ref and ref == ref and v == v and ref > 0:
                g.append(100 * ((v - ref) / ref if mode == MIN_MACHINES else (ref - v) / ref))
        return g
    for ax, mode, title in ((axes[1], MIN_MACHINES, "Coût : écart à l'optimum (%)"),
                            (axes[2], MAX_OUTPUT, "Débit : perte vs optimum (%)")):
        data = [gap(mode, m) for m in ("baseline", "cpsat", "glop")]
        ax.boxplot(data)
        ax.set_xticks([1, 2, 3], ["baseline", "cpsat", "glop (relaxation)"])
        ax.axhline(0, color="black", lw=0.8)
        ax.set_title(title)
    fig.tight_layout()
    fig.savefig(out / "e2_scaling.png", dpi=130)
    plt.close(fig)
    return rows


# ============================================================================ E3
def e3_losses(out: Path, tl: float):
    rows = []
    for loss in [0.0, 0.01, 0.02, 0.03, 0.05, 0.08, 0.10]:
        p = base_problem(f"red-green-loss{loss}", MIN_MACHINES,
                         {"automation-science-pack": 1.0, "logistic-science-pack": 1.0}, loss=loss)
        s = solve_cpsat(p, tl)
        lp = solve_lp(p, tl)
        rows.append({"perte": loss, "cout_cpsat": s.objectives["cout"], "machines_cpsat": s.total_machines(),
                     "cout_glop": lp.objectives["cout"], "minerai_fer": s.supply.get("iron-ore", 0),
                     "minerai_cuivre": s.supply.get("copper-ore", 0),
                     "simulation_ok": simulate(p, s).confirmed})
    _write_csv(out / "e3_pertes.csv", rows)
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    x = [100 * r["perte"] for r in rows]
    ax[0].step(x, [r["cout_cpsat"] for r in rows], where="post", label="CP-SAT (entier)", color=COLORS["cpsat"])
    ax[0].plot(x, [r["cout_glop"] for r in rows], "--", label="GLOP (relaxation)", color=COLORS["glop"])
    ax[0].set_xlabel("taux de perte de manutention (%)")
    ax[0].set_ylabel("coût du parc")
    ax[0].legend()
    ax[0].set_title("Coût vs pertes (1 rouge/s + 1 vert/s)")
    ax[1].plot(x, [r["minerai_fer"] for r in rows], "o-", label="minerai de fer")
    ax[1].plot(x, [r["minerai_cuivre"] for r in rows], "s-", label="minerai de cuivre")
    ax[1].set_xlabel("taux de perte (%)")
    ax[1].set_ylabel("extraction (items/s)")
    ax[1].legend()
    ax[1].set_title("Ressources brutes consommées")
    fig.tight_layout()
    fig.savefig(out / "e3_pertes.png", dpi=130)
    plt.close(fig)
    return rows


# ============================================================================ E4
def e4_budget(out: Path, tl: float, budgets):
    rows = []
    for B in budgets:
        p = base_problem(f"mix-budget{B}", MAX_OUTPUT,
                         {"automation-science-pack": 1.0, "logistic-science-pack": 1.0},
                         machine_limit_total=B,
                         machine_limits={"assembling-machine-3": 6, "steel-furnace": 10})
        r = {"budget": B}
        for m in ("baseline", "glop", "cpsat"):
            s = METHODS[m](p, tl)
            r[m] = _obj(p, s) if s.feasible else 0.0
            if m == "cpsat" and s.feasible:
                r["simulation_ok"] = simulate(p, s).confirmed
                r["goulot_principal"] = (analyze(p, s).ranking() or ["-"])[0]
        rows.append(r)
        print(f"  E4 budget={B}", flush=True)
    _write_csv(out / "e4_budget.csv", rows)
    fig, ax = plt.subplots(figsize=(7, 4.3))
    for m in ("glop", "cpsat", "baseline"):
        ax.plot([r["budget"] for r in rows], [r[m] for r in rows], "o-" if m != "glop" else "--",
                label={"glop": "GLOP (machines fractionnaires)", "cpsat": "CP-SAT", "baseline": "baseline gloutonne"}[m],
                color=COLORS[m], ms=4)
    ax.set_xlabel("nombre total de machines autorisé")
    ax.set_ylabel("débit (packs rouges = verts, /s)")
    ax.set_title("Variante parc limité : débit atteignable")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(out / "e4_budget.png", dpi=130)
    plt.close(fig)
    return rows


def _md_table(rows, cols):
    head = "| " + " | ".join(cols) + " |\n|" + "---|" * len(cols) + "\n"
    return head + "\n".join("| " + " | ".join(str(r.get(c, "")) for c in cols) + " |" for r in rows)


def main(quick: bool = False, out: str = "resultats/bench"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    outp = Path(out)
    outp.mkdir(parents=True, exist_ok=True)
    tl = 20.0
    t0 = time.time()
    print("E1 scénarios")
    r1 = e1_scenarios(outp, tl)
    print("E2 passage à l'échelle")
    r2 = e2_scaling(outp, tl, depths=[3, 4, 5] if quick else [3, 4, 5, 6, 7],
                    seeds=range(3) if quick else range(6))
    print("E3 pertes")
    r3 = e3_losses(outp, tl)
    print("E4 budget")
    r4 = e4_budget(outp, tl, budgets=range(20, 101, 20) if quick else range(15, 121, 5))

    summary = ["# Résultats des expériences\n", f"Durée totale : {time.time() - t0:.0f} s\n",
               "## E1 — scénarios Factorio\n",
               _md_table(r1, ["scenario", "methode", "statut", "objectif", "machines", "temps_ms",
                              "statique_ok", "simulation_ok", "debit_simule"]), "\n"]
    summary.append("## E2 — instances générées (moyennes)\n")
    agg = []
    for mode in (MIN_MACHINES, MAX_OUTPUT):
        for m in METHODS:
            sub = [r for r in r2 if r["mode"] == mode and r["methode"] == m]
            agg.append({"mode": mode, "methode": m,
                        "temps_moyen_s": f"{statistics.mean(r['temps_s'] for r in sub):.4f}",
                        "temps_max_s": f"{max(r['temps_s'] for r in sub):.4f}",
                        "verif_statique": f"{sum(1 for r in sub if r['statique_ok'])}/{len(sub)}",
                        "simulation": (f"{sum(1 for r in sub if r['simulation_ok'])}/{len(sub)}"
                                       if m in ("cpsat", "baseline") else "-")})
    summary.append(_md_table(agg, ["mode", "methode", "temps_moyen_s", "temps_max_s", "verif_statique", "simulation"]))
    summary.append("\n\n## E3 — pertes\n")
    summary.append(_md_table(r3, list(r3[0].keys())))
    summary.append("\n\n## E4 — parc limité\n")
    summary.append(_md_table([{k: (f"{v:.4f}" if isinstance(v, float) else v) for k, v in r.items()} for r in r4],
                             list(r4[0].keys())))
    (outp / "RESULTATS.md").write_text("\n".join(summary), encoding="utf-8")
    print(f"terminé en {time.time() - t0:.0f} s -> {outp}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--out", default="resultats/bench")
    a = ap.parse_args()
    main(a.quick, a.out)
