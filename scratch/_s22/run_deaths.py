import os, sys, json, time
sys.path.insert(0, os.path.join("scratch", "_s22"))
import requests
from wv2 import query, count_found, rows_with_ids, save

s = requests.Session()
log = []

jobs = [
    ("d_stephens_ohio", dict(kind="death", last="Stephens", county="Ohio")),
    ("d_stevens_ohio", dict(kind="death", last="Stevens", county="Ohio")),
    ("d_filinda_any", dict(kind="death", first="Filinda", county="All")),
    ("d_felinda_any", dict(kind="death", first="Felinda", county="All")),
    ("d_phelinda_any", dict(kind="death", first="Phelinda", county="All")),
    ("d_malinda_stephens", dict(kind="death", first="Malinda", last="Stephens", county="All")),
    ("d_malinda_stevens", dict(kind="death", first="Malinda", last="Stevens", county="All")),
    ("d_stephens_sim_ohio", dict(kind="death", last="Stephens", county="Ohio", similar=True)),
    # births: does any Ohio Co Stephens birth carry a mother named Filinda?
    ("b_filinda_first_any", dict(kind="birth", first="Filinda", county="All")),
    ("b_felinda_first_any", dict(kind="birth", first="Felinda", county="All")),
    ("b_jones_ohio_1830s", dict(kind="birth", last="Jones", county="Ohio", year="1833", plusminus="5")),
    ("b_johnson_ohio_1830s", dict(kind="birth", last="Johnson", county="Ohio", year="1833", plusminus="5")),
]

for label, kw in jobs:
    kind = kw.pop("kind")
    try:
        r = query(s, kind, **kw)
        n = count_found(r.text)
        rows = rows_with_ids(r.text)
        save("res_%s.html" % label, r.text)
        print("[%s] %s -> RecLbl=%s rows=%d" % (label, kw, n, len(rows)))
        for row in rows[:60]:
            print("      ", row["id"], row["cells"][1:])
        log.append({"label": label, "kw": kw, "count": n,
                    "rows": [{"id": x["id"], "cells": x["cells"]} for x in rows]})
    except Exception as e:
        print("[%s] ERROR %r" % (label, e))
        log.append({"label": label, "kw": kw, "error": repr(e)})
    time.sleep(1.0)

with open(os.path.join("scratch", "_s22", "wv", "deaths.json"), "w", encoding="utf-8") as f:
    json.dump(log, f, indent=1)
print("\nwrote deaths.json")
