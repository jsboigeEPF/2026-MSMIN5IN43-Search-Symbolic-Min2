import pytest

from src.agents.baselines import agent_aleatoire, agent_glouton
from src.jeu.partie import jouer_partie
from src.jeu.othello import PASSE, etat_initial
from src.verification.verificateur import verifier_partie


def partie_aleatoire(n=6, graine=0):
    return jouer_partie(agent_aleatoire(graine), agent_aleatoire(graine + 1000), n)


def test_partie_valide_acceptee():
    p = partie_aleatoire()
    assert verifier_partie(p.n, p.coups, p.score) == []


def test_coup_illegal_detecte():
    p = partie_aleatoire()
    coups = list(p.coups)
    coups[0] = 0  # coin vide au premier coup : n'encadre rien
    assert any("illégale" in e for e in verifier_partie(p.n, coups))


def test_case_hors_plateau_detectee():
    assert verifier_partie(6, [99], partie_finie=False)


def test_mauvais_score_detecte():
    p = partie_aleatoire()
    noirs, blancs = p.score
    erreurs = verifier_partie(p.n, p.coups, (noirs + 1, blancs - 1))
    assert any("score" in e for e in erreurs)


def test_passe_injustifiee_detectee():
    assert any("passe" in e for e in verifier_partie(8, [PASSE], partie_finie=False))


def test_partie_inachevee_detectee():
    p = partie_aleatoire()
    debut = p.coups[:5]
    assert verifier_partie(p.n, debut)                       # déclarée finie : refusée
    assert verifier_partie(p.n, debut, partie_finie=False) == []


@pytest.mark.parametrize("n,nb", [(4, 200), (6, 200), (8, 30)])
def test_parties_aleatoires_validees_par_le_verificateur(n, nb):
    """Le moteur et le vérificateur, écrits séparément, doivent toujours être d'accord."""
    for g in range(nb):
        p = partie_aleatoire(n, g)
        assert verifier_partie(p.n, p.coups, p.score) == [], f"graine {g}"
        noirs, blancs = p.score
        assert p.gagnant == (noirs > blancs) - (noirs < blancs)


def test_les_passes_apparaissent_et_sont_validees():
    """Sur 4x4 les passes sont fréquentes : on vérifie qu'on en rencontre vraiment."""
    parties = [partie_aleatoire(4, g) for g in range(200)]
    assert any(PASSE in p.coups for p in parties)


def test_glouton_maximise_les_retournements():
    agent = agent_glouton(0)
    etat = etat_initial(8)
    for _ in range(20):
        if etat.est_terminal():
            break
        coup = agent(etat)
        assert etat.nb_retournes(coup) == max(etat.nb_retournes(c) for c in etat.coups_legaux())
        etat = etat.jouer(coup)


def test_glouton_contre_aleatoire_valide():
    for g in range(20):
        p = jouer_partie(agent_glouton(g), agent_aleatoire(g), 6)
        assert verifier_partie(p.n, p.coups, p.score) == []


def test_agent_aleatoire_reproductible():
    a = jouer_partie(agent_aleatoire(7), agent_aleatoire(8), 6).coups
    b = jouer_partie(agent_aleatoire(7), agent_aleatoire(8), 6).coups
    assert a == b
