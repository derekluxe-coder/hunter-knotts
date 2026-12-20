import os, sys, json, time
sys.path.insert(0, os.path.join("scratch", "_s22"))
import requests
from wv2 import query, count_found, rows_with_ids, save

s = requests.Session()
log = []

jobs = [
    ("m_bride_Filinda_all", dict(kind="marriage", bfirst="Filinda", county="All")),
    ("m_bride_Philinda_all", dict(kind="marriage", bfirst="Philinda", county="All")),
    ("m_bride_Phelinda_all", dict(kind="marriage", bfirst="Phelinda", county="All")),
    ("m_johnson_ohio_1855pm5", dict(kind="marriage", blast="Johnson", county="Ohio",
                                    year="1855", plusminus="5")),
    ("m_jones_ohio_1855pm5", dict(kind="marriage", blast="Jones", county="Ohio",
                                  year="1855", plusminus="5")),
    ("m_groom_WmH_Stephens_all", dict(kind="marriage", glast="Stephens", gfirst="William", county="All")),
    ("m_bride_Jones_Filinda", dict(kind="marriage", blast="Jones", bfirst="Filinda", county="All")),
    ("b_stephens_ohio_1855pm5", dict(kind="birth", last="Stephens", county="Ohio",
                                     year="1855", plusminus="5")),
    # A Jones birth in Ohio Co naming Filinda is impossible (reg. starts 1853) - test Jones deaths
    ("d_jones_ohio", dict(kind="death", last="Jones", county="Ohio", year="1855", plusminus="5")),
]

for label, kw in jobs:
    kind = kw.pop("kind")
    try:
        r = query(s, kind, **kw)
        n = count_found(r.text)
        rows = rows_with_ids(r.text)
        save("res_%s.html" % label, r.text)
        err = "No records found" in r.text
        print("[%s] %s -> RecLbl=%s rows=%d%s" % (label, kw, n, len(rows),
                                                  "  (NO RECORDS FOUND)" if err else ""))
        for row in rows[:45]:
            print("      ", row["id"], row["cells"][1:])
        log.append({"label": label, "kw": kw, "count": n, "no_records": err,
                    "rows": [{"id": x["id"], "cells": x["cells"]} for x in rows]})
    except Exception as e:
        print("[%s] ERROR %r" % (label, e))
        log.append({"label": label, "kw": kw, "error": repr(e)})
    time.sleep(1.0)

json.dump(log, open(os.path.join("scratch", "_s22", "wv", "final.json"), "w",
                    encoding="utf-8"), indent=1)
print("\nwrote final.json")
