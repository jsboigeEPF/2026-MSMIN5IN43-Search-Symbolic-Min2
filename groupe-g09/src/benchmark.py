"""Compare les colorations sur des instances synthétiques appariées."""

import argparse
import csv
import json
import os
import platform
from dataclasses import asdict, dataclass
from importlib.metadata import version
from itertools import product
from pathlib import Path
from statistics import median
from time import perf_counter

import networkx as nx

from .graphiques import tracer
from .heuristiques import dsatur, glouton
from .instances import generer_instance
from .solveur import minimiser
from .verification import verifier

METHODES = ("Glouton", "DSATUR", "CP-SAT sans coupes", "CP-SAT avec coupes")


@dataclass(frozen=True)
class Protocole:
    tailles: tuple[int, ...]
    seuils: tuple[float, ...]
    graines: tuple[int, ...]
    budget: float
    cote: float = 100.0


PROFILS = {
    "rapide": Protocole((10, 20), (18.0, 60.0), (9, 17), 0.15),
    "complet": Protocole((10, 20, 50, 100), (18.0, 35.0, 60.0), (9, 17, 29), 0.50),
}


def ecarts(frequences: int, optimum: int | None) -> tuple[int | None, float | None]:
    """Renvoie l'écart en couleurs et sa fraction de l'optimum prouvé."""
    if optimum is None:
        return None, None
    if frequences < optimum:
        raise ValueError("Une coloration contredit l'optimum prouvé.")
    absolu = frequences - optimum
    return absolu, absolu / optimum if optimum else 0.0


def executer(protocole: Protocole) -> list[dict]:
    """Mesure et vérifie quatre colorations pour chaque graphe généré."""
    lignes = []
    parametres = product(protocole.tailles, protocole.seuils, protocole.graines)
    for indice, (n, seuil, graine) in enumerate(parametres):
        graphe = generer_instance(n, seuil, graine, protocole.cote)
        base = {
            "instance": f"n{n}-s{seuil:g}-g{graine}", "sommets": n,
            "aretes": graphe.number_of_edges(), "densite": nx.density(graphe),
            "graine": graine, "seuil": seuil,
        }
        bas = 2 if base["aretes"] else int(n > 0)
        mesures = {}
        for nom, methode in zip(METHODES[:2], (glouton, dsatur)):
            resultat = methode(graphe)
            controle = verifier(graphe, resultat.couleurs)
            if not controle.valide or controle.frequences != resultat.frequences:
                raise RuntimeError(f"Coloration invalide pour {nom} sur {base['instance']}.")
            mesures[nom] = {
                "frequences": controle.frequences, "secondes": resultat.secondes,
                "conflits": controle.nombre_conflits, "borne_inferieure": bas,
                "borne_superieure": resultat.frequences, "statut": "HEURISTIQUE",
                "optimalite_prouvee": False, "preuve_k_moins_1": None,
                "origine_preuve": None, "symetrie": None, "budget_secondes": None,
                "ordre_cp": None,
            }

        # L'ordre alterne pour limiter un effet systématique du premier passage.
        ordre = (False, True) if indice % 2 == 0 else (True, False)
        for passage, symetrie in enumerate(ordre, 1):
            nom = METHODES[2 + symetrie]
            resultat = minimiser(graphe, protocole.budget, symetrie)
            controle = verifier(graphe, resultat.couleurs, resultat.borne_superieure)
            if not controle.valide or controle.frequences != resultat.borne_superieure:
                raise RuntimeError(f"Coloration invalide pour {nom} sur {base['instance']}.")
            preuve = next((
                d for d in resultat.decisions
                if d.k == controle.frequences - 1 and d.statut == "INFAISABLE"
            ), None)
            if (resultat.statut == "OPTIMAL") != (preuve is not None):
                raise RuntimeError("Le statut d'optimalité diverge de la trace de preuve.")
            if not bas <= resultat.borne_inferieure <= resultat.borne_superieure:
                raise RuntimeError("Bornes incohérentes.")
            mesures[nom] = {
                "frequences": controle.frequences, "secondes": resultat.secondes,
                "conflits": controle.nombre_conflits,
                "borne_inferieure": resultat.borne_inferieure,
                "borne_superieure": resultat.borne_superieure, "statut": resultat.statut,
                "optimalite_prouvee": preuve is not None,
                "preuve_k_moins_1": preuve.k if preuve else None,
                "origine_preuve": preuve.origine if preuve else None, "symetrie": symetrie,
                "budget_secondes": protocole.budget, "ordre_cp": passage,
            }
        optima = {m["frequences"] for m in mesures.values() if m["optimalite_prouvee"]}
        if len(optima) > 1:
            raise RuntimeError("Les deux solveurs divergent sur l'optimum prouvé.")
        optimum = next(iter(optima), None)
        for nom in METHODES:
            mesure = mesures[nom]
            absolu, relatif = ecarts(mesure["frequences"], optimum)
            lignes.append({
                **base, "algorithme": nom, **mesure, "optimum_connu": optimum,
                "ecart_absolu": absolu, "ecart_relatif": relatif,
            })
    return lignes


