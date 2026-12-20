import os, re, sys, json, shutil
ROOT = r"C:\users\derek\hunter-knotts"
sys.path.insert(0, os.path.join(ROOT, "tools"))
os.chdir(ROOT)
import dna_crosscheck as D

def x02(blob):
    for c in blob["conflicts"]:
        if c["id"] == "X-DNA-02":
            return c
    return None

def mask(s):
    return re.sub(r"(?i)barrett", "<SURNAME>", s)

# ---------- baseline, real record/ ----------
base = D.build()
c = x02(base)
print("=== BASELINE (unmodified record/) ===")
print("where   :", mask(c["record_says"]["where"]))
print("file_says:", mask(c["file_says"]))
print()

# ---------- mutated: note written as '400 CM' ----------
mut = os.path.join(ROOT, "out_tmp", "record_mut")
if os.path.isdir(mut):
    shutil.rmtree(mut)
shutil.copytree(os.path.join(ROOT, "record"), mut)
n = 0
for fn in ("persons.json", "persons_joined.json", "prose.json"):
    p = os.path.join(mut, fn)
    t = open(p, encoding="utf-8").read()
    t2 = t.replace("400 cM ", "400 CM ")
    n += (t != t2)
    open(p, "w", encoding="utf-8").write(t2)
print("files mutated (cM -> CM):", n)
D.REC = mut
m = D.build()
c = x02(m)
print("=== MUTATED (same note, 'CM' instead of 'cM') ===")
print("headline:", c["headline"])
print("verbatim:", mask(c["record_says"]["verbatim"]))
print("where   :", mask(c["record_says"]["where"]))
print("file_says:", mask(c["file_says"]))
print("gap     :", c["gap"][:120])
