"""Vérification croisée avec TweetyProject 1.30.

Ces tests sont *sautés* (et non désactivés) si Java, JPype ou les JAR sont
absents : lancez d'abord ``python scripts/download_tweety.py``.
Le motif du saut s'affiche avec ``pytest -rs``.
"""
import pytest

from adf_g01 import parse_adf
from adf_g01.generators import EXAMPLES, random_adf, random_bipolar_adf
from adf_g01.semantics import SEMANTICS, compute

tweety_bridge = pytest.importorskip("adf_g01.tweety_bridge")

try:
    tweety_bridge.start()
    REASON = None
except tweety_bridge.TweetyUnavailable as e:  # pragma: no cover
    REASON = str(e)

pytestmark = pytest.mark.skipif(REASON is not None, reason=f"Tweety indisponible : {REASON}")


@pytest.mark.parametrize("name", sorted(EXAMPLES))
@pytest.mark.parametrize("kind", SEMANTICS)
def test_examples_match_tweety(name, kind):
    adf = parse_adf(EXAMPLES[name])
    assert compute(adf, kind) == tweety_bridge.compute(adf, kind)


@pytest.mark.parametrize("seed", range(30))
@pytest.mark.parametrize("kind", SEMANTICS)
def test_random_match_tweety(seed, kind):
    gen = random_adf if seed % 2 else random_bipolar_adf
    adf = gen(4 + seed % 6, 3, seed=1000 + seed)
    assert compute(adf, kind) == tweety_bridge.compute(adf, kind)


@pytest.mark.parametrize("kind", SEMANTICS)
def test_both_tweety_solvers_agree(kind):
    adf = random_adf(7, 3, seed=7)
    assert tweety_bridge.compute(adf, kind, "native") == tweety_bridge.compute(adf, kind, "pysat")
