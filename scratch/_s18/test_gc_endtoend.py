"""Exercise the GRADED-CONCLUSION close path end to end, on a COPY.

I told Derek this path had never been run. queue_ledger.py hardcodes
REC = ROOT/"record", so rather than mutate the real hash-chained ledger the
module is loaded and its REC/OUT repointed at a throwaway copy of record/. The
real ledger is never opened for writing.

What this proves or breaks: the GC prefix branch, the kind->filename map, the
close-time re-validation, the CONCLUDED action word, the chain hash, and that a
concluded slot actually leaves open_slots.
"""
import importlib.util
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

tmp = Path(tempfile.mkdtemp(prefix="gc_e2e_"))
shutil.copytree("record", tmp / "record")
print(f"working on a copy at {tmp}")

spec = importlib.util.spec_from_file_location("ql", os.path.join("tools", "queue_ledger.py"))
ql = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ql)
ql.ROOT = tmp
ql.REC = tmp / "record"
ql.OUT = ql.REC / "queue_ledger.json"

# a well-formed conclusion for a real open slot, citing two real registered docs
src = json.load(open(ql.REC / "sources.json", encoding="utf-8"))
docs = [s["image"] for s in src if isinstance(s, dict) and s.get("image")][:2]
led = json.load(open(ql.OUT, encoding="utf-8"))
slot = led["open_slots"][0]["slot"]
open_before = len(led["open_slots"])
moves_before = len(led.get("movements") or [])

GC = {
    "conclusion_id": "GC001", "date": "2026-09-17", "slot": slot, "ahn": slot,
    "relationship": f"TEST - parent of the child at slot {slot}",
    "proposes": "a test conclusion, on a throwaway copy",
    "grade": "PROBABLE", "documents": docs,
    "argument": "TEST ARGUMENT, long enough to clear the minimum. " * 12,
    "alternatives_excluded": [{"candidate": "a competing candidate",
                               "why": "wrong generation on the stated ages",
                               "evidence": "a census age"}],
    "overturned_by": "any document naming a different parent for this person",
}
json.dump([GC], open(ql.REC / "conclusions.json", "w", encoding="utf-8"))

print(f"\nclosing slot {slot} via GC001 ...")
rc = ql.close("close", slot, "GC001", session="e2e-test")
print(f"  return code: {rc} (0 = accepted)")

led = json.load(open(ql.OUT, encoding="utf-8"))
mv = (led.get("movements") or [])
print(f"  open slots  : {open_before} -> {len(led['open_slots'])}")
print(f"  movements   : {moves_before} -> {len(mv)}")
if mv:
    m = mv[-1]
    print(f"  action word : {m.get('action')}   (must be CONCLUDED)")
    print(f"  kind        : {m.get('kind')}")
    print(f"  chain       : {str(m.get('chain'))[:16]}...")
print(f"  chain check : {ql.verify_chain(led) or 'intact'}")
print(f"  slot gone from open_slots: {slot not in [s['slot'] for s in led['open_slots']]}")

# and the refusal path, on the same copy: weaken the conclusion AFTER the fact
GC_BAD = dict(GC, conclusion_id="GC002", slot=led["open_slots"][0]["slot"],
              documents=docs[:1])
json.dump([GC, GC_BAD], open(ql.REC / "conclusions.json", "w", encoding="utf-8"))
print("\nclosing another slot via a ONE-DOCUMENT conclusion (must be refused) ...")
rc2 = ql.close("close", GC_BAD["slot"], "GC002", session="e2e-test")
print(f"  return code: {rc2} (2 = refused)")

shutil.rmtree(tmp, ignore_errors=True)
print(f"\ncopy removed. Real ledger untouched: "
      f"{len(json.load(open('record/queue_ledger.json', encoding='utf-8')).get('movements') or [])} "
      f"movements still on file.")
