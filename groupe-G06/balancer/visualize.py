"""Visualisation de la ligne de production avec goulots annotés.

* :func:`line_graph` construit un graphe networkx : sources (ressources brutes), groupes de
  machines (une recette = un nœud), sorties ; un arc porte le débit d'un item d'un producteur
  vers un consommateur (répartition proportionnelle au plan, comme un splitter).
* :func:`to_dot` / :func:`render_graphviz` produisent un schéma Graphviz (si ``dot`` est installé) ;
* :func:`render_matplotlib` fonctionne partout (mise en page par niveaux).

Code couleur des groupes : rouge = goulot (marge ≈ 0), orange = utilisation ≥ 90 %,
vert = marge confortable, gris = inutilisé.
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from typing import Dict, Optional

import networkx as nx

from .model import Problem, Solution, item_balance

RED, ORANGE, GREEN, GREY, BLUE, SAND = "#e74c3c", "#f39c12", "#27ae60", "#bdc3c7", "#3498db", "#d4ac6e"


def _fmt_machines(d: Dict[str, float]) -> str:
    parts = []
    for m, n in d.items():
        short = (m.replace("assembling-machine-", "asm").replace("-furnace", "-four")
                 .replace("chemical-plant", "chimie").replace("oil-refinery", "raffinerie"))
        parts.append(f"{n:g}×{short}" if float(n).is_integer() else f"{n:.2f}×{short}")
    return " + ".join(parts)


def line_graph(problem: Problem, sol: Solution, report=None,
               util: Optional[Dict[str, float]] = None) -> nx.DiGraph:
    from .model import utilization
    util = util or (report.utilization if report else utilization(problem, sol))
    bn = report.bottlenecks() if report else set()
    G = nx.DiGraph()
    active = {r for r, x in sol.rates.items() if x > 1e-9}
    for i in problem.supply:
        if sol.supply.get(i, 0) > 1e-9:
            G.add_node(f"src:{i}", kind="source", label=f"{i}\n{sol.supply[i]:.3g}/s", color=SAND,
                       bottleneck=f"ressource:{i}" in bn)
    for rn in active:
        u = util.get(rn, 0.0)
        is_bn = rn in bn
        color = RED if is_bn else (ORANGE if u >= 0.9 else GREEN)
        lab = f"{rn}\n{_fmt_machines(sol.machines.get(rn, {}))}\n{sol.rates[rn]:.3g} crafts/s · util {u:.0%}"
        if report and rn in report.isolated:
            lab += f"\nmarge {report.margin(rn):+.0%}"
        if is_bn:
            lab = "GOULOT\n" + lab
        G.add_node(f"rec:{rn}", kind="recipe", label=lab, color=color, bottleneck=is_bn, util=u)
    for i in problem.targets:
        G.add_node(f"out:{i}", kind="sink", label=f"SORTIE {i}\n{sol.outputs.get(i, 0):.3g}/s", color=BLUE,
                   bottleneck=False)

    # arcs : producteurs -> consommateurs au prorata des consommations prévues
    for i in problem.items:
        producers = {f"rec:{r.name}": problem.gain(r, i) * sol.rates[r.name]
                     for r in problem.producers(i) if r.name in active}
        if sol.supply.get(i, 0) > 1e-9:
            producers[f"src:{i}"] = sol.supply[i]
        consumers = {f"rec:{r.name}": r.inputs[i] * sol.rates[r.name]
                     for r in problem.consumers(i) if r.name in active}
        if i in problem.targets and sol.outputs.get(i, 0) > 1e-9:
            consumers[f"out:{i}"] = sol.outputs[i]
        ptot, ctot = sum(producers.values()), sum(consumers.values())
        if ptot <= 1e-12 or ctot <= 1e-12:
            continue
        for p, q in producers.items():
            for c, d in consumers.items():
                f = q * d / ctot * min(1.0, ctot / ptot)
                if f > 1e-9:
                    if G.has_edge(p, c):
                        G[p][c]["items"].append((i, f))
                    else:
                        G.add_edge(p, c, items=[(i, f)])
    bal = item_balance(problem, sol)
    for i, b in bal.items():
        if b["surplus"] > 1e-3:
            G.add_node(f"waste:{i}", kind="waste", label=f"surplus {i}\n{b['surplus']:.3g}/s", color=GREY,
                       bottleneck=False)
            for r in problem.producers(i):
                if r.name in active:
                    G.add_edge(f"rec:{r.name}", f"waste:{i}", items=[(i, b["surplus"])], waste=True)
                    break
    return G


def to_dot(G: nx.DiGraph, title: str = "") -> str:
    lines = ["digraph ligne {", '  rankdir=LR; splines=true; nodesep=0.35; ranksep=0.9;',
             f'  labelloc="t"; label="{title}"; fontname="Helvetica"; fontsize=18;',
             '  node [fontname="Helvetica", fontsize=10, style="filled,rounded", shape=box];',
             '  edge [fontname="Helvetica", fontsize=9, color="#555555"];']
    ids = {n: f"n{k}" for k, n in enumerate(G.nodes)}
    for n, d in G.nodes(data=True):
        shape = {"source": "invhouse", "sink": "house", "waste": "note"}.get(d["kind"], "box")
        pen = ', penwidth=3, color="#922b21"' if d.get("bottleneck") else ""
        font = ', fontcolor="white"' if d["color"] in (RED, BLUE) else ""
        lab = d["label"].replace('"', "'").replace("\n", "\\n")
        lines.append(f'  {ids[n]} [label="{lab}", fillcolor="{d["color"]}", shape={shape}{pen}{font}];')
    for u, v, d in G.edges(data=True):
        lab = "\\n".join(f"{i} {f:.3g}/s" for i, f in d["items"])
        style = ', style=dashed, color="#999999"' if d.get("waste") else ""
        w = max(1.0, min(5.0, sum(f for _, f in d["items"]) ** 0.5))
        lines.append(f'  {ids[u]} -> {ids[v]} [label="{lab}", penwidth={w:.2f}{style}];')
    lines.append("}")
    return "\n".join(lines)


def render_graphviz(G: nx.DiGraph, path: str | Path, title: str = "") -> Optional[Path]:
    """Écrit ``path``.dot et, si Graphviz est installé, ``path``.png / .svg."""
    path = Path(path)
    dot_src = to_dot(G, title)
    dot_file = path.with_suffix(".dot")
    dot_file.write_text(dot_src, encoding="utf-8")
    exe = shutil.which("dot")
    if not exe:
        return None
    out = path.with_suffix(path.suffix or ".png")
    fmt = out.suffix.lstrip(".")
    subprocess.run([exe, f"-T{fmt}", "-Gdpi=110", str(dot_file), "-o", str(out)], check=True)
    return out


def _levels(G: nx.DiGraph) -> Dict[str, int]:
    """Niveau = longueur du plus long chemin depuis une source (gère les DAG)."""
    H = G.copy()
    H.remove_edges_from([(u, v) for u, v, d in G.edges(data=True) if d.get("waste")])
    try:
        order = list(nx.topological_sort(H))
    except nx.NetworkXUnfeasible:
        return {n: 0 for n in G}
    lvl = {n: 0 for n in G}
    for n in order:
        for s in H.successors(n):
            lvl[s] = max(lvl[s], lvl[n] + 1)
    for n, d in G.nodes(data=True):
        if d["kind"] == "waste":
            preds = list(G.predecessors(n))
            lvl[n] = (lvl[preds[0]] + 1) if preds else 0
    return lvl


def render_matplotlib(G: nx.DiGraph, path: str | Path, title: str = "") -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch

    lvl = _levels(G)
    for n in G:
        G.nodes[n]["layer"] = lvl[n]
    pos = nx.multipartite_layout(G, subset_key="layer", align="vertical", scale=1.0)
    n_layers = max(lvl.values()) + 1 if lvl else 1
    width = max(10, 4.2 * n_layers)
    height = max(6, 1.7 * max(list(lvl.values()).count(k) for k in set(lvl.values())))
    fig, ax = plt.subplots(figsize=(width, height))
    colors = [G.nodes[n]["color"] for n in G]
    edge_w = [max(0.8, min(5, sum(f for _, f in d["items"]) ** 0.5)) for _, _, d in G.edges(data=True)]
    edge_style = ["dashed" if d.get("waste") else "solid" for _, _, d in G.edges(data=True)]
    nx.draw_networkx_edges(G, pos, ax=ax, width=edge_w, style=edge_style, edge_color="#7f8c8d",
                           arrows=True, arrowsize=14, node_size=3000, connectionstyle="arc3,rad=0.05")
    edge_labels = {(u, v): "\n".join(f"{i} {f:.3g}/s" for i, f in d["items"]) for u, v, d in G.edges(data=True)}
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=6.5, ax=ax, label_pos=0.5,
                                 bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.8))
    for n, (x, y) in pos.items():
        d = G.nodes[n]
        ax.text(x, y, d["label"], ha="center", va="center", fontsize=7.5,
                color="white" if d["color"] in (RED, BLUE) else "black",
                bbox=dict(boxstyle="round,pad=0.4", fc=d["color"],
                          ec="#641e16" if d.get("bottleneck") else "#34495e",
                          lw=3 if d.get("bottleneck") else 1))
    ax.legend(handles=[Patch(color=RED, label="goulot (marge ≈ 0)"), Patch(color=ORANGE, label="utilisation ≥ 90 %"),
                       Patch(color=GREEN, label="marge disponible"), Patch(color=SAND, label="ressource brute"),
                       Patch(color=BLUE, label="sortie"), Patch(color=GREY, label="surplus (perte de déséquilibre)")],
              loc="lower center", ncol=6, fontsize=8, frameon=False, bbox_to_anchor=(0.5, -0.06))
    ax.set_title(title, fontsize=13)
    ax.axis("off")
    ax.margins(0.12, 0.12)
    path = Path(path)
    fig.savefig(path, dpi=130, bbox_inches="tight")
    plt.close(fig)
    return path


def draw_line(problem: Problem, sol: Solution, path: str | Path, report=None, title: str = "",
              util=None, engine: str = "auto") -> Path:
    """Dessine la ligne ; ``engine`` = auto | graphviz | matplotlib."""
    G = line_graph(problem, sol, report, util)
    title = title or f"{problem.name} — {sol.method}"
    if engine in ("auto", "graphviz"):
        out = render_graphviz(G, path, title)
        if out is not None:
            return out
        if engine == "graphviz":
            raise RuntimeError("Graphviz (dot) introuvable ; utiliser engine='matplotlib'")
    return render_matplotlib(G, path, title)
