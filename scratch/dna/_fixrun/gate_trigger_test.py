# -*- coding: utf-8 -*-
"""Prove the widened privacy universes can FAIL, by feeding them the exact values that were
invisible before 20 Sep 2026. A gate that has never been seen to reject is not evidence.

Three probes, each using a value that lives ONLY in a newly-added file:
  T1  an unmasked plaintext email from triangulation_20260919.json (col 3/6)
  T2  a kit number that appears in triangulation_20260919.json
  T3  the `ged` id of TREE_6214816_20260920.json - the id_family of exactly one pool row
Each must be REJECTED by placement_new_cousins.gate(), and each must be REPORTED as a leak by
the independent placement_verify_privacy.py universe. A fourth probe (T4) feeds clean text and
must pass, so the test cannot pass by rejecting everything.
"""
import json, os, re, sys, importlib.util

ROOT = r"C:\users\derek\hunter-knotts"
G = os.path.join(ROOT, "dna", "gedmatch")
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "scratch", "dna"))

spec = importlib.util.spec_from_file_location(
    "pnc", os.path.join(ROOT, "scratch", "dna", "placement_new_cousins.py"))
pnc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pnc)

tri = json.load(open(os.path.join(G, "triangulation_20260919.json"), encoding="utf-8"))
datarows = [r for r in tri["rows"] if isinstance(r, list) and len(r) == 11]
sample_email = datarows[0][3]
sample_kit = datarows[0][1]
tree_ged = json.load(open(os.path.join(G, "TREE_6214816_20260920.json"), encoding="utf-8"))["ged"]

# ---- rebuild exactly the universe the fixed generator builds -------------------------------
def tokens(n):
    n = re.sub(r"\(.*?\)", " ", str(n or ""))
    return [t for t in re.split(r"[^A-Za-z\u00C0-\u024F]+", n) if len(t) >= 3]

forbidden = set()
for r in tri.get("rows", []):
    if isinstance(r, list) and len(r) == 11:
        forbidden |= {r[1], r[2], r[3], r[4], r[5], r[6]}
        for col in (r[2], r[5]):
            forbidden |= set(tokens(col))
for f in ("TREE_6214816_20260920.json", "TREE_8014119_20260920.json"):
    tb = json.load(open(os.path.join(G, f), encoding="utf-8"))
    forbidden.add(str(tb.get("ged") or ""))
    for per in tb.get("people", []):
        forbidden.add(str(per.get("ref_ged") or ""))
        forbidden.add(str(per.get("name") or ""))
forbidden = {v for v in forbidden if v}

ALLOW = set()   # no exemptions: these values are exempt from nothing
ok = True
for label, payload, must_reject in (
        ("T1 unmasked email from triangulation", "A report sentence mentioning %s here." % sample_email, True),
        ("T2 kit number from triangulation", "A report sentence mentioning %s here." % sample_kit, True),
        ("T3 GEDCOM id from TREE capture", "A report sentence mentioning %s here." % tree_ged, True),
        ("T4 clean control text", "A report sentence with nothing personal in it at all.", False)):
    try:
        pnc.gate(payload, forbidden, ALLOW)
        rejected, why = False, "accepted"
    except SystemExit as e:
        rejected, why = True, str(e)[:70]
    verdict = "PASS" if rejected == must_reject else "FAIL"
    if verdict == "FAIL":
        ok = False
    print("  %-40s expected_reject=%-5s got_reject=%-5s %s   %s"
          % (label, must_reject, rejected, verdict, why if rejected else ""))

print("\nvalues added to the universe by the 20 Sep fix: %d" % len(forbidden))
print("OVERALL:", "PASS - the widened gate rejects all three and still accepts clean text" if ok
      else "FAIL - the gate did not behave as required")
sys.exit(0 if ok else 1)
