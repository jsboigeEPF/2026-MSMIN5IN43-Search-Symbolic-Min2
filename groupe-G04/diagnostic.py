from z3 import String, StringVal, Solver
from src.specs import ipv4, courriel


def diagnostiquer(module, chaine):
    s = String('s')
    regles = module.contraintes(s)
    print(f'--- {module.NOM} : {chaine!r}')
    for nom, regle in regles.items():
        solveur = Solver()
        solveur.set('timeout', 5000)
        solveur.add(s == StringVal(chaine), regles['format'], regle)
        print(f'  {nom:25} {solveur.check()}')


diagnostiquer(ipv4, '192.168.1.1')
diagnostiquer(courriel, 'jean.dupont@exemple.fr')