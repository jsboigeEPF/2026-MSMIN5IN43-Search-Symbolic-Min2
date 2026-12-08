"""Vérificateur indépendant de parties d'Othello.

Volontairement écrit SANS importer le moteur (othello.py) : grille 2D, autre parcours des
directions, autre gestion des passes. Si le moteur a un bug, les deux implémentations ont
peu de chances de se tromper de la même façon.

Format d'entrée : taille n, liste de coups (indice ligne*n+colonne, ou -1 pour une passe),
et éventuellement le score annoncé (noirs, blancs).
"""
from __future__ import annotations


def verifier_partie(n: int, coups: list[int], score_annonce: tuple[int, int] | None = None,
                    partie_finie: bool = True) -> list[str]:
    """Rejoue la partie et renvoie la liste des erreurs trouvées (vide = partie valide)."""
    if n < 4 or n % 2:
        return [f"taille de plateau invalide : {n}"]

    g = [["." for _ in range(n)] for _ in range(n)]
    m = n // 2
    g[m - 1][m - 1] = g[m][m] = "B"
    g[m - 1][m] = g[m][m - 1] = "N"
    trait, autre = "N", "B"
    erreurs: list[str] = []

    def captures(l: int, c: int, moi: str, lui: str) -> list[tuple[int, int]]:
        if g[l][c] != ".":
            return []
        prises = []
        for dl in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dl == 0 and dc == 0:
                    continue
                ligne = []
                ll, cc = l + dl, c + dc
                while 0 <= ll < n and 0 <= cc < n and g[ll][cc] == lui:
                    ligne.append((ll, cc))
                    ll, cc = ll + dl, cc + dc
                if ligne and 0 <= ll < n and 0 <= cc < n and g[ll][cc] == moi:
                    prises += ligne
        return prises

    def peut_jouer(moi: str, lui: str) -> bool:
        return any(captures(l, c, moi, lui) for l in range(n) for c in range(n))

    for k, coup in enumerate(coups, start=1):
        if coup == -1:
            if peut_jouer(trait, autre):
                erreurs.append(f"coup {k} : passe alors que {trait} avait un coup légal")
                return erreurs
            if not peut_jouer(autre, trait):
                erreurs.append(f"coup {k} : passe jouée alors que la partie était finie")
                return erreurs
        else:
            if not (isinstance(coup, int) and 0 <= coup < n * n):
                erreurs.append(f"coup {k} : case hors plateau ({coup!r})")
                return erreurs
            l, c = divmod(coup, n)
            prises = captures(l, c, trait, autre)
            if not prises:
                erreurs.append(f"coup {k} : case ({l},{c}) illégale pour {trait}")
                return erreurs
            g[l][c] = trait
            for ll, cc in prises:
                g[ll][cc] = trait
        trait, autre = autre, trait

    if partie_finie and (peut_jouer(trait, autre) or peut_jouer(autre, trait)):
        erreurs.append("la partie est déclarée finie mais un joueur peut encore jouer")

    if score_annonce is not None:
        reel = (sum(r.count("N") for r in g), sum(r.count("B") for r in g))
        if tuple(score_annonce) != reel:
            erreurs.append(f"score annoncé {tuple(score_annonce)} différent du score réel {reel}")

    return erreurs
