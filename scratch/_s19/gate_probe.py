import json, sys, tempfile, time
from pathlib import Path
ROOT = Path(r"C:/users/derek/hunter-knotts")
sys.path.insert(0, str(ROOT/"tools"))
import queue_ledger as ql
import conclude as cc

tmp = Path(tempfile.mkdtemp(prefix="s19_gate_"))
rec = tmp/"record"; rec.mkdir()
ql.REC = rec; ql.OUT = rec/"queue_ledger.json"
cc.REC = rec; cc.OUT = rec/"conclusions.json"

# minimal sources so conclude's doc check passes
json.dump([{"image":"media/A.jpg"},{"image":"media/B.jpg"}], open(rec/"sources.json","w"))
json.dump([], open(rec/"events.json","w"))
json.dump([], open(rec/"negatives.json","w"))
json.dump([], open(rec/"identities.json","w"))

gc = {"conclusion_id":"GC001","slot":2640,"ahn":2640,"relationship":"father of ahn 1320",
      "proposes":"Joannis Breuner","grade":"PROBABLE",
      "documents":["media/A.jpg","media/B.jpg"],
      "argument":"x"*420,
      "alternatives_excluded":[{"candidate":"Joannes Bruennlein","why":"distinct surname","evidence":"E0234"}],
      "overturned_by":"a Familienbuch Tafel naming other parents"}
json.dump([gc], open(rec/"conclusions.json","w"))

# seed a ledger with ONLY slot 2640 open
json.dump({"generated":"x","open_slots":[{"slot":2640}],"movements":[],"closed_slots":[]},
          open(rec/"queue_ledger.json","w"))

print("--- validate the GC as written ---")
print("problems:", cc.validate_one(gc, {"media/A.jpg","media/B.jpg"}))

print("\n--- PROBE 1: close slot 2640 via GC001 (slot matches) ---")
print("rc =", ql.close("close", 2640, "GC001"))

print("\n--- PROBE 2: close slot 2641 via GC001 (GC says slot 2640!) ---")
print("rc =", ql.close("close", 2641, "GC001"))

print("\n--- PROBE 3: close slot 99999 (never an open slot) via GC001 ---")
print("rc =", ql.close("close", 99999, "GC001"))

led = json.loads((rec/"queue_ledger.json").read_text())
print("\nmovements recorded:", [(m["slot"], m["action"], m["via"]) for m in led["movements"]])
print("closed_slots:", led["closed_slots"])
print("chain:", ql.verify_chain(led))

print("\n--- PROBE 4: argument of exactly 400 chars of the word 'the' repeated ---")
g2 = dict(gc, conclusion_id="GC002", argument="the "*100)
print("len:", len(g2["argument"]), "problems:", cc.validate_one(g2, {"media/A.jpg","media/B.jpg"}))

print("\n--- PROBE 5: cite the same document twice to reach MIN_DOCS ---")
g3 = dict(gc, conclusion_id="GC003", documents=["media/A.jpg","media/A.jpg"])
print("problems:", cc.validate_one(g3, {"media/A.jpg","media/B.jpg"}))

print("\n--- PROBE 6: cite a source registered but NOT on disk (phantom) ---")
g4 = dict(gc, conclusion_id="GC004", documents=["media/census_1950_ed3442_sh24.jpg","media/A.jpg"])
print("problems:", cc.validate_one(g4, {"media/A.jpg","media/census_1950_ed3442_sh24.jpg"}))
