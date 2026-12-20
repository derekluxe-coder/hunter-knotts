import sys
sys.path.insert(0, r"C:\users\derek\hunter-knotts\tools")
import dna_crosscheck as D
orig = D.load_matches
def patched():
    rows, meta = orig()
    top = sorted(rows, key=lambda r: -r["cM"])
    top[0]["cM"] = 512
    return rows, meta
D.load_matches = patched
out = D.build()
for L in out["leads"]:
    if L.get("id") == "autosomal_close_enough_to_place" or "autosomal_close" in str(L.get("id","")):
        print("LEAD cM field :", L.get("cM"), L.get("strength"))
        print("LEAD datum    :", str(L.get("datum"))[:180])
        break
else:
    print(list(out["leads"][0].keys()))
    for L in out["leads"][:3]:
        print(L.get("id"), "|", str(L.get("datum"))[:150])
