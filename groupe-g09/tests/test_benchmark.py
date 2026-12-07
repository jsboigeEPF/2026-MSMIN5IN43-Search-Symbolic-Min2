import csv
import json

import pytest

from src import benchmark
from src.benchmark import METHODES, Protocole, comparer_coupes, ecarts, executer


def test_reproductibilite_hors_chronometrage():
    protocole = Protocole((2, 3), (0.0, 200.0), (9, 17), 0.0)

    def sans_temps(lignes):
        return [{k: v for k, v in ligne.items() if k != "secondes"} for ligne in lignes]

    assert sans_temps(executer(protocole)) == sans_temps(executer(protocole))


@pytest.mark.parametrize(
    "frequences, optimum, attendu",
    [(4, 3, (1, 1 / 3)), (3, 3, (0, 0.0)), (0, 0, (0, 0.0)), (4, None, (None, None))],
)
def test_ecarts(frequences, optimum, attendu):
    assert ecarts(frequences, optimum) == attendu


def test_ecart_incoherent():
    with pytest.raises(ValueError):
        ecarts(2, 3)


def test_mesures_et_preuves_sur_triangle():
    lignes = executer(Protocole((3,), (200.0,), (9, 17), 1.0))

    assert len(lignes) == 8
    for i in range(0, len(lignes), 4):
        bloc = lignes[i:i + 4]
        assert tuple(l["algorithme"] for l in bloc) == METHODES
        assert {l["instance"] for l in bloc} == {bloc[0]["instance"]}
        for ligne in bloc:
            assert (ligne["sommets"], ligne["aretes"], ligne["densite"]) == (3, 3, 1.0)
            assert ligne["conflits"] == 0
            assert ligne["secondes"] > 0
            assert ligne["borne_inferieure"] <= ligne["frequences"] == ligne["borne_superieure"]
            assert ligne["optimum_connu"] == ligne["frequences"] == 3
            assert ligne["ecart_absolu"] == ligne["ecart_relatif"] == 0
        assert [l["preuve_k_moins_1"] for l in bloc] == [None, None, 2, 2]
        assert [l["budget_secondes"] for l in bloc] == [None, None, 1.0, 1.0]
    assert [(lignes[i]["ordre_cp"], lignes[i+1]["ordre_cp"]) for i in (2, 6)] == [(1, 2), (2, 1)]
    for paire in comparer_coupes(lignes):
        assert paire["delta_frequences"] == 0
        assert paire["preuve_sans"] and paire["preuve_avec"]


def test_absence_de_preuve_ne_devient_pas_un_optimum():
    lignes = executer(Protocole((3,), (200.0,), (9,), 0.0))
    for ligne in lignes:
        assert ligne["optimum_connu"] is None
        assert ligne["ecart_absolu"] is None
        assert ligne["ecart_relatif"] is None
        assert not ligne["optimalite_prouvee"]
    assert [l["statut"] for l in lignes[2:]] == ["NON_PROUVE", "NON_PROUVE"]


def test_une_preuve_est_partagee_pour_les_ecarts(monkeypatch):
    resoudre = benchmark.minimiser
    monkeypatch.setattr(benchmark, "minimiser", lambda g, b, s: resoudre(g, b if s else 0, s))
    lignes = executer(Protocole((3,), (200.0,), (9,), 1.0))
    assert {l["optimum_connu"] for l in lignes} == {3}
    paire = comparer_coupes(lignes)[0]
    assert paire["preuve_avec"] and not paire["preuve_sans"]
    assert paire["delta_secondes"] == lignes[3]["secondes"] - lignes[2]["secondes"]
    assert [l["optimalite_prouvee"] for l in lignes] == [False, False, False, True]


def test_export_csv_et_graphiques(tmp_path, monkeypatch):
    monkeypatch.setitem(benchmark.PROFILS, "rapide", Protocole((3,), (200.0,), (9,), 0.0))
    monkeypatch.setattr("sys.argv", ["benchmark", "--sortie", str(tmp_path)])
    benchmark.main()
    with (tmp_path / "mesures.csv").open(encoding="utf-8", newline="") as fichier:
        lignes = list(csv.DictReader(fichier))
    assert len(lignes) == 4
    assert all(l["optimum_connu"] == l["ecart_relatif"] == "" for l in lignes)
    rapport = json.loads((tmp_path / "synthese.json").read_text(encoding="utf-8"))
    assert rapport["coupes"]["aucune_preuve"] == 1
    assert len(list(tmp_path.glob("*.png"))) == 5
