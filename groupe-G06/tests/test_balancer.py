import copy
import json

import pytest

from balancer.analysis import analyze
from balancer.baseline import solve_baseline
from balancer.factorio import SCENARIOS, scenario
from balancer.generator import generate
from balancer.model import (Item, Machine, Problem, Recipe, Solution, MAX_OUTPUT, MIN_MACHINES,
                            item_balance, utilization)
from balancer.solvers import solve_cpsat, solve_lp, solve_mip
from balancer.verifier import check_static, simulate


def key(p):
    return "debit" if p.mode == MAX_OUTPUT else "cout"


# ------------------------------------------------------------------ petits cas faits à la main
def chain_problem(mode=MIN_MACHINES, furnace_limit=None, loss=0.0):
    """minerai -> plaque (four, 3.2 s) -> engrenage (2 plaques, asm 0.5 s)."""
    return Problem(
        name="chaine",
        machines={"four": Machine("four", "smelting", 1.0, 1, furnace_limit),
                  "asm": Machine("asm", "crafting", 0.5, 2)},
        items={"ore": Item("ore"), "plate": Item("plate", loss=loss), "gear": Item("gear")},
        recipes={"plate": Recipe("plate", {"ore": 1}, {"plate": 1}, 3.2, "smelting"),
                 "gear": Recipe("gear", {"plate": 2}, {"gear": 1}, 0.5, "crafting")},
        supply={"ore": None}, mode=mode, targets={"gear": 1.0})


def test_hand_computed_ratio():
    # 1 engrenage/s -> 2 plaques/s -> 2*3.2 = 6.4 fours -> 7 fours ; 1 * 0.5 / 0.5 = 1 asm
    p = chain_problem()
    for solve in (solve_cpsat, solve_mip):
        s = solve(p)
        assert s.status == "OPTIMAL"
        assert s.machines["plate"] == {"four": 7}
        assert s.machines["gear"] == {"asm": 1}
        assert s.objectives["cout"] == 7 * 1 + 1 * 2
    lp = solve_lp(p)
    assert lp.machines["plate"]["four"] == pytest.approx(6.4)


def test_losses_increase_requirements():
    s0 = solve_lp(chain_problem())
    s1 = solve_lp(chain_problem(loss=0.2))
    # il faut produire 2 / 0.8 = 2.5 plaques/s
    assert s1.rates["plate"] == pytest.approx(2.5, rel=1e-6)
    assert s1.objectives["cout"] > s0.objectives["cout"]


def test_max_output_and_bottleneck_on_chain():
    p = chain_problem(MAX_OUTPUT, furnace_limit=4)
    s = solve_cpsat(p)
    # 4 fours -> 4/3.2 = 1.25 plaques/s -> 0.625 engrenage/s
    assert s.objectives["debit"] == pytest.approx(0.625, abs=1e-3)
    rep = analyze(p, s)
    assert "plate" in rep.bottlenecks()
    assert "gear" not in rep.bottlenecks() or rep.margin("gear") <= 1e-3


# ------------------------------------------------------------------ scénarios Factorio
@pytest.mark.parametrize("name", SCENARIOS)
def test_scenarios_all_methods_verified(name):
    p = scenario(name)
    sols = {"baseline": solve_baseline(p), "glop": solve_lp(p), "scip": solve_mip(p), "cpsat": solve_cpsat(p)}
    for m, s in sols.items():
        assert s.feasible, (m, s.status)
        st = check_static(p, s)
        assert st.ok, (m, st.violations)
        sim = simulate(p, s)
        assert sim.confirmed, (m, sim.messages)
    k = key(p)
    c, sc, lp, b = (sols[x].objectives[k] for x in ("cpsat", "scip", "glop", "baseline"))
    if p.mode == MIN_MACHINES:
        assert c == pytest.approx(sc)              # deux solveurs exacts : même optimum
        assert lp <= c + 1e-6                      # la relaxation est une borne inférieure
        assert c <= b + 1e-6                       # l'optimum bat (ou égale) la baseline
    else:
        assert c == pytest.approx(sc, abs=2e-3)    # discrétisation CP-SAT au 1e-4
        assert lp >= c - 1e-6
        assert c >= b - 2e-3


