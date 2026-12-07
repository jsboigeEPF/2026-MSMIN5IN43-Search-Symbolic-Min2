"""Graphiques du protocole B1, générés hors écran par Matplotlib."""

from collections import Counter
from pathlib import Path
from statistics import median

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import PercentFormatter


def tracer(lignes: list[dict], paires: list[dict], methodes: tuple[str, ...], sortie: Path) -> None:
    """Écrit cinq figures sans confondre coloration trouvée et optimum prouvé."""
    tailles = sorted({l["sommets"] for l in lignes})
    styles = ("o-", "s--", "^-.", "D:")

    def enregistrer(fig, nom: str) -> None:
        fig.savefig(sortie / f"{nom}.png", dpi=150, bbox_inches="tight")
        plt.close(fig)

    def serie(methode: str, taille: int) -> list[dict]:
        return [l for l in lignes if l["sommets"] == taille and l["algorithme"] == methode]

    for cle, titre, etiquette in (
        ("frequences", "Fréquences utilisées par les colorations vérifiées", "Nombre médian de fréquences"),
        ("secondes", "Temps écoulé par méthode", "Temps médian (s, échelle logarithmique)"),
    ):
        fig, ax = plt.subplots(figsize=(8, 4.5))
        for methode, style in zip(methodes, styles):
            valeurs = [median(l[cle] for l in serie(methode, n)) for n in tailles]
            ax.plot(tailles, valeurs, style, label=methode, markersize=6)
        if cle == "secondes":
            ax.set_yscale("log")
        ax.set(title=titre, xlabel="Sommets", ylabel=etiquette, xticks=tailles)
        ax.grid(axis="y", alpha=0.25)
        ax.legend()
        enregistrer(fig, cle)

    dsatur = [l for l in lignes if l["algorithme"] == "DSATUR"]
    ecarts = Counter(l["ecart_absolu"] for l in dsatur if l["ecart_absolu"] is not None)
    fig, ax = plt.subplots(figsize=(7, 4))
    if ecarts:
        ax.bar(sorted(ecarts), [ecarts[x] for x in sorted(ecarts)], color="#176b76")
        ax.set_xticks(sorted(ecarts))
    else:
        ax.text(0.5, 0.5, "Aucun optimum prouvé", ha="center", transform=ax.transAxes)
    ax.set(
        title=f"Écart DSATUR sur {sum(ecarts.values())}/{len(dsatur)} optima connus",
        xlabel="Fréquences au-dessus de l’optimum", ylabel="Nombre d’instances",
    )
    enregistrer(fig, "ecart-dsatur")

    fig, ax = plt.subplots(figsize=(8, 4.5))
    for methode, style in zip(methodes[2:], styles[2:]):
        mesures = [serie(methode, n) for n in tailles]
        taux = [sum(l["optimalite_prouvee"] for l in m) / len(m) for m in mesures]
        ax.plot(tailles, taux, style, label=methode, markersize=7)
    ax.set(title="Proportion d’optima prouvés dans le budget", xlabel="Sommets",
           ylabel="Taux de preuve", xticks=tailles, ylim=(-0.03, 1.05))
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.legend()
    ax.grid(axis="y", alpha=0.25)
    enregistrer(fig, "taux-preuve")

    fig, ax = plt.subplots(figsize=(8, 4.5))
    for sans, avec, libelle, couleur in (
        (True, True, "Deux preuves", "#176b76"),
        (True, False, "Preuve sans coupes", "#a83631"),
        (False, True, "Preuve avec coupes", "#496e30"),
        (False, False, "Aucune preuve", "#686e7c"),
    ):
        points = [p for p in paires if (p["preuve_sans"], p["preuve_avec"]) == (sans, avec)]
        if points:
            ax.scatter([p["densite"] for p in points],
                       [1000 * p["delta_secondes"] for p in points],
                       label=libelle, color=couleur, alpha=0.8)
    ax.axhline(0, color="black", linewidth=1)
    ax.set(title="Effet des coupes sur le temps écoulé, par instance",
           xlabel="Densité observée", ylabel="Temps avec moins sans coupes (ms)")
    ax.legend()
    enregistrer(fig, "effet-coupes")
