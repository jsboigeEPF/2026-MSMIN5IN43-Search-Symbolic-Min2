import json
import re
from pathlib import Path

from src.agents.baselines import agent_glouton
from src.demo import agent_humain, conclure, jouer, rejouer
from src.verification.verificateur import verifier_partie


def _humain_scripte(fautes: int = 0):
    """Répond d'abord `fautes` saisies invalides, puis le premier coup proposé."""
    etat = {"fautes": fautes, "refus": 0}

    def lire(question):
        if etat["fautes"]:
            etat["fautes"] -= 1
            return "z9"
        coups = re.search(r"\((.*)\)", question)
        return coups.group(1).split(", ")[0] if coups else ""

    def ecrire(texte):
        etat["refus"] += texte.startswith("Coup illégal")

    return agent_humain(lire, ecrire), etat


def test_partie_humain_contre_agent_validee():
    humain, etat = _humain_scripte(fautes=2)
    sortie = []
    coups, score = jouer(humain, agent_glouton(0), 6, ecrire=sortie.append)
    assert verifier_partie(6, coups, score) == []
    assert etat["refus"] == 2                     # les saisies invalides sont redemandées
    conclure(6, coups, score, ecrire=sortie.append)
    assert sortie[-1] == "Partie validée par le vérificateur indépendant."


def test_plan_b_relit_la_partie_enregistree(tmp_path):
    humain, _ = _humain_scripte()
    coups, score = jouer(agent_glouton(1), humain, 6, ecrire=lambda _: None)
    f = tmp_path / "p.json"
    f.write_text(json.dumps({"n": 6, "noir": "glouton", "blanc": "humain", "coups": coups}))
    relus, score_relu, n = rejouer(f, pause=0, ecrire=lambda _: None)
    assert (relus, score_relu, n) == (coups, score, 6)


def test_partie_de_secours_livree_est_valide():
    p = json.loads((Path(__file__).parent.parent / "demo" / "partie_secours.json").read_text(encoding="utf-8"))
    assert verifier_partie(p["n"], p["coups"], tuple(p["score"])) == []
