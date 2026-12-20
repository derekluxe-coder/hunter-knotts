"""Standing dig, slots 128/129 — Thomas Hunter's parents, MADISON COUNTY, KENTUCKY.

The determinate record class: a GUARDIAN APPOINTMENT (or an estate division among
named heirs) in which our Thomas Hunter appears as the CHILD/WARD. He was born
about 1800 and married in Madison Co. KY on 10 Apr 1822, so a guardianship would
fall c.1805-1821 and an heirship any time before he leaves the county.

NOTE THE DIRECTION, which an earlier tab had backwards: "orphan of Thomas Hunter"
finds the children OF some Thomas Hunter. We want Thomas Hunter AS the orphan/ward,
or as a named heir.

Human-paced: one query, long settle, long gap. Read-only.
"""
import json
import os
import re
import sys
import time
import urllib.parse

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), "tools"))
import browser_worker as bw  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
BASE = "https://www.familysearch.org/en/search/full-text/results?q.text="

QUERIES = [
    ("g1", '"guardian to Thomas Hunter"'),
    ("g2", '"guardian of Thomas Hunter"'),
    ("g3", '"guardian for Thomas Hunter"'),
    ("g4", '"Thomas Hunter, orphan"'),
    ("g5", '"Thomas Hunter an infant"'),
    ("g6", '"Thomas Hunter, infant"'),
    ("h1", '"heirs of Hunter deceased" Madison Kentucky'),
    ("h2", '"Thomas Hunter" "Madison County" guardian'),
    ("m1", '"held for Madison" Hunter guardian'),
    ("m2", '"Madison County Court" Hunter orphan'),
    ("r1", '"Hunter" "Rentfroe" Madison'),
    ("r2", '"Thomas Hunter" Renfro Madison Kentucky'),
]


def settle(max_wait=34.0):
    t0 = time.time()
    last = ""
    while time.time() - t0 < max_wait:
        t = bw.read_text("body", limit=60000)["text"]
        if re.search(r"Full-Text Search Results \(\d", t) or "No results" in t or "0 results" in t.lower():
            return t
        last = t
        time.sleep(2.0)
    return last or t


def one(label, phrase, gap=8.0):
    url = BASE + urllib.parse.quote(phrase)
    bw.navigate(url, wait=6.0)
    t = settle()
    with open(os.path.join(OUT, "ft_%s.txt" % label), "w", encoding="utf-8") as fh:
        fh.write("PHRASE: %s\nURL: %s\n\n%s" % (phrase, url, t))
    m = re.search(r"Full-Text Search Results \((\d[\d,]*)\)", t)
    count = m.group(1) if m else "?"
    # collection headings look like "Nash, North Carolina. Probate Estate Case Files"
    cols = re.findall(r"^([A-Z][A-Za-z .'\-]+, [A-Z][A-Za-z ]+\. [^\n]+)$", t, re.M)
    ky = [c for c in cols if "Kentucky" in c]
    print("=" * 74)
    print("[%s] %s   -> %s results" % (label, phrase, count))
    if ky:
        print("  KENTUCKY collections in results:")
        for c in dict.fromkeys(ky):
            print("   *", c[:110])
    elif cols:
        print("  (no Kentucky collection; first collections seen:)")
        for c in list(dict.fromkeys(cols))[:5]:
            print("   -", c[:110])
    time.sleep(gap)
    return {"label": label, "phrase": phrase, "count": count,
            "kentucky_collections": list(dict.fromkeys(ky)),
            "all_collections": list(dict.fromkeys(cols))}


if __name__ == "__main__":
    bw.connect_to("familysearch.org")
    res = []
    for label, phrase in QUERIES:
        try:
            res.append(one(label, phrase))
        except Exception as exc:
            print("[%s] ERROR %s" % (label, exc))
            res.append({"label": label, "phrase": phrase, "error": str(exc)})
    with open(os.path.join(OUT, "ft_dig_summary.json"), "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1)
    print("\nwrote ft_dig_summary.json")
