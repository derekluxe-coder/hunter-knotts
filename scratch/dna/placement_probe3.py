# -*- coding: utf-8 -*-
import json, os, re, sys, collections
ROOT = r"C:\users\derek\hunter-knotts"
sys.path.insert(0, os.path.join(ROOT,"tools"))
import dna_crosscheck as X
G = os.path.join(ROOT,"dna","gedmatch")
new = json.load(open(os.path.join(G,"NEW_vs_FTDNA_20260919.json"), encoding="utf-8"))

def up(s): return str(s or "").strip().upper()
ypat = re.compile(r"M167|SRY2627|Z209")
yh = [r for r in new if ypat.search(up(r.get("Y_haplo")))]
print("Y rare-branch rows:", len(yh), [(r["Y_haplo"], r["shared_cm"]) for r in yh])
print("all Y values sorted:", sorted({up(r.get("Y_haplo")) for r in new if up(r.get("Y_haplo"))}))
mt13 = [r for r in new if re.match(r"^H13(?![0-9])", str(r.get("MT_haplo") or ""))]
print("mt H13*:", len(mt13), [(r["MT_haplo"], r["shared_cm"]) for r in mt13])
mtx = [r for r in new if str(r.get("MT_haplo") or "") in ("H13a1a1","H13a1a1a")]
print("mt exact terminal:", len(mtx))

# record side
cls, by_ahn, persons = X.build_chart_index()
pri = X.priority_lines()
oc = X.open_conflicts()
slots = X.empty_slots(by_ahn)
xp = X.x_path(by_ahn)
print("priority lines:", pri)
print("open conflicts:", len(oc))
print("empty slots:", len(slots))
print("X-path empty slots:", xp["empty_slots_on_path"])
print("X-path on-chart ahns:", xp["on_chart"])
# conflicts touching chart surnames
for cid,c in list(oc.items())[:8]:
    print(" ", cid, c["status"], c["severity"], c["ahn"], (c["question"] or "")[:90])
