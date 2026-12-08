"""Reproducible landscape and algorithm comparison pipeline."""
from argparse import ArgumentParser
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import spearmanr

from benchmarks import get_benchmarks
from landscape import analyze_problem
from algorithms import ALGO_REGISTRY
from verifier import verify_solution


def rank_fitness(values, *, rtol: float = 1e-12, atol: float = 1e-12) -> np.ndarray:
    """Rank minimization scores, averaging ranks for numerically tied values."""
    scores = np.asarray(values, dtype=float)
    if scores.ndim != 1 or not np.all(np.isfinite(scores)):
        raise ValueError("Ranking requires a one-dimensional array of finite scores.")
    order = np.argsort(scores, kind="stable")
    ranks = np.empty(len(scores), dtype=float)
    start = 0
    while start < len(scores):
        end = start + 1
        while end < len(scores) and np.isclose(
            scores[order[start]], scores[order[end]], rtol=rtol, atol=atol
        ):
            end += 1
        average_rank = ((start + 1) + end) / 2.0
        ranks[order[start:end]] = average_rank
        start = end
    return ranks

def generate_visualizations(df_land: pd.DataFrame, df_ranks: pd.DataFrame, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    x = np.linspace(-5.12, 5.12, 100)
    X, Y = np.meshgrid(x, x)
    fig = plt.figure(figsize=(12, 5))
    ax1 = fig.add_subplot(121, projection="3d")
    ax1.plot_surface(X, Y, X**2 + Y**2, cmap="viridis", alpha=0.85)
    ax1.set_title("Sphere")
    ax2 = fig.add_subplot(122, projection="3d")
    Z = 20 + X**2 - 10*np.cos(2*np.pi*X) + Y**2 - 10*np.cos(2*np.pi*Y)
    ax2.plot_surface(X, Y, Z, cmap="plasma", alpha=0.85)
    ax2.set_title("Rastrigin")
    fig.tight_layout()
    fig.savefig(out_dir / "fig1_landscapes_3d.png", dpi=180)
    plt.close(fig)

    n_algos = len(df_ranks.columns)
    fig, ax = plt.subplots(figsize=(9, 5))
    im = ax.imshow(df_ranks.values, cmap="RdYlGn_r", aspect="auto", vmin=1, vmax=n_algos)
    fig.colorbar(im, ax=ax, label=f"Rang (1 = meilleur, {n_algos} = pire)")
    ax.set_xticks(range(n_algos), df_ranks.columns, rotation=25, ha="right")
    ax.set_yticks(range(len(df_ranks.index)), df_ranks.index)
    for i in range(len(df_ranks.index)):
        for j in range(n_algos):
            ax.text(j, i, f"{df_ranks.values[i, j]:.1f}", ha="center", va="center")
    ax.set_title("Rang des algorithmes par problème")
    fig.tight_layout()
    fig.savefig(out_dir / "fig2_algo_ranks.png", dpi=180)
    plt.close(fig)

    # One-dimensional cuts through the origin for the illustrative functions.
    t = np.linspace(-5.12, 5.12, 500)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(t, t**2, label="Sphere")
    ax.plot(t, 10 + t**2 - 10*np.cos(2*np.pi*t), label="Rastrigin")
    ackley_cut = -20*np.exp(-0.2*np.abs(t)/np.sqrt(10)) - np.exp((9 + np.cos(2*np.pi*t))/10) + 20 + np.e
    ax.plot(t, ackley_cut, label="Ackley (dimension 10)")
    ax.set_xlabel("x1 (other coordinates fixed at 0)")
    ax.set_ylabel("Fitness")
    ax.set_title("One-dimensional landscape slices")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_dir / "fig4_landscape_slices.png", dpi=180)
    plt.close(fig)
    merged = df_land.set_index("Problem").join(df_ranks)
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.scatter(merged["Dispersion"], merged["GeneticAlgorithm"], s=70)
    for name, row in merged.iterrows():
        ax.annotate(name, (row["Dispersion"], row["GeneticAlgorithm"]), xytext=(4, 4), textcoords="offset points")
    ax.set_xlabel("Dispersion (DM)")
    ax.set_ylabel("Rang du GA (1 = meilleur)")
    ax.set_title("DM et rang du GA (exploration descriptive)")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_dir / "fig3_prediction_scatter.png", dpi=180)
    plt.close(fig)


