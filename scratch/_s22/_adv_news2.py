import time

import requests

HDRS = {"User-Agent": "Mozilla/5.0 verification-check derek genealogy"}
BASE = "https://www.loc.gov/collections/chronicling-america/"


def q(terms, extra=None, tries=4):
    p = {"q": terms, "fo": "json", "c": 20}
    if extra:
        p.update(extra)
    for i in range(tries):
        r = requests.get(BASE, params=p, headers=HDRS, timeout=120)
        if r.status_code == 200:
            break
        print("   retry", i, "http", r.status_code)
        time.sleep(25 * (i + 1))
    print("=" * 80)
    print("QUERY:", terms, extra or "", "| http", r.status_code)
    if r.status_code != 200:
        return
    j = r.json()
    res = j.get("results", [])
    tot = (j.get("pagination") or {}).get("of")
    print("  total:", tot, "| returned:", len(res))
    for it in res[:15]:
        print("   -", it.get("date"), "|", (it.get("title") or "")[:75])
        print("      ", it.get("id"))
    time.sleep(20)


q("Filinda Jones")
q("Filinda Stephens")
q("Phelinda Stephens")
