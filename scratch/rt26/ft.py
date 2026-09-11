"""FamilySearch FULL-TEXT search, with the snippet and the page id -- the piece
section 20 left undone.

Section 20 wrote: "the hits come back without snippets, so turning a hit list into a
named page still needs each ark opened one at a time. That is the next piece of
tooling." That was wrong about the response, not about the need: the payload carries
`content.textDocument` (the WHOLE page's OCR text) and `content.highlightTexts[]`
(the matched spans) on every entry. So a hit can be triaged, and its page named,
WITHOUT opening anything.

  tools\venv\Scripts\python.exe scratch/rt26/ft.py "<query>" [--count N]
        [--place "Jessamine, Kentucky, United States"] [--collection ID]
        [--full] [--grep WORD] [--save DIR]

  --full    print each hit's entire OCR text (a whole court-order page)
  --grep    print only the lines of the OCR text containing WORD (case-insensitive)
  --save    write each hit's OCR text to DIR/<n>_<arkid>.txt

Every printed hit gives: collection, place, date, type, ark id and the viewer URL,
so a route line can name a page before it is opened, and a capture can go straight
to the ark.
"""
import argparse
import json
import os
import re
import sys
import urllib.parse

sys.path.insert(0, "tools")
import browser_worker as bw

BASE = "https://www.familysearch.org/service/search/fulltext/search"


def search(q, count=25, place=None, collection=None, offset=0, params=None):
    bw.connect_to("familysearch.org")
    url = ("%s?count=%d&m.defaultFacets=on&m.queryRequireDefault=on&offset=%d&q.text=%s"
           % (BASE, count, offset, urllib.parse.quote(q)))
    if place:
        url += "&q.place=" + urllib.parse.quote(place)
    if collection:
        url += "&c.collectionId=on&f.collectionId=" + urllib.parse.quote(str(collection))
    if params:
        # raw facet params straight off a facet's own `params` field, e.g.
        # "c.recordPlace1=on&f.recordPlace0=10". q.place does NOT filter; facets do.
        url += "&" + params.lstrip("&")
    js = ("fetch(%s,{credentials:'include',headers:{'Accept':'application/json'}})"
          ".then(function(r){return r.text();})" % json.dumps(url))
    raw = bw.evaluate_await(js, timeout=120)
    if not raw:
        return None
    try:
        return json.loads(raw)
    except Exception:
        print("NOT JSON:", str(raw)[:400])
        return None


def clean(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s or "")).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("query")
    ap.add_argument("--count", type=int, default=25)
    ap.add_argument("--offset", type=int, default=0)
    ap.add_argument("--place")
    ap.add_argument("--params", help="raw facet params, e.g. 'c.collectionId=on&f.collectionId=3155869'")
    ap.add_argument("--place-contains", help="client-side filter on content.recordPlace (q.place does not filter)")
    ap.add_argument("--collection")
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--grep")
    ap.add_argument("--save")
    a = ap.parse_args()

    d = search(a.query, a.count, a.place, a.collection, a.offset, a.params)
    if d is None:
        sys.exit(1)
    ents = d.get("entries") or []
    print("QUERY: %s   place=%s   collection=%s   params=%s"
          % (a.query, a.place, a.collection, a.params))
    print("TOTAL MATCHING PAGES: %s      returned: %d" % (d.get("results"), len(ents)))
    if a.place_contains:
        pc = a.place_contains.lower()
        ents = [e for e in ents
                if pc in str((e.get("content") or {}).get("recordPlace") or "").lower()]
        print("KEPT after place-contains %r: %d" % (a.place_contains, len(ents)))
    if a.save:
        os.makedirs(a.save, exist_ok=True)

    for i, e in enumerate(ents):
        c = e.get("content") or {}
        arkid = e.get("id") or ""
        text = c.get("textDocument") or ""
        print("")
        print("[%d] %s" % (a.offset + i, c.get("title") or e.get("collectionTitle") or ""))
        print("    collection : %s" % (e.get("collectionTitle") or ""))
        print("    place/date : %s  |  %s  |  %s"
              % (c.get("recordPlace"), c.get("recordDate"), c.get("recordType")))
        print("    ark        : %s" % arkid)
        print("    viewer     : %s" % (e.get("sourceUrl") or ""))
        print("    ocr chars  : %d" % len(text))
        for h in (c.get("highlightTexts") or [])[:6]:
            print("    HIT> %s" % clean(h)[:300])
        if a.grep and text:
            pat = re.compile(re.escape(a.grep), re.I)
            for ln in text.splitlines():
                if pat.search(ln):
                    print("    GREP> %s" % clean(ln)[:300])
        if a.full and text:
            print("    ---- OCR TEXT ----")
            print(text)
            print("    ---- END ----")
        if a.save and text:
            fn = os.path.join(a.save, "%03d_%s.txt" % (a.offset + i, arkid.replace(":", "-")))
            with open(fn, "w", encoding="utf-8") as fh:
                fh.write("TITLE: %s\nPLACE: %s\nDATE: %s\nTYPE: %s\nARK: %s\nURL: %s\n\n"
                         % (c.get("title"), c.get("recordPlace"), c.get("recordDate"),
                            c.get("recordType"), arkid, e.get("sourceUrl")))
                fh.write(text)
            print("    saved      : %s" % fn)


if __name__ == "__main__":
    main()
