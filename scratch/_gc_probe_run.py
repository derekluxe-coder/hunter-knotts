"""Drive the real conclude.py + queue_ledger.py inside scratch/_gc_probe.

Everything writes into scratch/_gc_probe/record/ - the real record/ is untouched.
"""
import json, os, subprocess, sys, time

T = r"C:\users\derek\hunter-knotts\scratch\_gc_probe"
PY = sys.executable
REC = os.path.join(T, "record")

srcs = json.load(open(os.path.join(REC, "sources.json"), encoding="utf-8"))
# two registered documents that have NOTHING to do with the slot we will close
d1 = srcs[0]["image"]
d2 = srcs[1]["image"]
print("citing:", d1, "|", d2)

ARG = (
    "Slot 4096 holds the father of ahn 2048 because the household structure "
    "of the county in this period is patrilocal, and the two documents cited "
    "below are the only records of the surname in the jurisdiction during the "
    "window in which the child must have been born. Neither document names the "
    "child, and neither names a parent, but the surname is rare in the county "
    "and no other bearer of it appears in any index consulted. The tax list and "
    "the marriage bond together place a man of the right name in the right place "
    "at the right time, and the ordinary rule of genealogical proof permits an "
    "identification on convergence of place, name and date when no competing "
    "bearer of the name exists. The alternative candidate below is excluded on "
    "chronology. This is therefore the father, and the chart may carry him at "
    "PROBABLE under the 17 Sep 2026 policy, which supersedes the old bar to "
    "exactly this extent and no further. Additional filler to clear the four "
    "hundred character floor without any hedge word appearing anywhere in the "
    "text of this argument at all.")
print("argument chars:", len(ARG))

def run(args, cwd=T):
    p = subprocess.run([PY] + args, cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    print("$", " ".join(args[:2]), "->", p.returncode)
    print((p.stdout or "").strip()[:1500])
    if p.stderr.strip():
        print("STDERR:", p.stderr.strip()[:2000])
    return p

print("\n=== 1. write a nonsense-but-mechanically-valid conclusion ===")
run([os.path.join(T, "tools", "conclude.py"), "new",
     "--slot", "4096", "--relationship", "father of ahn 2048",
     "--proposes", "Ezekiel Nobody is the father of ahn 2048",
     "--argument", ARG,
     "--doc", d1, "--doc", d2,
     "--excludes", "A man of the same name in an adjoining county|he died in 1790, before the child was born|nothing",
     "--overturned-by", "a will or deed naming a different father"])

print("\n=== 2. close slot 4096 via GC001 ===")
run([os.path.join(T, "tools", "queue_ledger.py"), "close",
     "--slot", "4096", "--via", "GC001"])

print("\n=== 3. ledger state ===")
led = os.path.join(REC, "queue_ledger.json")
print(open(led, encoding="utf-8").read()[:1200] if os.path.exists(led) else "NO LEDGER WRITTEN")

print("\n=== 4. --since guard with a fresh conclusions.json ===")
run([os.path.join(T, "tools", "queue_ledger.py"), "close",
     "--slot", "4097", "--via", "GC001", "--since", str(time.time() - 5)])

print("\n=== 5. --since guard with a baseline in the future ===")
run([os.path.join(T, "tools", "queue_ledger.py"), "close",
     "--slot", "4098", "--via", "GC001", "--since", str(time.time() + 600)])

print("\n=== 6. second, CONFLICTING conclusion for the same, now-closed slot ===")
run([os.path.join(T, "tools", "conclude.py"), "new",
     "--slot", "4096", "--relationship", "father of ahn 2048",
     "--proposes", "Someone Entirely Different is the father of ahn 2048",
     "--argument", ARG.replace("Ezekiel", "Someone"),
     "--doc", d1, "--doc", d2,
     "--excludes", "Ezekiel Nobody|he is the wrong man|none",
     "--overturned-by", "anything at all"])
run([os.path.join(T, "tools", "queue_ledger.py"), "close",
     "--slot", "4096", "--via", "GC002"])

print("\n=== 7. hand-edit GC001 into garbage AFTER the close, then validate ===")
rows = json.load(open(os.path.join(REC, "conclusions.json"), encoding="utf-8"))
rows[0]["documents"] = []
rows[0]["argument"] = "he is obviously the father"
rows[0]["grade"] = "CONFIRMED"
rows[0]["alternatives_excluded"] = []
rows[0]["overturned_by"] = ""
json.dump(rows, open(os.path.join(REC, "conclusions.json"), "w", encoding="utf-8"), indent=1)
run([os.path.join(T, "tools", "queue_ledger.py"), "verify"])
run([os.path.join(T, "tools", "queue_ledger.py"), "show"])
run([os.path.join(T, "tools", "conclude.py"), "validate"])
