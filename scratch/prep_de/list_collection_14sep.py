#!/usr/bin/env python
"""List Transkribus collection 2495613 and locate the 1777 baptism register's
neighbouring folio. Listing costs ZERO credits (tk_broker: "Zero credits are
spent by reconcile/status/collect"; this is the same read-only REST surface).

Goal: find whether the folio adjacent to 216_folio97_1777 (docId 18596675) is
already a document in the collection -- i.e. whether Derek's "free, we already
have the collection" holds for the NEIGHBOUR and not just for folio 97.
"""
import json
import os
import re
import urllib.request

API = "https://transkribus.eu/TrpServer/rest"
COLID = 2495613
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


docs = get(f"{API}/collections/{COLID}/list")
print(f"collection {COLID}: {len(docs)} documents\n")

# 1. the known folio-97 document
target = [d for d in docs if d.get("docId") == 18596675]
for d in target:
    print(f"KNOWN folio 97 -> docId={d['docId']} title={d.get('title')!r} "
          f"pages={d.get('nrOfPages')} created={d.get('created','')[:19]}")

# 2. anything whose title looks like a numbered folio / the same series
pat = re.compile(r"(folio|_fol|17\d\d|^\d{3}_)", re.I)
named = sorted([d for d in docs if pat.search(d.get("title", "") or "")],
               key=lambda d: d.get("title", ""))
print(f"\n{len(named)} document(s) whose title looks folio- or year-numbered:")
for d in named:
    print(f"  docId={d['docId']:>9}  {d.get('title')!r:44}  "
          f"pages={d.get('nrOfPages')}  {d.get('created','')[:19]}")

# 3. full title inventory, grouped by prefix, so nothing is missed
print("\nfull title inventory by prefix:")
groups = {}
for d in docs:
    t = d.get("title", "") or ""
    key = t[:9] if t else "(untitled)"
    groups.setdefault(key, []).append(t)
for key in sorted(groups):
    ts = sorted(groups[key])
    print(f"  {key:12} x{len(ts):<4} e.g. {ts[0]!r}"
          + (f" .. {ts[-1]!r}" if len(ts) > 1 else ""))

json.dump(docs, open("scratch/prep_de/_collection_14sep.json", "w",
                     encoding="utf-8"), ensure_ascii=False, indent=1)
print("\nfull listing saved: scratch/prep_de/_collection_14sep.json")
