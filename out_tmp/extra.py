import os, sys, re, shutil
ROOT = r"C:\users\derek\hunter-knotts"
sys.path.insert(0, os.path.join(ROOT, "tools"))
os.chdir(ROOT)
import dna_crosscheck as D

def x02(b):
    return [c for c in b["conflicts"] if c["id"] == "X-DNA-02"][0]

# --- A. headline/gap are frozen constants while file_says is measured -------------
real = D.load_matches
def bump():
    rows, meta = real()
    t = sorted(rows, key=lambda r: -r["cM"])[0]
    t["cM"] = 512          # a refreshed capture / a new closer match
    return rows, meta
D.load_matches = bump
c = x02(D.build())
print("A. top row is now 512 cM in the data:")
print("   headline :", c["headline"])
print("   file_says:", c["file_says"][:70], "...")
print("   gap      :", c["gap"][:40], "...")
D.load_matches = real
print()

# --- B. NOT LOCATED message names a file it never opened -------------------------
mut = os.path.join(ROOT, "out_tmp", "record_mut2")
if os.path.isdir(mut):
    shutil.rmtree(mut)
shutil.copytree(os.path.join(ROOT, "record"), mut)
for fn in ("persons.json", "persons_joined.json"):
    p = os.path.join(mut, fn)
    t = open(p, encoding="utf-8").read().replace("400 cM ", "400 CM ")
    open(p, "w", encoding="utf-8").write(t)
os.remove(os.path.join(mut, "prose.json"))
D.REC = mut
c = x02(D.build())
print("B. prose.json deleted, note reworded in the other two:")
print("   where:", re.sub(r"(?i)barrett", "<SURNAME>", c["record_says"]["where"]))
print("   (prose.json exists?", os.path.exists(os.path.join(mut, "prose.json")), ")")
