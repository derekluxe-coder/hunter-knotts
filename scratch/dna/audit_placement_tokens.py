#!/usr/bin/env python
"""Audit sub-probe: why my surname-join count differs from the report's, and what the
honest (shared_cm,largest) ambiguity number is."""
import json, os, re, sys, collections
ROOT = r"C:/users/derek/hunter-knotts"
sys.path.insert(0, os.path.join(ROOT, "tools"))
import dna_crosscheck as X

NEW = json.load(open(os.path.join(ROOT, "dna/gedmatch/NEW_vs_FTDNA_20260919.json"), encoding="utf-8"))
classes, by_ahn, persons = X.build_chart_index()
key2class = {k: c for c, e in classes.items() for k in e["keys"]}

# --- their rule, transcribed from placement_new_cousins.py:231-237 -------------------
def tok_theirs(n):
    n = re.sub(r"\(.*?\)", " ", str(n or ""))
    return [t for t in re.split(r"[^A-Za-z\u00C0-\u024F]+", n) if len(t) >= 3]

# --- my rule: apostrophes/hyphens kept INSIDE a token ---------------------------------
def tok_mine(n):
    s = re.sub(r"[\(\)\[\]]", " ", str(n or ""))
    return [t for t in re.split(r"[^A-Za-zÀ-ɏ'\-]+", s)
            if len(re.sub(r"[^A-Za-zÀ-ɏ]", "", t)) >= 3]

def join(tokfn):
    nlast, namb = 0, 0
    lastc, ambc = collections.Counter(), collections.Counter()
    rows_last, rows_amb = [], []
    notok, onetok = 0, 0
    for i, r in enumerate(NEW):
        tk = tokfn(r.get("name"))
        if not tk:
            notok += 1
        elif len(tk) == 1:
            onetok += 1
        if not tk:
            continue
        hits_last = [key2class[k] for k in X.keys_of(tk[-1]) if k in key2class]
        hits_any = []
        for t in tk:
            for k in X.keys_of(t):
                if k in key2class and key2class[k] not in hits_any:
                    hits_any.append(key2class[k])
        if hits_last:
            nlast += 1; rows_last.append(i)
            for c in set(hits_last): lastc[classes[c]["display"]] += 1
        elif hits_any:
            namb += 1; rows_amb.append(i)
            for c in hits_any: ambc[classes[c]["display"]] += 1
    return dict(nlast=nlast, namb=namb, lastc=lastc, ambc=ambc,
                rows_last=rows_last, rows_amb=rows_amb, notok=notok, onetok=onetok)

T = join(tok_theirs); M = join(tok_mine)
print("THEIR RULE (split on apostrophe/hyphen too): last=%d amb=%d notok=%d onetok=%d"
      % (T["nlast"], T["namb"], T["notok"], T["onetok"]))
print("   classes:", dict(T["lastc"].most_common(10)))
print("MY RULE    (apostrophe/hyphen kept inside): last=%d amb=%d notok=%d onetok=%d"
      % (M["nlast"], M["namb"], M["notok"], M["onetok"]))
print("   classes:", dict(M["lastc"].most_common(10)))

diff = sorted(set(T["rows_last"]) ^ set(M["rows_last"]))
print("\nrows where the two rules disagree on a LAST-TOKEN hit: %d -> %s" % (len(diff), diff))
for i in diff:
    nm = NEW[i].get("name") or ""
    shape = re.sub(r"[A-Za-zÀ-ɏ]", "x", nm)
    print("   row %4d shape=%r theirs=%s mine=%s  cM=%s"
          % (i, shape, tok_theirs(nm)[-1:] and "HIT" if any(
                k in key2class for k in X.keys_of(tok_theirs(nm)[-1])) else "miss",
             "HIT" if (tok_mine(nm) and any(k in key2class for k in X.keys_of(tok_mine(nm)[-1])))
             else "miss", NEW[i]["shared_cm"]))

diffa = sorted(set(T["rows_amb"]) ^ set(M["rows_amb"]))
print("\nrows where the two rules disagree on AMBIGUOUS: %d -> %s" % (len(diffa), diffa))

# --- (shared_cm,largest) ambiguity, every plausible definition --------------------------
print("\n(shared_cm, largest) ambiguity, all definitions:")
c2 = collections.Counter((r["shared_cm"], r["largest"]) for r in NEW)
print("  rows in a group of size>1  :", sum(n for n in c2.values() if n > 1))
print("  len - distinct tuples      :", len(NEW) - len(c2))
print("  distinct tuples            :", len(c2))
print("  groups of size > 1         :", sum(1 for n in c2.values() if n > 1))
c2p = collections.Counter((r["shared_cm"], r["largest"]) for r in
                          json.load(open(os.path.join(ROOT, "dna/gedmatch/onetomany_20260919.json"),
                                         encoding="utf-8"))["data"])
print("  same over the 1900 pool    : rows-in-dup-group=%d  len-distinct=%d"
      % (sum(n for n in c2p.values() if n > 1), 1900 - len(c2p)))
# does 1010 fall out of any nearby definition?
for name, keyf in (("(shared_cm,largest,sex)", lambda r: (r["shared_cm"], r["largest"], r["sex"])),
                   ("(shared_cm,)", lambda r: (r["shared_cm"],)),
                   ("(largest,)", lambda r: (r["largest"],))):
    c = collections.Counter(keyf(r) for r in NEW)
    print("  %-26s rows-in-dup-group=%d len-distinct=%d"
          % (name, sum(n for n in c.values() if n > 1), len(NEW) - len(c)))
