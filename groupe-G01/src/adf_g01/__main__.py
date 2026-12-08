"""Ligne de commande.

Exemples ::

    python -m adf_g01 data/examples/support.adf --semantics preferred
    python -m adf_g01 data/examples/joint_attack.adf -s all --verify --tweety
"""
from __future__ import annotations

import argparse
import sys
import time

from . import verifier
from .parser import read_adf
from .semantics import METHODS, SEMANTICS, Stats, compute


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="adf_g01", description="Sémantiques d'ADF (format k++ADF)")
    ap.add_argument("file", help="fichier .adf (format s(a). ac(a, formule).)")
    ap.add_argument("-s", "--semantics", default="all", choices=SEMANTICS + ("all",))
    ap.add_argument("-m", "--method", default="backtracking", choices=METHODS)
    ap.add_argument("--verify", action="store_true", help="contrôle par le vérificateur indépendant")
    ap.add_argument("--tweety", action="store_true", help="comparaison avec TweetyProject")
    args = ap.parse_args(argv)

    adf = read_adf(args.file)
    print(f"{len(adf)} arguments, {len(adf.links)} liens")
    for a in adf.arguments:
        print(f"  φ_{a} = {adf.condition(a)}")
    kinds = SEMANTICS if args.semantics == "all" else (args.semantics,)
    status = 0
    for kind in kinds:
        st = Stats()
        t0 = time.perf_counter()
        res = compute(adf, kind, args.method, st)
        dt = time.perf_counter() - t0
        print(f"\n[{kind}] {len(res)} interprétation(s) en {dt * 1000:.1f} ms {st.as_dict()}")
        for v in res:
            print("  ", adf.format(v))
        if args.verify:
            rep = verifier.check_all(adf, res, kind)
            if rep and len(adf) <= 10:
                rep = verifier.check_exhaustive(adf, res, kind)
            print("   vérificateur :", "OK" if rep else "ÉCHEC " + "; ".join(rep.violations[:3]))
            status |= not rep
        if args.tweety:
            from . import tweety_bridge
            ref = tweety_bridge.compute(adf, kind)
            same = set(ref) == set(res)
            print("   Tweety :", "identique" if same else f"DIFFÉRENT ({len(ref)} interprétations)")
            status |= not same
    return status


if __name__ == "__main__":
    sys.exit(main())