def main(n_runs: int = 10, max_evals: int = 5000, out_dir: Path | None = None) -> None:
    if n_runs < 2 or max_evals < 1:
        raise ValueError("n_runs doit être >= 2 et max_evals >= 1")
    if out_dir is None:
        out_dir = Path(__file__).resolve().parents[1] / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    problems = get_benchmarks(dim_cont=10, max_evals=max_evals)

    print("1. Calcul des indicateurs de paysage")
    df_land = pd.DataFrame([analyze_problem(p, seed=42) for p in problems])
    df_land.to_csv(out_dir / "results_landscapes.csv", index=False)
    print(df_land.to_string(index=False))

    print(f"\n2. Benchmark : {n_runs} répétitions, budget {max_evals}")
    performance, run_records = [], []
    for problem_index, problem in enumerate(problems):
        row = {"Problem": problem.name}
        for algo_name, algo_fn in ALGO_REGISTRY.items():
            scores = []
            for run in range(n_runs):
                seed = 1000 + 100 * problem_index + run
                problem.reset()
                best = algo_fn(problem, seed=seed)
                solution = problem.best_solution
                if solution is None:
                    raise RuntimeError(f"{algo_name} returned no candidate for {problem.name}.")
                verify_solution(problem, solution, best)
                scores.append(best)
                run_records.append({"Problem": problem.name, "Algorithm": algo_name,
                                    "Run": run + 1, "Seed": seed, "BestFitness": best,
                                    "Evaluations": problem.evals,
                                    "BestSolution": json.dumps(solution.tolist())})
            row[algo_name] = float(np.median(scores))
        performance.append(row)

    pd.DataFrame(run_records).to_csv(out_dir / "results_runs.csv", index=False)
    df_perf = pd.DataFrame(performance).set_index("Problem")
    df_perf.to_csv(out_dir / "results_medians.csv")
    df_ranks = pd.DataFrame(
        [rank_fitness(row) for row in df_perf.to_numpy()],
        index=df_perf.index,
        columns=df_perf.columns,
    )
    df_ranks.to_csv(out_dir / "results_ranks.csv")
    print("Near-equal scores are tied using rtol=1e-12 and atol=1e-12.")
    print("\nRangs moyens (1 = meilleur)")
    print(df_ranks.round(2))

    print("\n3. Corrélations de Spearman indicateurs vs rangs")
    merged = df_land.set_index("Problem").join(df_ranks)
    metrics = ["r1", "Dispersion", "InfoContent", "FDC"]
    corr = pd.DataFrame(index=metrics, columns=list(ALGO_REGISTRY), dtype=float)
    pvalues = corr.copy()
    for metric in metrics:
        for algo in ALGO_REGISTRY:
            valid = merged[[metric, algo]].dropna()
            if len(valid) < 3 or valid[metric].nunique() < 2 or valid[algo].nunique() < 2:
                rho, pvalue = np.nan, np.nan
            else:
                rho, pvalue = spearmanr(valid[metric], valid[algo])
            corr.loc[metric, algo] = rho
            pvalues.loc[metric, algo] = pvalue
    corr.to_csv(out_dir / "results_correlations.csv")
    pvalues.to_csv(out_dir / "results_correlations_pvalues.csv")
    print(corr.round(3).to_string())
    print("\nAttention : les corrélations portent sur seulement 7 problèmes (FDC sur 5) ; elles sont exploratoires.")

    print("\n4. Génération des figures")
    generate_visualizations(df_land, df_ranks, out_dir)
    print(f"Résultats écrits dans {out_dir}")


if __name__ == "__main__":
    parser = ArgumentParser(description="Analyse des paysages et comparaison de métaheuristiques")
    parser.add_argument("--runs", type=int, default=10, help="répétitions par couple problème/algorithme")
    parser.add_argument("--budget", type=int, default=5000, help="évaluations par exécution")
    parser.add_argument("--out", type=Path, default=None, help="dossier de sortie (défaut : groupe-C1/results)")
    args = parser.parse_args()
    main(args.runs, args.budget, args.out)