def test_red_science_known_ratio():
    p = scenario("red-science")
    s = solve_cpsat(p)
    # 1 pack/s, 5 s par pack -> vitesse cumulée >= 5 pour les assembleurs de packs
    cap = sum(p.machines[m].speed * n for m, n in s.machines["automation-science-pack"].items())
    assert cap >= 5 - 1e-9
    assert max(utilization(p, s).values()) <= 1 + 1e-9


def test_belts_step_function():
    p = scenario("red-green")
    s = solve_cpsat(p)
    bal = item_balance(p, s)
    tiers = {b.name: b.capacity for b in p.belts}
    for it, d in s.belts.items():
        cap = sum(tiers[t] * n for t, n in d.items())
        assert cap >= bal[it]["production"] + bal[it]["supply"] - 1e-3
    assert s.belts, "des convoyeurs doivent être posés"


def test_multi_product_ratio_respected():
    p = scenario("science-mix-limited")
    s = solve_cpsat(p)
    a, b = s.outputs["automation-science-pack"], s.outputs["logistic-science-pack"]
    assert min(a, b) == pytest.approx(s.objectives["debit"], abs=1e-3)
    assert s.total_machines() <= 60


# ------------------------------------------------------------------ le vérificateur détecte les erreurs
def test_verifier_detects_removed_machine():
    p = scenario("red-science")
    s = solve_cpsat(p)
    bad = copy.deepcopy(s)
    rn = "automation-science-pack"
    m = next(iter(bad.machines[rn]))
    bad.machines[rn][m] -= 2
    st = check_static(p, bad)
    assert not st.ok and any("capacité" in v for v in st.violations)
    sim = simulate(p, bad)
    assert not sim.confirmed
    assert sim.outputs["automation-science-pack"] < 1.0


def test_verifier_detects_bad_balance_and_supply():
    p = scenario("electronic-limited")
    s = solve_cpsat(p)
    bad = copy.deepcopy(s)
    bad.outputs["electronic-circuit"] *= 1.5
    assert any("bilan" in v for v in check_static(p, bad).violations)
    assert not simulate(p, bad).confirmed
    bad2 = copy.deepcopy(s)
    bad2.supply["iron-ore"] = 999
    assert any("plafond" in v for v in check_static(p, bad2).violations)


def test_verifier_detects_fractional_and_limits():
    p = scenario("electronic-limited")
    s = solve_cpsat(p)
    bad = copy.deepcopy(s)
    rn = next(iter(bad.machines))
    m = next(iter(bad.machines[rn]))
    bad.machines[rn][m] += 0.5
    assert any("non entier" in v for v in check_static(p, bad).violations)
    bad.machines[rn]["assembling-machine-3"] = 50
    assert any("parc" in v or "catégorie" in v for v in check_static(p, bad).violations)


# ------------------------------------------------------------------ générateur
def test_generator_reproducible_and_valid():
    a = generate(seed=7, depth=5, branching=3, loss_max=0.03, alt_prob=0.3)
    b = generate(seed=7, depth=5, branching=3, loss_max=0.03, alt_prob=0.3)
    assert json.dumps(a.to_dict(), sort_keys=True) == json.dumps(b.to_dict(), sort_keys=True)
    a.validate()
    assert len(a.recipes) >= 2


@pytest.mark.parametrize("seed", range(6))
@pytest.mark.parametrize("mode", [MIN_MACHINES, MAX_OUTPUT])
def test_generated_instances_end_to_end(seed, mode):
    p = generate(seed=seed, depth=4, branching=3, mode=mode, loss_max=0.03, alt_prob=0.2)
    s = solve_cpsat(p, time_limit=20)
    assert s.feasible
    assert check_static(p, s).ok
    assert simulate(p, s).confirmed
    lp = solve_lp(p)
    if mode == MIN_MACHINES:
        assert lp.objectives["cout"] <= s.objectives["cout"] + 1e-6
    else:
        assert lp.objectives["debit"] >= s.objectives["debit"] - 1e-6


def test_json_roundtrip(tmp_path):
    p = scenario("red-green-lossy")
    p.save(tmp_path / "p.json")
    q = Problem.load(tmp_path / "p.json")
    assert q.to_dict() == p.to_dict()
    s = solve_cpsat(q)
    s.save(tmp_path / "s.json")
    s2 = Solution.load(tmp_path / "s.json")
    assert check_static(q, s2).ok
