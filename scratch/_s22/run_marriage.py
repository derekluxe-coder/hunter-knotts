import os, sys, json, time
sys.path.insert(0, os.path.join("scratch", "_s22"))
import requests
from wv2 import query, count_found, rows_with_ids, save

s = requests.Session()
log = []

jobs = [
    ("m_groomStephens_ohio", dict(kind="marriage", glast="Stephens", county="Ohio")),
    ("m_groomStevens_ohio", dict(kind="marriage", glast="Stevens", county="Ohio")),
    ("m_brideJohnson_ohio", dict(kind="marriage", blast="Johnson", county="Ohio")),
    ("m_brideJones_ohio", dict(kind="marriage", blast="Jones", county="Ohio")),
    ("m_Stephens_x_Johnson", dict(kind="marriage", glast="Stephens", blast="Johnson", county="All")),
    ("m_Stevens_x_Johnson", dict(kind="marriage", glast="Stevens", blast="Johnson", county="All")),
    ("m_Stephens_x_Jones", dict(kind="marriage", glast="Stephens", blast="Jones", county="All")),
    ("m_Stevens_x_Jones", dict(kind="marriage", glast="Stevens", blast="Jones", county="All")),
    ("m_bride_Felinda_all", dict(kind="marriage", bfirst="Felinda", county="All")),
    ("m_bride_Malinda_Johnson", dict(kind="marriage", bfirst="Malinda", blast="Johnson", county="All")),
]

for label, kw in jobs:
    kind = kw.pop("kind")
    try:
        r = query(s, kind, **kw)
        n = count_found(r.text)
        rows = rows_with_ids(r.text)
        save("res_%s.html" % label, r.text)
        print("[%s] %s -> RecLbl=%s rows=%d" % (label, kw, n, len(rows)))
        for row in rows[:40]:
            print("      ", row["id"], row["cells"][1:])
        log.append({"label": label, "kw": kw, "count": n,
                    "rows": [{"id": x["id"], "cells": x["cells"]} for x in rows]})
    except Exception as e:
        print("[%s] ERROR %r" % (label, e))
        log.append({"label": label, "kw": kw, "error": repr(e)})
    time.sleep(1.0)

with open(os.path.join("scratch", "_s22", "wv", "marriages.json"), "w", encoding="utf-8") as f:
    json.dump(log, f, indent=1)
print("\nwrote marriages.json")
