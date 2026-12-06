"""Tests des sémantiques : valeurs attendues à la main, accord entre méthodes,
contrôle par le vérificateur indépendant, équivalence avec Dung."""
import pytest

from adf_g01 import parse_adf
from adf_g01.dung import AF
from adf_g01.generators import EXAMPLES, random_adf, random_af, random_bipolar_adf
from adf_g01.semantics import SEMANTICS, Stats, compute, gamma, grounded
from adf_g01 import verifier

T, F, U = True, False, None


def fmt(adf, vs):
    return [adf.format(v) for v in vs]


# ------------------------------------------------ résultats calculés à la main
def test_support_example():
    adf = parse_adf(EXAMPLES["support"])  # a fait, a soutient b, b attaque c
    assert compute(adf, "grounded") == [adf.interpretation({"a": T, "b": T, "c": F})]
    assert compute(adf, "preferred") == compute(adf, "grounded")


def test_joint_attack_example():
    adf = parse_adf(EXAMPLES["joint_attack"])
    assert fmt(adf, compute(adf, "grounded")) == ["{a:t, b:t, c:f}"]


def test_joint_attack_contested():
    adf = parse_adf(EXAMPLES["joint_attack_contested"])
    assert fmt(adf, compute(adf, "grounded")) == ["{a:t, b:u, c:u, d:u}"]
    assert fmt(adf, compute(adf, "preferred")) == ["{a:t, b:t, c:f, d:f}", "{a:t, b:f, c:t, d:t}"]


def test_self_support_not_grounded():
    adf = parse_adf(EXAMPLES["self_support"])
    assert fmt(adf, compute(adf, "grounded")) == ["{a:u, b:u}"]
    assert fmt(adf, compute(adf, "model")) == ["{a:t, b:f}", "{a:f, b:t}"]


def test_odd_cycle():
    adf = parse_adf(EXAMPLES["odd_cycle"])
    assert compute(adf, "model") == []
    assert fmt(adf, compute(adf, "preferred")) == ["{a:u, b:u, c:u}"]


def test_gamma_is_exact_on_tautology():
    # φ_c = a ∨ ¬a : Γ doit dire t même si a est indécis (Kleene dirait u)
    adf = parse_adf("s(a). s(c). ac(a,a). ac(c,or(a,neg(a))).")
    assert gamma(adf, adf.all_undecided()) == adf.interpretation({"c": T})


def test_grounded_trace_is_increasing():
    adf = parse_adf(EXAMPLES["support"])
    trace = []
    grounded(adf, trace=trace)
    assert len(trace) == 4  # ∅ → a → a,b → a,b,¬c
    assert all(x.leq_info(y) for x, y in zip(trace, trace[1:]))


# ------------------------------------------------- accord entre les méthodes
@pytest.mark.parametrize("seed", range(40))
@pytest.mark.parametrize("kind", SEMANTICS)
def test_methods_agree_and_verified(seed, kind):
    gen = random_adf if seed % 2 else random_bipolar_adf
    adf = gen(3 + seed % 5, 3, seed=seed)
    ref = compute(adf, kind, "naive")
    assert compute(adf, kind, "backtracking") == ref
    assert compute(adf, kind, "sat") == ref
    verifier.check_or_raise(adf, ref, kind, exhaustive=True)


def test_backtracking_prunes():
    adf = random_adf(9, 3, seed=1)
    s_naive, s_bt = Stats(), Stats()
    compute(adf, "complete", "naive", s_naive)
    compute(adf, "complete", "backtracking", s_bt)
    assert s_bt.nodes < s_naive.nodes / 10


def _big_or_adf(n_facts, n_open):
    facts = [f"x{i}" for i in range(n_facts)]
    opened = [f"y{i}" for i in range(n_open)]
    text = " ".join(f"s({a})." for a in facts + opened) + " s(r).\n"
    text += "".join(f"ac({a},c(v))." for a in facts)
    text += "".join(f"ac({a},{a})." for a in opened)  # auto-support : reste indécis
    phi = (facts + opened)[0]
    for a in (facts + opened)[1:]:
        phi = f"or({phi},{a})"
    return parse_adf(text + f"ac(r,{phi}).\n")


def test_simplification_avoids_sat():
    adf = _big_or_adf(3, 8)
    st = Stats()
    v = adf.interpretation({"x0": True})
    assert gamma(adf, v, enum_limit=4, stats=st)[adf.index["r"]] is True
    assert st.sat_calls == 0  # x0 vrai rend la disjonction vraie sans SAT
    assert compute(adf, "grounded", enum_limit=4)[0][adf.index["r"]] is True


def test_many_open_parents_use_sat():
    adf = _big_or_adf(0, 8)
    st = Stats()
    g = compute(adf, "grounded", stats=st, enum_limit=4)
    assert g[0][adf.index["r"]] is None
    assert st.sat_calls > 0
    assert compute(adf, "complete", "sat") == compute(adf, "complete", "backtracking")


def test_unknown_semantics_and_method():
    adf = parse_adf(EXAMPLES["xor"])
    with pytest.raises(ValueError):
        compute(adf, "stable-ish")
    with pytest.raises(ValueError):
        compute(adf, "complete", "magic")


# ---------------------------------------------- équivalence ADF(AF) ↔ Dung
@pytest.mark.parametrize("seed", range(60))
def test_af_translation_matches_dung(seed):
    af = random_af(3 + seed % 5, 0.3, seed=seed)
    adf = af.to_adf()
    assert compute(adf, "grounded") == [af.labelling(af.grounded_extension())]
    assert set(compute(adf, "complete")) == {af.labelling(e) for e in af.complete_extensions()}
    assert set(compute(adf, "preferred")) == {af.labelling(e) for e in af.preferred_extensions()}
    assert set(compute(adf, "admissible")) == set(af.admissible_labellings())
    assert set(compute(adf, "model")) == {af.labelling(e) for e in af.stable_extensions()}


def test_dung_basics():
    af = AF(["a", "b", "c"], {("a", "b"), ("b", "c")})
    assert af.grounded_extension() == {"a", "c"}
    assert af.preferred_extensions() == [frozenset({"a", "c"})]
    assert not af.conflict_free({"a", "b"})
