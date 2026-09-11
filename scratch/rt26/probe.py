"""Probe a LIST of full-text queries and report, for each: the total matching pages,
how many were paged, and how many fall in the target place. Cheap triage before
spending a sweep on any one phrasing.

  tools\venv\Scripts\python.exe scratch/rt26/probe.py <place> <pages> <per> "q1" "q2" ...
"""
import sys

sys.path.insert(0, "tools")
sys.path.insert(0, "scratch/rt26")
from ft import search, clean

RECTYPE_LEGAL = "c.recordTypeId1=on&f.recordTypeId0=122797"


def probe(q, place, pages, per, params=None):
    pc = place.lower()
    total, seen, kept = None, 0, []
    for p in range(pages):
        d = search(q, per, None, None, p * per, params)
        if d is None:
            break
        if total is None:
            total = d.get("results")
        ents = d.get("entries") or []
        if not ents:
            break
        seen += len(ents)
        for e in ents:
            c = e.get("content") or {}
            if pc in str(c.get("recordPlace") or "").lower():
                kept.append(e)
        if len(ents) < per:
            break
    return total, seen, kept


if __name__ == "__main__":
    place = sys.argv[1]
    pages = int(sys.argv[2])
    per = int(sys.argv[3])
    for q in sys.argv[4:]:
        total, seen, kept = probe(q, place, pages, per)
        cov = "ALL" if (total is not None and seen >= total) else "PARTIAL"
        print("")
        print("%-52s total=%-8s paged=%-6d %s  in %s: %d"
              % (q, total, seen, cov, place, len(kept)))
        for e in kept:
            c = e.get("content") or {}
            print("      -> %s | %s | %s | %s"
                  % (c.get("title"), c.get("recordDate"), c.get("recordType"), e.get("id")))
            for h in (c.get("highlightTexts") or [])[:2]:
                print("         %s" % clean(h)[:160])
