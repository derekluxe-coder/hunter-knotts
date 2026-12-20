import json
import time

import requests

HDRS = {"User-Agent": "Mozilla/5.0 verification-check derek genealogy"}
BASE = "https://www.loc.gov/collections/chronicling-america/"


def q(terms, extra=None):
    p = {"q": terms, "fo": "json", "c": 20}
    if extra:
        p.update(extra)
    try:
        r = requests.get(BASE, params=p, headers=HDRS, timeout=90)
    except Exception as e:
        print("ERR", terms, e)
        return
    print("=" * 80)
    print("QUERY:", terms, extra or "", "| http", r.status_code)
    if r.status_code != 200:
        return
    try:
        j = r.json()
    except Exception as e:
        print("  not json:", e, r.text[:200])
        return
    res = j.get("results", [])
    tot = (j.get("pagination") or {}).get("of")
    print("  total:", tot, "| returned:", len(res))
    for it in res[:12]:
        print(
            "   -",
            it.get("date"),
            "|",
            (it.get("title") or "")[:70],
            "|",
            (it.get("location_state") or it.get("location") or [""])[:2],
        )
        print("     ", it.get("id"))
    time.sleep(1)


q("Filinda Jones")
q("Filinda Stephens")
q("Filinda", {"start_date": "1855-01-01", "end_date": "1855-12-31"})
q("Stephens Jones married Wheeling", {"start_date": "1855-04-01", "end_date": "1855-06-30"})
q("Phelinda Stephens")
q("Felinda Stephens")
