"""Démonstration locale sur une instance synthétique."""

import argparse
from pathlib import Path

import networkx as nx

from .heuristiques import dsatur, glouton
from .instances import generer_instance
from .solveur import minimiser
from .verification import verifier


def main() -> None:
    """Affiche les colorations et la trace de preuve, avec image facultative."""
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--nombre", type=int, default=3)
    cli.add_argument("--graine", type=int, default=9)
    cli.add_argument("--seuil", type=float, default=15)
    cli.add_argument("--cote", type=float, default=10)
    cli.add_argument("--secondes", type=float, default=5)
    cli.add_argument("--sans-symetrie", action="store_true")
    cli.add_argument("--image", type=Path)
    args = cli.parse_args()
    try:
        graphe = generer_instance(args.nombre, args.seuil, args.graine, args.cote)
        resultat = minimiser(graphe, args.secondes, symetrie=not args.sans_symetrie)
    except ValueError as erreur:
        cli.error(str(erreur))

    print(f"Graphe : {len(graphe)} sommets, {graphe.number_of_edges()} arêtes")
    for nom, methode in (("Glouton", glouton), ("DSATUR", dsatur)):
        coloration = methode(graphe)
        print(f"{nom} : {coloration.frequences} fréquences, {coloration.secondes:.6f} s")
    print(
        f"CP-SAT : {resultat.statut}, bornes "
        f"[{resultat.borne_inferieure}, {resultat.borne_superieure}]"
    )
    print(f"Coloration : {resultat.couleurs}")
    controle = verifier(graphe, resultat.couleurs, resultat.borne_superieure)
    print(f"Vérification : valide={controle.valide}, conflits={controle.nombre_conflits}")
    for essai in resultat.decisions:
        print(f"k={essai.k} : {essai.statut} ({essai.origine})")

    if args.image:
        import matplotlib

        matplotlib.use("Agg")
        from matplotlib import pyplot as plt

        figure, axes = plt.subplots()
        nx.draw_networkx(
            graphe, pos=nx.get_node_attributes(graphe, "position"),
            node_color=[resultat.couleurs[v] for v in graphe], cmap=plt.get_cmap("tab20"),
            ax=axes,
        )
        axes.set_aspect("equal")
        args.image.parent.mkdir(parents=True, exist_ok=True)
        figure.savefig(args.image, dpi=150, bbox_inches="tight")
        plt.close(figure)


if __name__ == "__main__":
    main()