def comparer_coupes(lignes: list[dict]) -> list[dict]:
    """Calcule les différences avec moins sans pour chaque paire CP-SAT."""
    sans = {l["instance"]: l for l in lignes if l["algorithme"] == METHODES[2]}
    avec = {l["instance"]: l for l in lignes if l["algorithme"] == METHODES[3]}
    if sans.keys() != avec.keys():
        raise ValueError("Les configurations CP-SAT doivent être appariées.")
    comparaisons = []
    for cle, reference in sans.items():
        variante = avec[cle]
        comparaisons.append({
            "instance": cle, "sommets": reference["sommets"], "densite": reference["densite"],
            "delta_secondes": variante["secondes"] - reference["secondes"],
            "delta_frequences": variante["frequences"] - reference["frequences"],
            "preuve_sans": reference["optimalite_prouvee"],
            "preuve_avec": variante["optimalite_prouvee"],
        })
    return comparaisons


def synthetiser(lignes: list[dict], paires: list[dict]) -> dict:
    """Produit les agrégats globaux et par taille pour l'analyse."""
    groupes = {"total": lignes}
    for n in sorted({l["sommets"] for l in lignes}):
        groupes[str(n)] = [l for l in lignes if l["sommets"] == n]
    bilan = {}
    for groupe, mesures in groupes.items():
        bilan[groupe] = {}
        for methode in METHODES:
            m = [l for l in mesures if l["algorithme"] == methode]
            connus = [l["ecart_absolu"] for l in m if l["ecart_absolu"] is not None]
            bilan[groupe][methode] = {
                "instances": len(m), "mediane_secondes": median(l["secondes"] for l in m),
                "mediane_frequences": median(l["frequences"] for l in m),
                "preuves": sum(l["optimalite_prouvee"] for l in m),
                "optima_connus": len(connus), "ecarts_positifs": sum(x > 0 for x in connus),
                "ecart_max": max(connus, default=None), "conflits": sum(l["conflits"] for l in m),
            }
    return {
        "par_taille": bilan,
        "coupes": {
            "deux_preuves": sum(p["preuve_sans"] and p["preuve_avec"] for p in paires),
            "preuve_sans_seulement": sum(p["preuve_sans"] and not p["preuve_avec"] for p in paires),
            "preuve_avec_seulement": sum(p["preuve_avec"] and not p["preuve_sans"] for p in paires),
            "aucune_preuve": sum(not p["preuve_sans"] and not p["preuve_avec"] for p in paires),
            "mediane_delta_secondes": median(p["delta_secondes"] for p in paires),
        },
    }


def _ecrire_csv(chemin: Path, lignes: list[dict]) -> None:
    with chemin.open("w", encoding="utf-8", newline="") as fichier:
        writer = csv.DictWriter(fichier, fieldnames=list(lignes[0]))
        writer.writeheader()
        writer.writerows(lignes)


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--mode", choices=PROFILS, default="rapide")
    cli.add_argument("--sortie", type=Path)
    args = cli.parse_args()
    protocole = PROFILS[args.mode]
    sortie = args.sortie or Path("outputs") / args.mode
    sortie.mkdir(parents=True, exist_ok=True)
    debut = perf_counter()
    lignes = executer(protocole)
    duree = perf_counter() - debut
    paires = comparer_coupes(lignes)
    _ecrire_csv(sortie / "mesures.csv", lignes)
    _ecrire_csv(sortie / "coupes.csv", paires)
    rapport = {
        "mode": args.mode, "protocole": asdict(protocole), "secondes_experiences": duree,
        "machine": {
            "systeme": f"{platform.system()} {platform.release()}",
            "architecture": platform.machine(), "threads_logiques": os.cpu_count(),
            "processeur": platform.processor(),
        },
        "versions": {
            "python": platform.python_version(),
            **{nom: version(nom) for nom in ("networkx", "ortools", "matplotlib", "pytest")},
        },
        "workers_cp_sat": 1,
        **synthetiser(lignes, paires),
    }
    (sortie / "synthese.json").write_text(
        json.dumps(rapport, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    tracer(lignes, paires, METHODES, sortie)
    print(f"{len(paires)} instances, {len(lignes)} mesures en {duree:.2f} s. Sortie : {sortie}")


if __name__ == "__main__":
    main()
