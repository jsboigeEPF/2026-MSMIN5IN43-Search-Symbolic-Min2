"""Adresse IPv4 en notation décimale pointée.

Version entièrement régulière : pas de variables auxiliaires ni de StrToInt.
La première version (octets + StrToInt) faisait tourner Z3 sans fin lors
de la génération des quasi-valides.
"""
from z3 import (String, StringVal, Re, Range, Union, Concat, InRe,
                And, Solver, sat)

NOM = 'ipv4'

D = Range('0', '9')          # un chiffre
NON_ZERO = Range('1', '9')   # un chiffre sauf 0


def chiffres(n):
    """n chiffres consécutifs, comme dans le notebook Z3-04."""
    return Concat(*[D for _ in range(n)]) if n > 1 else D


def quatre_octets(octet):
    """octet.octet.octet.octet"""
    point = Re('.')
    return Concat(octet, point, octet, point, octet, point, octet)


def contraintes(s):
    # 1 à 3 chiffres quelconques
    un_a_trois = Union(chiffres(1), chiffres(2), chiffres(3))
    # 1 à 3 chiffres, sans 0 en tête (sauf "0" seul)
    sans_zero_tete = Union(D, Concat(NON_ZERO, D), Concat(NON_ZERO, D, D))
    # 1 à 3 chiffres dont la valeur est au plus 255 (zéros en tête autorisés ici)
    au_plus_255 = Union(chiffres(1), chiffres(2),
                        Concat(Union(Re('0'), Re('1')), D, D),   # 000 à 199
                        Concat(Re('2'), Range('0', '4'), D),     # 200 à 249
                        Concat(Re('25'), Range('0', '5')))       # 250 à 255
    return {
        'format': InRe(s, quatre_octets(un_a_trois)),
        'max_255': InRe(s, quatre_octets(au_plus_255)),
        'pas_zero_tete': InRe(s, quatre_octets(sans_zero_tete)),
    }


def spec(s):
    return And(list(contraintes(s).values()))


def est_valide(chaine):
    s = String('s')
    solveur = Solver()
    solveur.add(s == StringVal(chaine), spec(s))
    return solveur.check() == sat