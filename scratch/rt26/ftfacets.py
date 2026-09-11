"""List the FACETS of a FamilySearch full-text query -- the collections and, more
useful for a county dig, the VOLUMES the corpus actually holds for a place.

  tools\venv\Scripts\python.exe scratch/rt26/ftfacets.py "<query>" [place] [--all]
"""
import json
import sys

sys.path.insert(0, "tools")
sys.path.insert(0, "scratch/rt26")
from ft import search


def main():
    q = sys.argv[1]
    params = None
    show_all = "--all" in sys.argv
    for i, arg in enumerate(sys.argv):
        if arg == "--params":
            params = sys.argv[i + 1]
    d = search(q, 1, None, None, 0, params)
    if d is None:
        sys.exit(1)
    print("TOTAL: %s" % d.get("results"))
    for f in d.get("facets") or []:
        subs = f.get("facets") or []
        print("")
        print("== FACET: %s   (%d values, count %s)"
              % (f.get("displayName"), len(subs), f.get("count")))
        for s in (subs if show_all else subs[:40]):
            print("   %8s  %-72s  %s"
                  % (s.get("count"), str(s.get("displayName"))[:72], s.get("params")))


if __name__ == "__main__":
    main()
