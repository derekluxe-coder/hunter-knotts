# -*- coding: utf-8 -*-
"""Local-only debug: run the generator with gate() instrumented so the candidate text (the
text that would be written, not the stale file on disk) is tested, and report every flagged
value by SHAPE and source file. Nothing is written: the instrumented gate still refuses.
"""
import json, os, re, sys, importlib.util

ROOT = r"C:\users\derek\hunter-knotts"
G = os.path.join(ROOT, "dna", "gedmatch")
sys.path.insert(0, os.path.join(ROOT, "tools"))

spec = importlib.util.spec_from_file_location(
    "pnc", os.path.join(ROOT, "scratch", "dna", "placement_new_cousins.py"))
pnc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pnc)


def tokens(n):
    n = re.sub(r"\(.*?\)", " ", str(n or ""))
    return [t for t in re.split(r"[^A-Za-z\u00C0-\u024F]+", n) if len(t) >= 3]


# where each forbidden value came from, rebuilt the same way the generator builds it
src = {}


def add(v, where):
    if v:
        src.setdefault(str(v), where)


new = json.load(open(os.path.join(G, "NEW_vs_FTDNA_20260919.json"), encoding="utf-8"))
allr = json.load(open(os.path.join(G, "onetomany_20260919.json"), encoding="utf-8"))["data"]
for r in new + allr:
    for v in (r.get("kit_num"), r.get("kit_num_ext"), r.get("email"), r.get("name")):
        add(v, "pool")
    for t in tokens(r.get("name")):
        add(t, "pool-name-token")
for s in json.load(open(os.path.join(G, "segments_20260919.json"), encoding="utf-8"))["segments"]:
    for v in (s[0], s[7], s[9]):
        add(v, "segments")
    for t in tokens(s[7]):
        add(t, "segments-name-token")
for c in json.load(open(os.path.join(G, "TRIANGULATION_CLUSTERS.json"), encoding="utf-8")):
    for m in c["members"]:
        add(m["kit"], "clusters")
        for t in tokens(m.get("name")):
            add(t, "clusters-name-token")
tri = json.load(open(os.path.join(G, "triangulation_20260919.json"), encoding="utf-8"))
for r in tri.get("rows", []):
    if isinstance(r, list) and len(r) == 11:
        for v in (r[1], r[2], r[3], r[4], r[5], r[6]):
            add(v, "triangulation")
        for col in (r[2], r[5]):
            for t in tokens(col):
                add(t, "triangulation-name-token")
for f in ("TREE_6214816_20260920.json", "TREE_8014119_20260920.json"):
    tb = json.load(open(os.path.join(G, f), encoding="utf-8"))
    add(str(tb.get("ged") or ""), "tree-ged-id")
    for per in tb.get("people", []):
        add(str(per.get("ref_ged") or ""), "tree-ref-ged")
        if not per.get("living_hidden"):
            add(str(per.get("name") or ""), "tree-person-name")

real_gate = pnc.gate
calls = []


def spy(text, forbidden, allow):
    present = set(t.lower() for t in re.findall(r"[A-Za-z0-9]+", text))
    hits = []
    for v in forbidden:
        parts = [p for p in re.findall(r"[A-Za-z0-9]+", str(v or "").lower()) if len(p) >= 3]
        if not parts or all(p in allow for p in parts) or not all(p in present for p in parts):
            continue
        if len(parts) == 1 or re.search(r"[^A-Za-z0-9]+".join(re.escape(p) for p in parts),
                                        text, re.I):
            hits.append((src.get(str(v), "UNKNOWN-SOURCE"),
                         re.sub(r"[A-Za-z]", "x", str(v)), len(str(v)),
                         # one line of surrounding context, letters masked
                         re.sub(r"[A-Za-z]", "x", (re.search(
                             r".{0,45}" + re.escape(str(v)) + r".{0,45}", text, re.I) or
                             re.match(r"", "")).group(0) if re.search(
                             re.escape(str(v)), text, re.I) else "")))
    calls.append((len(text), hits))
    print("gate call #%d over %d chars: %d flagged" % (len(calls), len(text), len(hits)))
    for h in sorted(set(hits)):
        print("    source=%-24s shape=%-26r len=%d" % h[:3])
        if h[3]:
            print("        context shape: %r" % h[3])
    return real_gate(text, forbidden, allow)


pnc.gate = spy
try:
    pnc.main()
    print("\nGATE PASSED - nothing flagged")
except SystemExit as e:
    print("\nrefused as expected:", str(e)[:80])
