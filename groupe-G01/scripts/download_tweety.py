"""Télécharge les JAR TweetyProject 1.30 nécessaires au module ``arg.adf``.

Usage ::

    python scripts/download_tweety.py            # dans ./libs
    python scripts/download_tweety.py --dest D   # ailleurs (puis TWEETY_LIBS=D)

Les JAR (licence LGPL-3.0) ne sont pas commités : ``libs/`` est ignoré par Git.
Seuls les modules réellement utilisés par ``arg.adf`` sont récupérés depuis
Maven Central (environ 2 Mo au total).
"""
from __future__ import annotations

import argparse
import sys
import urllib.request
from pathlib import Path

VERSION = "1.30"
MAVEN = "https://repo1.maven.org/maven2"
#: (groupId, artifactId) — dépendances de org.tweetyproject.arg:adf
MODULES = [
    ("org.tweetyproject.arg", "adf"),
    ("org.tweetyproject.arg", "dung"),
    ("org.tweetyproject", "commons"),
    ("org.tweetyproject", "graphs"),
    ("org.tweetyproject", "math"),
    ("org.tweetyproject.logics", "commons"),
    ("org.tweetyproject.logics", "pl"),
]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dest", default=str(Path(__file__).resolve().parents[1] / "libs"))
    ap.add_argument("--version", default=VERSION)
    args = ap.parse_args(argv)
    dest = Path(args.dest)
    dest.mkdir(parents=True, exist_ok=True)
    ok = True
    for group, artifact in MODULES:
        # nom local unique : deux modules s'appellent « commons »
        local = dest / f"tweety-{group.split('.')[-1]}-{artifact}-{args.version}.jar"
        if local.exists() and local.stat().st_size > 0:
            print(f"déjà présent  {local.name}")
            continue
        url = f"{MAVEN}/{group.replace('.', '/')}/{artifact}/{args.version}/{artifact}-{args.version}.jar"
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                local.write_bytes(r.read())
            print(f"téléchargé    {local.name}  ({local.stat().st_size // 1024} Ko)")
        except Exception as e:  # réseau, 404…
            ok = False
            print(f"ÉCHEC         {url} : {e}", file=sys.stderr)
    print("OK" if ok else "Des téléchargements ont échoué : la comparaison Tweety sera sautée.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
