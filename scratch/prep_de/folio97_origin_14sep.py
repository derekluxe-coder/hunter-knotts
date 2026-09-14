#!/usr/bin/env python
"""Ask Transkribus what folio 97's document actually IS -- original filename,
image URL, page metadata -- so the ADJACENT folio can be located at its true
source. Read-only REST; zero credits.

Why this matters: the collection listing shows '216_folio97_1777.jpg' is a
SINGLETON (no folio 96, no folio 98). Each document in this collection is a
separately uploaded frame, not a paginated register, so the neighbour cannot
be pulled from Transkribus -- it was never put there. To fetch it from the
archive of origin we need the volume/frame id behind the '216' prefix.
"""
import json
import os
import urllib.request

API = "https://transkribus.eu/TrpServer/rest"
COLID = 2495613
DOCID = 18596675
TOKPATH = os.path.join(os.environ.get("USERPROFILE", os.path.expanduser("~")),
                       ".zcode", "tk_tokens.json")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "Chrome/128.0.0.0 Safari/537.36")


def hdr():
    t = json.load(open(TOKPATH))
    return {"Authorization": "Bearer " + t["at"], "User-Agent": UA,
            "Accept": "application/json"}


def get(url):
    req = urllib.request.Request(url, headers=hdr())
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


fd = get(f"{API}/collections/{COLID}/{DOCID}/fulldoc")
md = fd.get("md", {})
print("document metadata:")
for k in sorted(md):
    v = md[k]
    if isinstance(v, (str, int, float)) and str(v):
        print(f"  {k:24} {v}")

print("\npages:")
for p in fd.get("pageList", {}).get("pages", []):
    print(f"  pageNr={p.get('pageNr')}  imgFileName={p.get('imgFileName')!r}")
    for key in ("url", "imgUrl", "thumbUrl", "key", "imageId", "width", "height"):
        if p.get(key):
            print(f"      {key:12} {p.get(key)}")
    ts = p.get("tsList", {}).get("transcripts", [])
    print(f"      transcripts: {len(ts)}")

json.dump(fd, open("scratch/prep_de/_folio97_fulldoc_14sep.json", "w",
                   encoding="utf-8"), ensure_ascii=False, indent=1)
print("\nsaved: scratch/prep_de/_folio97_fulldoc_14sep.json")
