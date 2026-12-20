import os, sys, re, json
ROOT = r"C:\users\derek\hunter-knotts"
sys.path.insert(0, os.path.join(ROOT, "tools"))
os.chdir(ROOT)
import dna_crosscheck as D

real = D.load_matches

def patched():
    rows, meta = real()
    top = sorted(rows, key=lambda r: -r["cM"])[0]
    # FTDNA rows routinely publish no lastName; make the strongest row one of those.
    top["_lastname_keys"] = set()
    top["_lastname_raw"] = ""
    return rows, meta

D.load_matches = patched
b = D.build()
c = [x for x in b["conflicts"] if x["id"] == "X-DNA-02"][0]
print("rows whose lastName is blank in the REAL file:",
      sum(1 for r in real()[0] if not r["_lastname_raw"].strip()), "of", len(real()[0]))
print()
print("where    :", re.sub(r"(?i)barrett", "<SURNAME>", c["record_says"]["where"]))
print("file_says:", re.sub(r"(?i)barrett", "<SURNAME>", c["file_says"]))
