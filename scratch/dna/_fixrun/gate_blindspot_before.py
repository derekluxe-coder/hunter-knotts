# -*- coding: utf-8 -*-
"""Show the blind spot was REAL: run the same three payloads against the PRE-FIX universe
(NEW_vs_FTDNA + onetomany + segments + TRIANGULATION_CLUSTERS only). Each must be ACCEPTED -
i.e. slip straight through - which is what made the gate a gate in name only."""
import json, os, re, sys, importlib.util

ROOT = r"C:\users\derek\hunter-knotts"
G = os.path.join(ROOT, "dna", "gedmatch")
sys.path.insert(0, os.path.join(ROOT, "tools"))

spec = importlib.util.spec_from_file_location(
    "pnc_old", os.path.join(ROOT, "scratch", "dna", "_fixrun", "generator_before.py"))
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)


def tokens(n):
    n = re.sub(r"\(.*?\)", " ", str(n or ""))
    return [t for t in re.split(r"[^A-Za-z\u00C0-\u024F]+", n) if len(t) >= 3]


forbidden = set()
new = json.load(open(os.path.join(G, "NEW_vs_FTDNA_20260919.json"), encoding="utf-8"))
allrows = json.load(open(os.path.join(G, "onetomany_20260919.json"), encoding="utf-8"))["data"]
for r in new + allrows:
    forbidden |= {r.get("kit_num"), r.get("kit_num_ext"), r.get("email"), r.get("name")}
    forbidden |= set(tokens(r.get("name")))
for s in json.load(open(os.path.join(G, "segments_20260919.json"), encoding="utf-8"))["segments"]:
    forbidden |= {s[0], s[7], s[9]}
    forbidden |= set(tokens(s[7]))
for c in json.load(open(os.path.join(G, "TRIANGULATION_CLUSTERS.json"), encoding="utf-8")):
    for m in c["members"]:
        forbidden.add(m["kit"])
        forbidden |= set(tokens(m.get("name")))
forbidden = {v for v in forbidden if v}

tri = json.load(open(os.path.join(G, "triangulation_20260919.json"), encoding="utf-8"))
d = [r for r in tri["rows"] if isinstance(r, list) and len(r) == 11][0]
tree_ged = json.load(open(os.path.join(G, "TREE_6214816_20260920.json"), encoding="utf-8"))["ged"]

print("PRE-FIX universe size: %d values" % len(forbidden))
for label, payload in (("T1 unmasked email from triangulation", d[3]),
                       ("T2 kit number from triangulation", d[1]),
                       ("T3 GEDCOM id from TREE capture", tree_ged)):
    text = "A report sentence mentioning %s here." % payload
    try:
        old.gate(text, forbidden, set())
        print("  %-40s SLIPPED THROUGH (blind spot confirmed)" % label)
    except SystemExit as e:
        print("  %-40s caught by a generic pattern: %s" % (label, str(e)[:60]))
