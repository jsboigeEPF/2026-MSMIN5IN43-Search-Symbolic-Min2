"""Le vérificateur doit rejeter les fausses solutions (sinon il ne prouve rien)."""
import pytest

from adf_g01 import parse_adf
from adf_g01.generators import EXAMPLES, random_adf
from adf_g01.semantics import compute, gamma
from adf_g01 import verifier


def test_rejects_non_admissible():
    adf = parse_adf(EXAMPLES["support"])
    bad = adf.interpretation({"c": True})  # c accepté alors que b est indécis
    rep = verifier.check(adf, bad, "admissible")
    assert not rep and "c" in rep.violations[0]


def test_rejects_non_maximal_preferred():
    adf = parse_adf(EXAMPLES["joint_attack_contested"])
    g = compute(adf, "grounded")[0]
    assert verifier.check(adf, g, "complete")
    assert not verifier.check(adf, g, "preferred")


def test_rejects_non_minimal_grounded():
    adf = parse_adf(EXAMPLES["self_support"])
    assert not verifier.check(adf, adf.interpretation({"a": True, "b": False}), "grounded")


def test_rejects_wrong_model():
    adf = parse_adf(EXAMPLES["odd_cycle"])
    assert not verifier.check(adf, adf.interpretation({"a": True, "b": False, "c": True}), "model")
    assert not verifier.check(adf, adf.all_undecided(), "model")


def test_detects_missing_and_extra():
    adf = parse_adf(EXAMPLES["xor"])
    pref = compute(adf, "preferred")
    rep = verifier.check_exhaustive(adf, pref[:1], "preferred")
    assert not rep and "manquante" in rep.violations[0]
    rep = verifier.check_exhaustive(adf, pref + [adf.all_undecided()], "preferred")
    assert not rep and any("en trop" in m for m in rep.violations)


def test_rejects_wrong_size():
    adf = parse_adf(EXAMPLES["xor"])
    from adf_g01.adf import Interpretation
    assert not verifier.check(adf, Interpretation([True]), "complete")


@pytest.mark.parametrize("seed", range(30))
def test_reference_gamma_matches_fast_gamma(seed):
    import itertools
    from adf_g01.adf import Interpretation
    adf = random_adf(5, 3, seed=seed)
    for values in itertools.islice(itertools.product((True, False, None), repeat=5), 0, 243, 7):
        v = Interpretation(values)
        assert gamma(adf, v) == verifier.gamma_reference(adf, v)


def test_limits():
    adf = random_adf(11, 2, seed=0)
    with pytest.raises(ValueError):
        verifier.check_exhaustive(adf, [], "complete")
