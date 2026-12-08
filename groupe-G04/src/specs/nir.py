"""NIR (nu,éro de sécurité sociale), 15 chiffresn version simplifiée
Simplifications: pas de Corse (2A/2B), mois limités à 01-12"""

from z3 import (String, StringVal, Re, Range, Union, Concat, InRe, SubString,
                StrToInt, And, Solver, sat)

NOM =  'nir'
TIMEOUT_GENERATION = 20000   # Z3 ralentit si d'autres specs ont été résolues avant

def chiffres(n):
    return Concat(*[Range('0', '9') for _ in range(n)]) if n > 1 else Range('0', '9')


def contraintes(s):
    mois = Union(Concat(Re('0'), Range('1', '9')), Re('10'), Re('11'), Re('12'))
    return {
        'format': InRe(s, Concat(Union(Re('1'), Re('2')), chiffres(14))),
        'mois_valide': InRe(SubString(s, 3, 2), mois),
        'ordre_non_nul': SubString(s, 10, 3) != StringVal('000'),
        'cle': StrToInt(SubString(s, 13, 2)) == 97 - StrToInt(SubString(s, 0, 13)) % 97,
    }

def spec(s):
    return And(list(contraintes(s).values()))


def est_valide(chaine):
    s = String('s')
    solveur = Solver()
    solveur.add(s == StringVal(chaine), spec(s))
    return solveur.check() == sat