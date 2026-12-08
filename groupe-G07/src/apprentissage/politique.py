"""Politique légère apprise par self-play : softmax linéaire sur des caractéristiques de coup.

Pour un coup c dans une position, les caractéristiques phi(c) sont :
- la CLASSE DE SYMÉTRIE de la case (one-hot) : les 8 symétries du carré donnent la même
  classe aux 4 coins, aux 8 cases C, etc. (6 classes en 6×6, 10 en 8×8). Les poids appris
  sur ces classes forment une « table de poids par case » apprise au lieu d'être écrite
  à la main comme dans alpha-beta ;
- le nombre de pions retournés, divisé par n.

Score : s(c) = theta · phi(c) ; probabilité : p(c) = softmax(s) sur les coups légaux.
theta = 0 donne la politique uniforme, c'est-à-dire exactement le MCTS pur.

Apprentissage (imitation de la recherche, comme AlphaZero pour sa tête de politique) :
la cible d'une position est la distribution des visites pi à la racine du MCTS ;
on minimise l'entropie croisée  L = -sum_c pi(c) log p(c)  par descente de gradient,
dont le gradient vaut  sum_c (p(c) - pi(c)) phi(c).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np

from src.jeu.othello import Etat


@lru_cache(maxsize=None)
def classes_symetrie(n: int) -> tuple[tuple[int, ...], int]:
    """(classe de chaque case, nombre de classes). Classe = orbite sous les 8 symétries."""
    def canon(l: int, c: int) -> tuple[int, int]:
        a, b = min(l, n - 1 - l), min(c, n - 1 - c)  # replie sur un quart
        return (a, b) if a <= b else (b, a)        # replie sur la diagonale
    reps = sorted({canon(l, c) for l in range(n) for c in range(n)})
    index = {r: i for i, r in enumerate(reps)}
    return tuple(index[canon(*divmod(case, n))] for case in range(n * n)), len(reps)


def representant(n: int, classe: int) -> int:
    """Une case de la classe donnée (la plus proche du coin a1), pour l'affichage."""
    cls, _ = classes_symetrie(n)
    return min(i for i, k in enumerate(cls) if k == classe)


def caracteristiques(etat: Etat, coups: list[tuple[int, int]]) -> np.ndarray:
    """Matrice (nb coups × dim) des caractéristiques des coups (coup, nb retournés)."""
    cls, k = classes_symetrie(etat.n)
    phi = np.zeros((len(coups), k + 1))
    for i, (c, nb) in enumerate(coups):
        phi[i, cls[c]] = 1.0
        phi[i, k] = nb / etat.n
    return phi


@dataclass
class Politique:
    n: int
    theta: np.ndarray

    @classmethod
    def uniforme(cls, n: int) -> "Politique":
        return cls(n, np.zeros(classes_symetrie(n)[1] + 1))

    # --- utilisation rapide (rollouts) : pur Python, sans numpy par coup -------------
    def poids(self, coups: list[tuple[int, int]]) -> list[float]:
        """Poids non normalisés exp(score) des coups, pour random.choices."""
        cls, k = classes_symetrie(self.n)
        t = self._theta_liste()
        scores = [t[cls[c]] + t[k] * nb / self.n for c, nb in coups]
        m = max(scores)
        return [math.exp(s - m) for s in scores]

    def probas(self, coups: list[tuple[int, int]]) -> list[float]:
        w = self.poids(coups)
        total = sum(w)
        return [x / total for x in w]

    def _theta_liste(self) -> list[float]:
        cache = getattr(self, "_cache", None)
        if cache is None or cache[0] is not self.theta:
            self._cache = (self.theta, self.theta.tolist())
        return self._cache[1]

    # --- apprentissage ------------------------------------------------------------
    def perte(self, donnees: list[tuple[np.ndarray, np.ndarray]]) -> float:
        """Entropie croisée moyenne entre les cibles pi et la politique."""
        total = 0.0
        for phi, pi in donnees:
            s = phi @ self.theta
            s -= s.max()
            log_p = s - np.log(np.exp(s).sum())
            total -= float(pi @ log_p)
        return total / max(len(donnees), 1)

    def entrainer(self, donnees: list[tuple[np.ndarray, np.ndarray]], epoques: int = 300,
                  pas: float = 0.5, l2: float = 1e-3) -> list[float]:
        """Descente de gradient (lot complet). Renvoie la perte avant puis après chaque époque."""
        historique = [self.perte(donnees)]
        for _ in range(epoques):
            grad = l2 * self.theta
            for phi, pi in donnees:
                s = phi @ self.theta
                p = np.exp(s - s.max())
                p /= p.sum()
                grad = grad + (p - pi) @ phi / len(donnees)
            self.theta = self.theta - pas * grad
            historique.append(self.perte(donnees))
        return historique

    # --- sauvegarde ---------------------------------------------------------------
    def sauver(self, chemin: Path) -> None:
        chemin.parent.mkdir(parents=True, exist_ok=True)
        np.savez(chemin, n=self.n, theta=self.theta)

    @classmethod
    def charger(cls, chemin: Path) -> "Politique":
        d = np.load(chemin)
        return cls(int(d["n"]), d["theta"].astype(float))

    def table_apprise(self) -> dict[str, float]:
        """Poids appris par classe de case (repérée par sa case la plus proche de a1)."""
        from src.jeu.othello import nom_case
        _, k = classes_symetrie(self.n)
        res = {nom_case(representant(self.n, i), self.n): float(self.theta[i]) for i in range(k)}
        res["retournes"] = float(self.theta[k])
        return res
