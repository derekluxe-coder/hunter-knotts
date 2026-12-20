"""Break-test the graded-conclusion close path.

Exercises queue_ledger._id_exists("conclusion", ...) directly, so the real
ledger is never mutated. Writes a throwaway record/conclusions.json and removes
it afterwards (the file is new and untracked at this point).
"""
import importlib.util
import json
import os

CONC = "record/conclusions.json"
pre_existed = os.path.exists(CONC)
backup = open(CONC, encoding="utf-8").read() if pre_existed else None

spec = importlib.util.spec_from_file_location(
    "ql", os.path.join("tools", "queue_ledger.py"))
ql = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ql)

src = json.load(open("record/sources.json", encoding="utf-8"))
real_docs = [s["image"] for s in src if isinstance(s, dict) and s.get("image")][:2]

GOOD = {
    "conclusion_id": "GC900", "date": "2026-09-17", "slot": 999,
    "ahn": 999, "relationship": "TEST - father of a test slot",
    "proposes": "a test", "grade": "PROBABLE",
    "documents": real_docs,
    "argument": ("TEST ARGUMENT. " * 40),
    "alternatives_excluded": [
        {"candidate": "someone else", "why": "wrong generation",
         "evidence": "a census age"}],
    "overturned_by": "any document naming a different father",
}

cases = [
    ("a well-formed conclusion is ACCEPTED", GOOD, True),
    ("fewer than two documents is REFUSED",
     dict(GOOD, documents=real_docs[:1]), False),
    ("an unregistered document is REFUSED",
     dict(GOOD, documents=real_docs[:1] + ["media/does_not_exist.jpg"]), False),
    ("a thin argument is REFUSED", dict(GOOD, argument="short"), False),
    ("no excluded alternative is REFUSED",
     dict(GOOD, alternatives_excluded=[]), False),
    ("grade CONFIRMED is REFUSED", dict(GOOD, grade="CONFIRMED"), False),
    ("a withdrawn conclusion is REFUSED",
     dict(GOOD, withdrawn={"why": "test"}), False),
]

fails = 0
try:
    for label, row, expect_ok in cases:
        json.dump([row], open(CONC, "w", encoding="utf-8"))
        ok, err = ql._id_exists("conclusion", "GC900")
        good = (ok == expect_ok)
        if not good:
            fails += 1
        note = f"  -> {str(err)[:66]}" if err else ""
        print(f"  {'PASS' if good else 'FAIL'} | {label}{note}")

    # and an id that simply is not there
    json.dump([], open(CONC, "w", encoding="utf-8"))
    ok, err = ql._id_exists("conclusion", "GC900")
    good = (ok is False)
    fails += 0 if good else 1
    print(f"  {'PASS' if good else 'FAIL'} | a missing id is REFUSED")
finally:
    if pre_existed:
        open(CONC, "w", encoding="utf-8").write(backup)
    elif os.path.exists(CONC):
        os.remove(CONC)
    print(f"  cleanup: conclusions.json restored/removed "
          f"(pre-existed={pre_existed}, exists now={os.path.exists(CONC)})")

print("ALL PASS" if not fails else f"{fails} FAILURE(S)")
