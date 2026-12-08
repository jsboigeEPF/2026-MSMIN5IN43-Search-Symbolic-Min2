"""Vérificateur indépendant.

Il ne réutilise ni la formulation ni les solveurs : il relit le problème brut et la solution
(débits, machines, approvisionnements, sorties) et :

1. :func:`check_static` recompte toutes les contraintes violées (bilans matière avec pertes,
   capacités, parc de machines, ressources, demandes/ratios, convoyeurs, intégrité) ;
2. :func:`simulate` simule la ligne pas à pas, machine par machine, avec des crafts discrets,
   des tampons d'entrée bornés et des répartiteurs (« splitters ») qui partagent chaque item
   entre ses consommateurs selon les proportions du plan ; ce qui ne trouve pas de place
   reste sur le convoyeur (refoulement) et est re-proposé au pas suivant. Le débit de sortie mesuré en régime
   permanent doit confirmer celui annoncé par le solveur.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import copy
from math import floor
from typing import Dict, List

from .model import Problem, Solution, MIN_MACHINES


# ============================================================================ contrôle statique
@dataclass
class StaticReport:
    violations: List[str] = field(default_factory=list)
    lam: float = 0.0                    # débit commun atteint (min_i sortie_i / ratio_i)

    @property
    def ok(self) -> bool:
        return not self.violations


def check_static(problem: Problem, sol: Solution, rel_tol: float = 1e-6, abs_tol: float = 2e-3
                 ) -> StaticReport:
    """``abs_tol`` (items/s) couvre la discrétisation au millième de CP-SAT."""
    rep = StaticReport()
    V = rep.violations

    def tol(x):
        return abs_tol + rel_tol * abs(x)

    rates = {r: sol.rates.get(r, 0.0) for r in problem.recipes}
    for r, x in sol.rates.items():
        if r not in problem.recipes:
            V.append(f"recette inconnue dans la solution : {r}")
    # --- machines : types autorisés, intégrité, positivité
    count_by_type: Dict[str, float] = {}
    for rn, d in sol.machines.items():
        rec = problem.recipes.get(rn)
        if rec is None:
            V.append(f"machines affectées à une recette inconnue : {rn}")
            continue
        for m, n in d.items():
            mach = problem.machines.get(m)
            if mach is None:
                V.append(f"{rn} : machine inconnue {m}")
                continue
            ok_cat = (m in rec.machines) if rec.machines else (mach.category == rec.category)
            if not ok_cat:
                V.append(f"{rn} : la machine {m} ne sait pas faire la catégorie {rec.category}")
            if n < -1e-9:
                V.append(f"{rn} : nombre de {m} négatif ({n})")
            if sol.integral and abs(n - round(n)) > 1e-6:
                V.append(f"{rn} : nombre de {m} non entier ({n})")
            count_by_type[m] = count_by_type.get(m, 0.0) + n
    # --- débits et capacité
    for rn, rec in problem.recipes.items():
        x = rates[rn]
        if x < -1e-9:
            V.append(f"{rn} : débit négatif ({x})")
        cap = sum(problem.machines[m].speed * n for m, n in sol.machines.get(rn, {}).items()
                  if m in problem.machines)
        if x * rec.time > cap + tol(cap) * rec.time:
            V.append(f"capacité dépassée pour {rn} : besoin {x * rec.time:.4f} > {cap:.4f} (vitesse×machines)")
    # --- parc de machines
    for m, c in count_by_type.items():
        lim = problem.machines[m].limit
        if lim is not None and c > lim + 1e-6:
            V.append(f"parc dépassé pour {m} : {c} > {lim}")
    if problem.machine_limit_total is not None:
        tot = sum(count_by_type.values())
        if tot > problem.machine_limit_total + 1e-6:
            V.append(f"parc total dépassé : {tot} > {problem.machine_limit_total}")
    # --- ressources brutes
    for it, q in sol.supply.items():
        if it not in problem.supply:
            if q > 1e-9:
                V.append(f"{it} n'est pas une ressource brute mais est approvisionné")
            continue
        cap = problem.supply[it]
        if q < -1e-9:
            V.append(f"approvisionnement négatif pour {it}")
        if cap is not None and q > cap + tol(cap):
            V.append(f"ressource {it} : {q:.4f}/s > plafond {cap}")
    # --- bilans matière (flot généralisé : gains = productivité, pertes = manutention)
    flow: Dict[str, float] = {}
    for it, item in problem.items.items():
        prod = 0.0
        cons = 0.0
        for rn, rec in problem.recipes.items():
            if it in rec.outputs:
                prod += rec.outputs[it] * (1 + rec.productivity) * (1 - item.loss) * rates[rn]
            if it in rec.inputs:
                cons += rec.inputs[it] * rates[rn]
        sup = sol.supply.get(it, 0.0) if it in problem.supply else 0.0
        out = sol.outputs.get(it, 0.0)
        flow[it] = prod + sup
        if prod + sup + tol(prod + sup) < cons + out:
            V.append(f"bilan de {it} violé : produit+fourni {prod + sup:.4f} < consommé+sorti {cons + out:.4f}")
    # --- objectifs de production
    if problem.mode == MIN_MACHINES:
        for it, d in problem.targets.items():
            o = sol.outputs.get(it, 0.0)
            if o + tol(d) < d:
                V.append(f"demande non satisfaite pour {it} : {o:.4f} < {d}")
        rep.lam = 1.0
    else:
        rep.lam = min(sol.outputs.get(it, 0.0) / r for it, r in problem.targets.items())
    # --- convoyeurs
    if problem.belts:
        tiers = {b.name: b.capacity for b in problem.belts}
        for it, q in flow.items():
            if problem.items[it].fluid or q <= 1e-9:
                continue
            cap = sum(tiers.get(t, 0) * n for t, n in sol.belts.get(it, {}).items())
            if cap + tol(cap) < q:
                V.append(f"convoyeurs insuffisants pour {it} : {q:.3f}/s > capacité {cap}")
            for t, n in sol.belts.get(it, {}).items():
                if sol.integral and abs(n - round(n)) > 1e-6:
                    V.append(f"nombre de convoyeurs non entier pour {it}")
    return rep


# ============================================================================ simulation
@dataclass
class SimReport:
    horizon: float
    warmup: float
    dt: float
    outputs: Dict[str, float]           # débit mesuré par cible (items/s)
    utilization: Dict[str, float]       # taux d'occupation mesuré des groupes
    crafts_rate: Dict[str, float]       # crafts/s mesurés
    waste: Dict[str, float]             # items/s qui s'accumulent sur les convoyeurs (surplus)
    lost: Dict[str, float]              # items/s perdus en manutention
    starved: Dict[str, float]           # fraction du temps où le groupe manque d'entrées
    confirmed: bool
    messages: List[str] = field(default_factory=list)


def _machine_speeds(problem: Problem, sol: Solution, rn: str) -> List[float]:
    """Liste des vitesses individuelles ; une machine fractionnaire (PL) devient une machine lente."""
    out = []
    for m, n in sol.machines.get(rn, {}).items():
        sp = problem.machines[m].speed
        k = floor(n + 1e-9)
        out += [sp] * k
        frac_part = n - k
        if frac_part > 1e-6:
            out.append(sp * frac_part)
    return out


def simulate(problem: Problem, sol: Solution, horizon: float | None = None, dt: float | None = None,
             max_horizon: float = 6000.0, rel_tol: float = 0.03) -> SimReport:
    """Simule la ligne ; ``horizon`` = durée minimale, ``max_horizon`` = durée maximale (s)."""
    P = problem
    recs = list(P.recipes.values())
    speeds = {r.name: _machine_speeds(P, sol, r.name) for r in recs}
    rates = {r.name: sol.rates.get(r.name, 0.0) for r in recs}

    # pas de temps et horizon adaptés à la ligne
    cycles = [r.time / problem.machines[m].speed for r in recs for m in sol.machines.get(r.name, {})]
    min_cycle = min(cycles) if cycles else 1.0
    max_cycle = max(cycles) if cycles else 1.0
    dt = dt or max(0.005, min(0.05, min_cycle / 10))
    horizon = horizon or max(300.0, 30 * max_cycle)

    # répartiteurs : parts prévues par consommateur (recette ou puits de sortie)
    shares: Dict[str, Dict[str, float]] = {}
    for it in P.items:
        dem = {r.name: r.inputs[it] * rates[r.name] for r in recs if it in r.inputs}
        if it in P.targets:
            dem["__sink__"] = sol.outputs.get(it, 0.0)
        tot = sum(dem.values())
        shares[it] = {k: v / tot for k, v in dem.items() if v > 0} if tot > 1e-12 else {}

    # tampons d'entrée : ~10 s de consommation prévue. Ils sont amorcés à moitié (une usine
    # réelle démarre avec un stock) ; ce stock fini s'épuise en quelques dizaines de secondes
    # si le plan est déficitaire, bien avant les fenêtres de mesure.
    bufcap = {r.name: {it: 2 * a + a * rates[r.name] * 10 for it, a in r.inputs.items()} for r in recs}
    buf = {r.name: {it: c / 2 for it, c in bufcap[r.name].items()} for r in recs}
    # démarrage « à chaud » : chaque groupe a déjà round(u·n) machines en cours de cycle
    # (u = utilisation prévue), avec des avancements étalés. Cela matérialise l'en-cours d'une
    # usine en régime permanent ; c'est indispensable pour les boucles de recyclage, dont le
    # stock de « catalyseur » ne peut pas se reconstituer si le plan est exactement équilibré.
    progress = {}
    for r in recs:
        sp = speeds[r.name]
        cap = sum(sp)
        u = min(1.0, rates[r.name] * r.time / cap) if cap > 0 else 0.0
        k_busy = int(round(u * len(sp)))
        progress[r.name] = [((j + 0.5) / max(1, k_busy)) * r.time if j < k_busy else None
                            for j in range(len(sp))]  # None = au repos
    sink = {it: 0.0 for it in P.targets}
    waste = {it: 0.0 for it in P.items}   # contenu des convoyeurs en attente (surplus accumulé)
    lost = {it: 0.0 for it in P.items}
    starved = {r.name: 0.0 for r in recs}
    crafts = {r.name: 0.0 for r in recs}

    def try_start(r) -> bool:
        b = buf[r.name]
        if all(b[it] >= a - 1e-9 for it, a in r.inputs.items()):
            for it, a in r.inputs.items():
                b[it] -= a
            return True
        return False

    def step_once():
        pool = {it: 0.0 for it in P.items}
        for it in P.supply:
            pool[it] += sol.supply.get(it, 0.0) * dt
        # --- machines
        for r in recs:
            prog = progress[r.name]
            for k, sp in enumerate(speeds[r.name]):
                budget = sp * dt
                while budget > 1e-12:
                    if prog[k] is None:
                        if not try_start(r):
                            starved[r.name] += budget / sp / max(1, len(prog))
                            break
                        prog[k] = 0.0
                    step = min(budget, r.time - prog[k])
                    prog[k] += step
                    budget -= step
                    if prog[k] >= r.time - 1e-12:
                        prog[k] = None
                        crafts[r.name] += 1
                        for it, q in r.outputs.items():
                            made = q * (1 + r.productivity)
                            loss = made * P.items[it].loss
                            pool[it] += made - loss
                            lost[it] += loss
        # --- répartition
        for it in pool:
            amount = pool[it] + waste[it]    # ce qui attend sur le convoyeur est re-proposé
            waste[it] = 0.0
            if amount <= 0:
                continue
            sh = shares[it]
            remaining = amount
            active = dict(sh)
            for _round in range(4):
                if remaining <= 1e-15 or not active:
                    break
                tot = sum(active.values())
                given = 0.0
                full = []
                for c, s in active.items():
                    q = remaining * s / tot
                    if c == "__sink__":
                        sink[it] += q
                        given += q
                        continue
                    space = bufcap[c][it] - buf[c][it]
                    take = min(q, max(0.0, space))
                    buf[c][it] += take
                    given += take
                    if take < q - 1e-15:
                        full.append(c)
                remaining -= given
                for c in full:
                    active.pop(c, None)
            if remaining > 1e-15:
                waste[it] += remaining      # le convoyeur se remplit (refoulement), rien n'est détruit

    # Le régime permanent est détecté par fenêtres successives de durée W : on s'arrête quand
    # le débit de sortie de deux fenêtres consécutives diffère de moins de 0,5 % (au-delà de
    # ``horizon``) ou à ``max_horizon``. Les boucles de recyclage (une recette qui rend une
    # partie de ses entrées) doivent d'abord constituer leur stock : c'est la raison d'être
    # de ce critère adaptatif.
    # Fenêtres assez longues pour contenir ~20 crafts des recettes qui alimentent les sorties.
    tgt_rates = [rates[r.name] for r in recs if rates[r.name] > 1e-9 and set(r.outputs) & set(P.targets)]
    W = max(50.0, 10 * max_cycle, min(4000.0, 20 / min(tgt_rates)) if tgt_rates else 0.0)
    steps_w = max(1, int(round(W / dt)))
    cum = {"sink": sink, "waste": waste, "lost": lost, "starved": starved, "crafts": crafts}

    def snapshot():
        # Comptage « virtuel » : on ajoute la fraction déjà effectuée des crafts en cours, au
        # prorata de la part destinée à la sortie. Cela supprime l'erreur de quantification
        # (un craft entier compté ou non) sur les lignes lentes.
        snap = copy.deepcopy(cum)
        for r in recs:
            done = sum(p / r.time for p in progress[r.name] if p is not None)
            snap["crafts"][r.name] += done
            for it, q in r.outputs.items():
                if it in snap["sink"]:
                    gain = q * (1 + r.productivity) * (1 - P.items[it].loss)
                    snap["sink"][it] += done * gain * shares[it].get("__sink__", 0.0)
        return snap

    snaps = [snapshot()]
    t = 0.0
    while True:
        for _ in range(steps_w):
            step_once()
            t += dt
        snaps.append(snapshot())
        if t >= horizon and len(snaps) >= 4:
            r1 = {i: snaps[-1]["sink"][i] - snaps[-2]["sink"][i] for i in sink}
            r0 = {i: snaps[-2]["sink"][i] - snaps[-3]["sink"][i] for i in sink}
            if all(abs(r1[i] - r0[i]) <= 0.005 * max(r1[i], 1e-3 * W) for i in sink):
                break
        if t >= max_horizon:
            break

    span = 2 * steps_w * dt
    a0, a1 = snaps[-3], snaps[-1]
    d = {k: {x: a1[k][x] - a0[k][x] for x in a1[k]} for k in a1}
    warmup = t - span
    horizon = t
    outputs = {it: v / span for it, v in d["sink"].items()}
    util, crate, starv = {}, {}, {}
    for r in recs:
        cap = sum(speeds[r.name])
        crate[r.name] = d["crafts"][r.name] / span
        # travail effectué / capacité (même définition que l'utilisation planifiée)
        util[r.name] = crate[r.name] * r.time / cap if cap > 0 else 0.0
        starv[r.name] = d["starved"][r.name] / span
    msgs = []
    confirmed = True
    for it, claimed in sol.outputs.items():
        meas = outputs.get(it, 0.0)
        if meas < claimed * (1 - rel_tol) - 1e-6:
            confirmed = False
            msgs.append(f"{it} : simulé {meas:.4f}/s < annoncé {claimed:.4f}/s")
        else:
            msgs.append(f"{it} : simulé {meas:.4f}/s, annoncé {claimed:.4f}/s — OK")
    return SimReport(horizon, warmup, dt, outputs, util, crate,
                     {k: v / span for k, v in d["waste"].items() if v > 1e-9},
                     {k: v / span for k, v in d["lost"].items() if v > 1e-9},
                     starv, confirmed, msgs)


def verify(problem: Problem, sol: Solution, simulate_line: bool = True, **kw):
    st = check_static(problem, sol)
    sim = simulate(problem, sol, **kw) if simulate_line and sol.feasible else None
    return st, sim
