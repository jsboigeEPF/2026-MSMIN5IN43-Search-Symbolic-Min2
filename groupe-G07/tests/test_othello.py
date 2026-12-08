import pytest

from src.jeu.othello import BLANC, NOIR, PASSE, VIDE, Etat, case_depuis_nom, etat_initial, nom_case


def plateau_vide(n):
    return [VIDE] * (n * n)


def test_position_initiale_8x8():
    e = etat_initial(8)
    assert e.score() == (2, 2)
    assert e.joueur == NOIR
    assert sorted(nom_case(c, 8) for c in e.coups_legaux()) == ["c4", "d3", "e6", "f5"]


def test_position_initiale_6x6():
    e = etat_initial(6)
    assert e.score() == (2, 2)
    assert len(e.coups_legaux()) == 4


@pytest.mark.parametrize("n", [3, 5, 2])
def test_taille_invalide(n):
    with pytest.raises(ValueError):
        etat_initial(n)


def test_premier_coup_retourne_un_pion():
    e = etat_initial(8).jouer(case_depuis_nom("d3", 8))
    assert e.score() == (4, 1)
    assert e.plateau[case_depuis_nom("d4", 8)] == NOIR
    assert e.joueur == BLANC


def test_retournement_dans_plusieurs_directions():
    p = plateau_vide(4)
    for i in (0, 2, 8):
        p[i] = NOIR
    for i in (5, 6, 9):
        p[i] = BLANC
    e = Etat(tuple(p), NOIR, 4)
    assert e.nb_retournes(10) == 3
    apres = e.jouer(10)
    assert all(apres.plateau[i] == NOIR for i in (5, 6, 9, 10))
    assert apres.score() == (7, 0)


def test_coup_illegal_refuse():
    e = etat_initial(8)
    with pytest.raises(ValueError):
        e.jouer(0)            # case vide qui n'encadre rien
    with pytest.raises(ValueError):
        e.jouer(case_depuis_nom("d4", 8))  # case occupée
    with pytest.raises(ValueError):
        e.jouer(64)           # hors plateau


def test_passe_obligatoire():
    p = plateau_vide(4)
    p[0], p[1] = BLANC, NOIR  # Noir ne peut rien encadrer, Blanc peut jouer en 2
    e = Etat(tuple(p), NOIR, 4)
    assert e.coups_legaux() == [PASSE]
    assert not e.est_terminal()
    apres = e.jouer(PASSE)
    assert apres.joueur == BLANC
    assert apres.coups_legaux() == [2]


def test_passe_interdite_si_coup_legal():
    with pytest.raises(ValueError):
        etat_initial(8).jouer(PASSE)


def test_fin_de_partie_un_seul_camp():
    p = plateau_vide(4)
    p[0] = p[5] = NOIR
    e = Etat(tuple(p), BLANC, 4)
    assert e.est_terminal()
    assert e.coups_legaux() == []
    assert e.gagnant() == NOIR
    with pytest.raises(ValueError):
        e.jouer(PASSE)


def test_match_nul_plateau_plein():
    p = [NOIR] * 8 + [BLANC] * 8
    e = Etat(tuple(p), NOIR, 4)
    assert e.est_terminal()
    assert e.gagnant() == 0


def test_notation_aller_retour():
    for c in range(64):
        assert case_depuis_nom(nom_case(c, 8), 8) == c
    assert case_depuis_nom("passe", 8) == PASSE


def test_affichage():
    texte = str(etat_initial(8))
    assert "a b c d e f g h" in texte
    assert "X=2 O=2" in texte
