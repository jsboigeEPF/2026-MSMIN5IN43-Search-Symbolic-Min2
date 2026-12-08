"""Moteur du jeu d'Othello.

Représentation :
- plateau : tuple de n*n entiers, case (ligne, colonne) à l'indice ligne*n + colonne ;
  0 = vide, NOIR = 1, BLANC = -1 ;
- coup : indice de case, ou PASSE (-1) quand le joueur n'a aucun coup légal ;
- Etat est immuable : jouer() renvoie un nouvel état (pratique pour les arbres de recherche).

Règles : Noir commence ; un coup doit encadrer au moins une ligne de pions adverses
(8 directions) et retourne tous les pions encadrés ; un joueur sans coup légal passe ;
la partie s'arrête quand aucun des deux ne peut jouer ; la majorité de pions gagne.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

NOIR = 1
BLANC = -1
VIDE = 0
PASSE = -1

_DIRECTIONS = ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1))


@lru_cache(maxsize=None)
def _rayons(n: int) -> tuple[tuple[tuple[int, ...], ...], ...]:
    """Pour chaque case, la liste des rayons (suites d'indices) partant dans les 8 directions."""
    rayons = []
    for case in range(n * n):
        l0, c0 = divmod(case, n)
        par_case = []
        for dl, dc in _DIRECTIONS:
            rayon = []
            l, c = l0 + dl, c0 + dc
            while 0 <= l < n and 0 <= c < n:
                rayon.append(l * n + c)
                l, c = l + dl, c + dc
            if len(rayon) >= 2:  # il faut au moins un pion adverse puis un pion ami
                par_case.append(tuple(rayon))
        rayons.append(tuple(par_case))
    return tuple(rayons)


def _retournes(plateau: tuple[int, ...], n: int, case: int, joueur: int) -> list[int]:
    """Cases retournées si `joueur` pose sur `case` (liste vide si le coup est illégal)."""
    if plateau[case] != VIDE:
        return []
    resultat = []
    for rayon in _rayons(n)[case]:
        encadres = []
        for i in rayon:
            v = plateau[i]
            if v == -joueur:
                encadres.append(i)
            else:
                if v == joueur and encadres:
                    resultat.extend(encadres)
                break
    return resultat


@dataclass(frozen=True)
class Etat:
    plateau: tuple[int, ...]
    joueur: int
    n: int

    # --- règles -----------------------------------------------------------
    def coups_legaux(self) -> list[int]:
        """Coups légaux du joueur courant ; [PASSE] s'il est bloqué mais pas l'adversaire ;
        [] si la partie est finie."""
        coups = self._poses(self.joueur)
        if coups:
            return coups
        return [] if not self._poses(-self.joueur) else [PASSE]

    def _poses(self, joueur: int) -> list[int]:
        return [c for c in range(self.n * self.n) if _retournes(self.plateau, self.n, c, joueur)]

    def coups_et_retournes(self) -> list[tuple[int, int]]:
        """(coup, nombre de pions retournés) pour chaque pose légale du joueur au trait
        (sans la passe). Un seul parcours du plateau : utile pour les politiques."""
        res = []
        for c in range(self.n * self.n):
            r = _retournes(self.plateau, self.n, c, self.joueur)
            if r:
                res.append((c, len(r)))
        return res

    def nb_coups(self, joueur: int) -> int:
        """Nombre de cases où `joueur` pourrait poser (mobilité), quel que soit le trait."""
        return len(self._poses(joueur))

    def est_terminal(self) -> bool:
        return not self._poses(self.joueur) and not self._poses(-self.joueur)

    def jouer(self, coup: int) -> "Etat":
        if coup == PASSE:
            if self._poses(self.joueur) or self.est_terminal():
                raise ValueError("passe interdite : le joueur a un coup légal ou la partie est finie")
            return Etat(self.plateau, -self.joueur, self.n)
        if not 0 <= coup < self.n * self.n:
            raise ValueError(f"case hors plateau : {coup}")
        retournes = _retournes(self.plateau, self.n, coup, self.joueur)
        if not retournes:
            raise ValueError(f"coup illégal : {nom_case(coup, self.n)}")
        plateau = list(self.plateau)
        plateau[coup] = self.joueur
        for i in retournes:
            plateau[i] = self.joueur
        return Etat(tuple(plateau), -self.joueur, self.n)

    def nb_retournes(self, coup: int) -> int:
        return 0 if coup == PASSE else len(_retournes(self.plateau, self.n, coup, self.joueur))

    # --- score ------------------------------------------------------------
    def score(self) -> tuple[int, int]:
        """(pions noirs, pions blancs)."""
        return self.plateau.count(NOIR), self.plateau.count(BLANC)

    def gagnant(self) -> int:
        """NOIR, BLANC ou 0 (nul) selon la majorité de pions. N'a de sens qu'en fin de partie."""
        noirs, blancs = self.score()
        return (noirs > blancs) - (noirs < blancs)

    # --- affichage --------------------------------------------------------
    def __str__(self) -> str:
        symboles = {NOIR: "X", BLANC: "O", VIDE: "."}
        lettres = "abcdefghijklmnopqrstuvwxyz"[: self.n]
        lignes = ["  " + " ".join(lettres)]
        for l in range(self.n):
            ligne = self.plateau[l * self.n:(l + 1) * self.n]
            lignes.append(f"{l + 1} " + " ".join(symboles[v] for v in ligne))
        noirs, blancs = self.score()
        trait = "X (noir)" if self.joueur == NOIR else "O (blanc)"
        lignes.append(f"X={noirs} O={blancs}  trait : {trait}")
        return "\n".join(lignes)


def etat_initial(n: int = 8) -> Etat:
    if n < 4 or n % 2:
        raise ValueError("la taille du plateau doit être paire et >= 4")
    plateau = [VIDE] * (n * n)
    m = n // 2
    plateau[(m - 1) * n + (m - 1)] = BLANC
    plateau[m * n + m] = BLANC
    plateau[(m - 1) * n + m] = NOIR
    plateau[m * n + (m - 1)] = NOIR
    return Etat(tuple(plateau), NOIR, n)


def nom_case(coup: int, n: int) -> str:
    """Notation usuelle : colonne en lettre, ligne en chiffre (ex. 'd3'). 'passe' pour PASSE."""
    if coup == PASSE:
        return "passe"
    l, c = divmod(coup, n)
    return f"{'abcdefghijklmnopqrstuvwxyz'[c]}{l + 1}"


def case_depuis_nom(nom: str, n: int) -> int:
    if nom == "passe":
        return PASSE
    c = "abcdefghijklmnopqrstuvwxyz".index(nom[0])
    l = int(nom[1:]) - 1
    if not (0 <= l < n and 0 <= c < n):
        raise ValueError(f"case hors plateau : {nom}")
    return l * n + c
