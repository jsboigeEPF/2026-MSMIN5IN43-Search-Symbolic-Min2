"""Plaque d'immatriculation française, format SIV AA-123-AA"""

from z3 import (String, StringVal, Re, Range, Union, Concat, InRe, PrefixOf, SuffixOf, SubString, Not,And, Solver, sat)

NOM = 'plaque'
LETTRES = 'ABCDEFGHJKLMNPQRSTVWXYZ' # I, O et U sont interdites

def contraintes(s):
    L = Union([Re(c) for c in LETTRES])
    D = Range('0', '9')
    fmt = Concat(L, L, Re('-'), D, D, D, Re('-'), L, L)
    return{
        'format': InRe(s, fmt),
        'pas_SS_gauche': Not(PrefixOf(StringVal('SS'), s)),
        'pas_SS_droite': Not(SuffixOf(StringVal('SS'), s)),
        'pas_WW_gauche': Not(PrefixOf(StringVal('WW'), s)),
        'pas_000': SubString(s, 3, 3) != StringVal('000'),
    }

def spec(s):
    return And(list(contraintes(s).values()))


def est_valide(chaine):
    s = String('s')
    solveur = Solver()
    solveur.add(s == StringVal(chaine), spec(s))
    return solveur.check() == sat