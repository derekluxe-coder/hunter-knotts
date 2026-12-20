import sys, re, os, json
sys.path.insert(0,'tools')
import dna_crosscheck_gedmatch as G
u = G.pool_identifier_universe()
bad = 0
for p in ("dna/gedmatch/CROSSCHECK_GEDMATCH_20260920.md",
          "dna/gedmatch/CROSSCHECK_GEDMATCH_20260920.json"):
    s = open(p, encoding="utf-8").read()
    hits = []
    for m in re.finditer(r"[A-Za-z0-9][A-Za-z0-9_.\-]*\.(?:json|csv|md|txt|png|py|ckpt)\b", s):
        if G.filename_leaks(os.path.basename(m.group(0))):
            hits.append("filename")
    for v in u["id_values_gated"]:
        if re.search(r"(?<![0-9A-Za-z])" + re.escape(v) + r"(?![0-9A-Za-z])", s):
            hits.append("id-value")
    # email shapes
    if re.search(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", s):
        hits.append("email")
    if re.search(r"\b[A-Z]{1,2}\d{6,7}\b", s):
        hits.append("gedmatch-kit")
    print("%-58s leaks=%s" % (os.path.basename(p), sorted(set(hits)) or "NONE"))
    bad += len(hits)
print("TOTAL LEAKS IN DELIVERED ARTIFACTS:", bad)
