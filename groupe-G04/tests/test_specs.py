

import pytest

from src.specs import plaque, ipv4, nir, courriel


CAS = [
    (plaque, ['AB-123-CD', 'ZZ-999-AA', 'AA-001-AA'],
     ['AI-123-CD', 'SS-123-AB', 'AB-123-SS', 'WW-123-AB', 'AB-000-CD',
      'AB123CD', 'ab-123-cd', 'AB-123-CD\n']),
    (ipv4, ['192.168.1.1', '0.0.0.0', '255.255.255.255'],
     ['256.1.1.1', '01.2.3.4', '1.2.3', '1.2.3.4.5', '1..2.3', '1.2.3.4\n',
      '١.2.3.4']),
    (nir, ['185057800608491', '269054958815780'],
     ['185057800608490', '385057800608491', '185137800608491',
      '185057800600091', '18505780060849']),

    (courriel, ['jean.dupont@exemple.fr', 'a+b@sous.domaine.com', 'x_y%z@a-b.io'],
     ['.jean@ex.fr', 'jean.@ex.fr', 'je..an@ex.fr', 'jean@exfr', 'jean@@ex.fr',
      'jean@ex.fr\n', 'a' * 65 + '@ex.fr']),
]

IDS = [m.NOM for m, _, _ in CAS]


@pytest.mark.parametrize('module, valides, invalides', CAS, ids=IDS)
def test_valides(module, valides, invalides):
    for v in valides:
        assert module.est_valide(v), v



@pytest.mark.parametrize('module, valides, invalides', CAS, ids=IDS)
def test_invalides(module, valides, invalides):
    for v in invalides:
        assert not module.est_valide(v), repr(v)