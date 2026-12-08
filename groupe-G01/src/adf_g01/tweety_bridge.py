"""Vérification croisée avec l'implémentation de référence TweetyProject (module
``arg.adf``, version 1.30, celle des notebooks CoursIA) via JPype.

Les raisonneurs ADF de Tweety 1.30 attendent un solveur SAT *incrémental*
(interface ``IncrementalSatSolver``). Tweety livre des versions natives
(MiniSat, Lingeling, PicoSAT) sous forme de ``.dll``/``.so`` *à l'intérieur*
du JAR, et les charge avec ``System.load(getResource(...).getPath())`` — ce
qui échoue quand la ressource est dans un JAR. Piège supplémentaire : le
constructeur par défaut de ``Configuration.Builder`` instancie toujours
``NativeMinisatSolver``, même si l'on fournit ensuite un autre solveur.

On contourne ainsi :
1. les bibliothèques natives sont extraites du JAR dans ``libs/native/`` et
   ce dossier est placé en tête du classpath (``getResource`` renvoie alors
   un vrai chemin de fichier) ;
2. deux solveurs sont proposés : ``native`` (MiniSat livré par Tweety, par
   défaut) et ``pysat`` — une implémentation Python de l'interface, adossée
   à PySAT/Glucose via ``@JImplements`` de JPype.
Dans les deux cas, la logique des sémantiques est entièrement celle de Tweety.

Les JAR sont téléchargés par ``scripts/download_tweety.py`` dans ``libs/``
(ou dans le dossier indiqué par la variable d'environnement ``TWEETY_LIBS``).
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, List, Optional

from .adf import ADF, Interpretation
from .parser import write_adf

TWEETY_VERSION = "1.30"
DEFAULT_LIBS = Path(__file__).resolve().parents[2] / "libs"

_READY = False
_CLASSES: Dict[str, object] = {}


class TweetyUnavailable(RuntimeError):
    """Java, JPype ou les JAR de Tweety sont absents."""


def libs_dir() -> Path:
    return Path(os.environ.get("TWEETY_LIBS", DEFAULT_LIBS))


def available() -> bool:
    try:
        start()
        return True
    except TweetyUnavailable:
        return False


def start() -> None:
    """Démarre la JVM (une seule fois par processus) et charge les classes."""
    global _READY
    if _READY:
        return
    try:
        import jpype
        import jpype.imports  # noqa: F401
    except ImportError as e:  # pragma: no cover - dépend de l'environnement
        raise TweetyUnavailable("JPype n'est pas installé (pip install jpype1)") from e
    jars = sorted(str(p) for p in libs_dir().glob("*.jar"))
    if not jars:
        raise TweetyUnavailable(
            f"aucun JAR Tweety dans {libs_dir()} — lancez : python scripts/download_tweety.py")
    native_dir = _extract_natives(jars)
    if not jpype.isJVMStarted():
        try:
            jpype.startJVM(classpath=[str(native_dir)] + jars, convertStrings=True)
        except Exception as e:  # pragma: no cover - JVM absente
            raise TweetyUnavailable(f"impossible de démarrer la JVM : {e}") from e
    try:
        _define_classes(jpype)
    except Exception as e:  # pragma: no cover
        raise TweetyUnavailable(f"classes Tweety introuvables (version {TWEETY_VERSION} ?) : {e}") from e
    try:
        # Tweety instancie toujours ce solveur (cf. docstring) : on vérifie ici
        # que la bibliothèque native se charge, plutôt qu'en plein calcul.
        _CLASSES["native"]()
    except Exception as e:  # pragma: no cover - dépend de l'OS
        raise TweetyUnavailable(f"bibliothèque native MiniSat de Tweety non chargeable : {e}") from e
    _READY = True


def _extract_natives(jars: List[str]) -> Path:
    """Copie minisat/lingeling/picosat (.so/.dll) hors du JAR ``adf``."""
    import zipfile

    target = libs_dir() / "native"
    target.mkdir(parents=True, exist_ok=True)
    for jar in jars:
        with zipfile.ZipFile(jar) as z:
            for name in z.namelist():
                if name.endswith((".so", ".dll")) and "/" not in name:
                    out = target / name
                    if not out.exists() or out.stat().st_size != z.getinfo(name).file_size:
                        out.write_bytes(z.read(name))
    return target


def _define_classes(jpype) -> None:
    from jpype import JImplements, JOverride
    from pysat.solvers import Solver

    J = jpype.JClass
    HashSet = J("java.util.HashSet")

    @JImplements("org.tweetyproject.arg.adf.sat.SatSolverState")
    class PySatSolverState:
        """Port Python de ``NativeMinisatSolver.MinisatSolverState`` (Tweety 1.30)."""

        def __init__(self):
            self.solver = Solver(name="g4")
            self.top = 0
            self.fixed: Dict[object, int] = {}
            self.transient: Dict[object, int] = {}
            self.assumptions: Optional[List[int]] = None

        def _map(self, atom) -> int:
            table = self.transient if atom.isTransient() else self.fixed
            var = table.get(atom)
            if var is None:
                self.top += 1
                var = table[atom] = self.top
            return var

        def _lit(self, literal) -> int:
            v = self._map(literal.getAtom())
            return v if literal.isPositive() else -v

        @JOverride
        def satisfiable(self):
            self.transient = {}
            assumptions, self.assumptions = self.assumptions or [], None
            return self.solver.solve(assumptions=assumptions)

        @JOverride
        def witness(self, *args):
            filt = list(args[0]) if args else list(self.fixed.keys())
            if not self.satisfiable():
                return None
            model = set(l for l in (self.solver.get_model() or []) if l > 0)
            out = HashSet()
            for atom in filt:
                if self._map(atom) in model:
                    out.add(atom)
            return out

        @JOverride
        def assume(self, literal):
            if self.assumptions is None:
                self.assumptions = []
            self.assumptions.append(self._lit(literal))

        @JOverride
        def add(self, clause):
            lits = [self._lit(l) for l in clause]
            self.solver.add_clause(lits)
            return True

        @JOverride
        def close(self):
            self.solver.delete()

    @JImplements("org.tweetyproject.arg.adf.sat.IncrementalSatSolver")
    class PySatIncrementalSolver:
        @JOverride
        def createState(self):
            return PySatSolverState()

    _CLASSES.update(
        pysat=PySatIncrementalSolver,
        native=J("org.tweetyproject.arg.adf.sat.solver.NativeMinisatSolver"),
        Parser=J("org.tweetyproject.arg.adf.io.KppADFFormatParser"),
        SatLinkStrategy=J("org.tweetyproject.arg.adf.semantics.link.SatLinkStrategy"),
        admissible=J("org.tweetyproject.arg.adf.reasoner.AdmissibleReasoner"),
        complete=J("org.tweetyproject.arg.adf.reasoner.CompleteReasoner"),
        grounded=J("org.tweetyproject.arg.adf.reasoner.GroundReasoner"),
        preferred=J("org.tweetyproject.arg.adf.reasoner.PreferredReasoner"),
        model=J("org.tweetyproject.arg.adf.reasoner.ModelReasoner"),
    )


def compute(adf: ADF, kind: str, solver: str = "native") -> List[Interpretation]:
    """Interprétations de la sémantique ``kind`` selon Tweety, triées comme
    :func:`adf_g01.semantics.compute`. ``solver`` : ``"native"`` ou ``"pysat"``."""
    start()
    c = _CLASSES
    if solver not in ("native", "pysat"):
        raise ValueError("solver doit valoir 'native' ou 'pysat'")
    solver = c[solver]()
    parser = c["Parser"](c["SatLinkStrategy"](solver), True)
    jadf = parser.parse(write_adf(adf))
    reasoner = c[kind](solver)
    result = set()
    for interp in reasoner.getModels(jadf):
        values: Dict[str, Optional[bool]] = {}
        for a in interp.satisfied():
            values[str(a.getName())] = True
        for a in interp.unsatisfied():
            values[str(a.getName())] = False
        result.add(adf.interpretation(values))
    from .semantics import _sort_key
    return sorted(result, key=_sort_key)
