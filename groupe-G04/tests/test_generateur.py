


import pytest

from src.specs import plaque, ipv4, nir, courriel
from src.generateur import generer_valides, generer_quasi_valides


SPECS = [plaque, ipv4, nir, courriel]


@pytest.mark.parametrize('module', [
    plaque, ipv4, nir,
    pytest.param(courriel, marks=pytest.mark.xfail(
        reason="Génération instable : Z3 dépasse souvent le délai (voir rapport, Limites)",
        strict=False)),
], ids=lambda m: m.NOM)
def test_valides_sont_valides(module):
    valides = generer_valides(module, n=5)
    assert valides
    assert all(module.est_valide(v) for v in valides)




@pytest.mark.parametrize('module', SPECS, ids=lambda m: m.NOM)
def test_quasi_valides_sont_invalides(module):
    quasi = generer_quasi_valides(module, n_par_regle=2)
    assert quasi
    assert not any(module.est_valide(q) for q in quasi)


