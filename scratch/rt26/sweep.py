"""Page a FamilySearch full-text query to exhaustion and keep only the hits whose
recordPlace matches -- the county sweep the standing dig needs.

q.place does NOT filter the API (proved 10 Sep: a Jessamine query returned Louisville
newspapers and Nova Scotia deeds). Place is a FACET drill-down, and the facet ids are
opaque. Paging and filtering client-side is exact, cheap and needs no facet archaeology.

  tools\venv\Scripts\python.exe scratch/rt26/sweep.py "<query>" --place Jessamine
        [--pages N] [--per 100] [--collection ID] [--grep WORD] [--save DIR]

Prints one line per kept hit (volume, year, type, ark) plus the grepped OCR lines,
and a coverage line saying how much of the result set was actually paged -- so a
negative out of this tool can state its own coverage instead of implying it.
"""
import argparse
import os
import re
import sys

sys.path.insert(0, "tools")
sys.path.insert(0, "scratch/rt26")
from ft import search, clean


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("query")
    ap.add_argument("--place", required=True)
    ap.add_argument("--pages", type=int, default=5)
    ap.add_argument("--per", type=int, default=100)
    ap.add_argument("--collection")
    ap.add_argument("--params")
    ap.add_argument("--grep")
    ap.add_argument("--save")
    a = ap.parse_args()

    if a.save:
        os.makedirs(a.save, exist_ok=True)
    pc = a.place.lower()
    total = None
    seen = 0
    kept = []
    for p in range(a.pages):
        off = p * a.per
        d = search(a.query, a.per, None, a.collection, off, a.params)
        if d is None:
            print("  (request failed at offset %d)" % off)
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
        if len(ents) < a.per:
            break

    print("QUERY   : %s" % a.query)
    print("PLACE   : %s" % a.place)
    print("COVERAGE: paged %d of %s matching pages (%d pages x %d)"
          % (seen, total, a.pages, a.per))
    print("KEPT    : %d" % len(kept))
    for i, e in enumerate(kept):
        c = e.get("content") or {}
        text = c.get("textDocument") or ""
        print("")
        print("[%d] %s  |  %s  |  %s" % (i, c.get("title"), c.get("recordDate"), c.get("recordType")))
        print("    collection: %s" % e.get("collectionTitle"))
        print("    ark       : %s" % e.get("id"))
        print("    viewer    : %s" % e.get("sourceUrl"))
        for h in (c.get("highlightTexts") or [])[:4]:
            print("    HIT> %s" % clean(h)[:200])
        if a.grep and text:
            pat = re.compile(a.grep, re.I)
            for ln in text.splitlines():
                if pat.search(ln):
                    print("    GREP> %s" % clean(ln)[:400])
        if a.save and text:
            fn = os.path.join(a.save, "%03d_%s.txt" % (i, str(e.get("id")).replace(":", "-")))
            with open(fn, "w", encoding="utf-8") as fh:
                fh.write("TITLE: %s\nPLACE: %s\nDATE: %s\nTYPE: %s\nARK: %s\nURL: %s\n\n"
                         % (c.get("title"), c.get("recordPlace"), c.get("recordDate"),
                            c.get("recordType"), e.get("id"), e.get("sourceUrl")))
                fh.write(text)


if __name__ == "__main__":
    main()
