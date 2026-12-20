import sys, os, json
sys.path.insert(0, r"C:\users\derek\hunter-knotts\tools")
import dna_crosscheck as D

orig = D.load_matches

def patched():
    rows, meta = orig()
    top = sorted(rows, key=lambda r: -r["cM"])
    print("REAL top cM:", top[0]["cM"], " second:", top[1]["cM"])
    top[0]["cM"] = 512          # a refreshed capture with a stronger row
    return rows, meta

D.load_matches = patched
out = D.build()
c = [x for x in out["conflicts"] if x["id"] == "X-DNA-02"][0]
print()
print("HEADLINE :", c["headline"])
print()
print("FILE_SAYS:", c["file_says"])
print()
print("GAP      :", c["gap"][:120])
