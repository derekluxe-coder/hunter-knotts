#!/usr/bin/env python
"""INDEPENDENT AUDIT re-computation of the 20260920 new-cousin placement report.

Written from the raw capture files only. Does NOT import or reuse
scratch/dna/placement_new_cousins.py. The only shared code is tools/dna_crosscheck.py,
which is the HOUSE's published module (the report says it imported it verbatim, so the
audit must use the same published definitions or it would be auditing a different rule).

Read-only. Writes nothing outside scratch/dna/_audit_out/.
"""
import json, os, re, sys, math, collections

ROOT = r"C:/users/derek/hunter-knotts"
G = os.path.join(ROOT, "dna", "gedmatch")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import dna_crosscheck as X  # house module only

OUT = []
def rep(label, mine, note=""):
    OUT.append((label, mine, note))
    print("%-58s | %s   %s" % (label, mine, note))

def L(p):
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)

NEW  = L(os.path.join(G, "NEW_vs_FTDNA_20260919.json"))
O2M  = L(os.path.join(G, "onetomany_20260919.json"))
POOL = O2M["data"]
SEGB = L(os.path.join(G, "segments_20260919.json"))
SEGS = SEGB["segments"]          # list of lists, header = SEGB['rows'][0]
TRI  = L(os.path.join(G, "TRIANGULATION_CLUSTERS.json"))
SIDE = L(os.path.join(G, "CLUSTERS_SIDETAGGED.json"))

print("=" * 110)
print("RAW INPUTS: NEW=%d  POOL=%d  SEGS=%d  TRI=%d  SIDETAG=%d" % (
    len(NEW), len(POOL), len(SEGS), len(TRI), len(SIDE)))
print("=" * 110)

# ---------------------------------------------------------------- 1 rows placed
rep("1 rows placed (len NEW_vs_FTDNA)", len(NEW))
rep("1b distinct kit_num in NEW", len({r["kit_num"] for r in NEW}))
pool_kits = {r["kit_num"] for r in POOL}
rep("1c NEW kits a strict subset of the 1900 pool",
    "%s (new=%d pool=%d, not-in-pool=%d)" % (
        {r["kit_num"] for r in NEW} < pool_kits, len({r['kit_num'] for r in NEW}),
        len(pool_kits), len({r["kit_num"] for r in NEW} - pool_kits)))

# ---------------------------------------------------------------- 2 cM range
cms = [float(r["shared_cm"]) for r in NEW]
pcms = [float(r["shared_cm"]) for r in POOL]
rep("2 NEW cM range", "%.1f - %.1f" % (min(cms), max(cms)))
rep("2b POOL(1900) cM range", "%.1f - %.1f" % (min(pcms), max(pcms)))
rep("2c rows below 7 cM anywhere in pool", sum(1 for c in pcms if c < 7.0))
rep("2d rows below 20 cM anywhere in pool", sum(1 for c in pcms if c < 20.0))

# ---------------------------------------------------------------- 3 X arithmetic
xrows_pool = [r for r in POOL if float(r.get("x_shared_cm") or 0) > 0]
xrows_new  = [r for r in NEW  if float(r.get("x_shared_cm") or 0) > 0]
rep("3 rows with x_shared_cm>0 in the 1900 pool", len(xrows_pool))
rep("3b of those, in NEW", len(xrows_new))
sig = {(r["shared_cm"], r["largest"], r["x_shared_cm"], r["gen"]) for r in xrows_pool}
rep("3c distinct (shared_cm,largest,x_shared_cm,gen) sigs", "%d -> %s" % (len(sig), sorted(sig)))
XKITS = {r["kit_num"] for r in xrows_new}
rep("3d distinct kit_num among X rows", len(XKITS))

# ---------------------------------------------------------------- 4 X segments
HDR = SEGB["rows"][0]
CI = {h: i for i, h in enumerate(HDR)}
def sfield(s, name): return s[CI[name]]
xsegs = [s for s in SEGS if str(sfield(s, "Chr")).strip().upper() == "X"]
rep("4 chrX segment rows in segments file", len(xsegs))
for s in xsegs:
    print("      chrX: kit=%s cM=%s SNPs=%s %s-%s  in_XKITS=%s in_pool=%s" % (
        "<kit redacted>", sfield(s, "cM"), sfield(s, "SNPs"),
        sfield(s, "B37 Start Posn"), sfield(s, "B37 End Posn"),
        sfield(s, "Kit") in XKITS, sfield(s, "Kit") in pool_kits))
xs_xk = [s for s in xsegs if sfield(s, "Kit") in XKITS]
rep("4b chrX segs belonging to an x_shared_cm>0 kit", len(xs_xk))
rep("4c their cM / SNPs / span", "; ".join("%s cM, %s SNPs, %s-%s" % (
    sfield(s, "cM"), sfield(s, "SNPs"), sfield(s, "B37 Start Posn"),
    sfield(s, "B37 End Posn")) for s in xs_xk))
other = [s for s in xsegs if sfield(s, "Kit") not in XKITS]
rep("4d other chrX segs (kit, cM, SNPs, in 1900 pool?)", "; ".join(
    "%s cM %s SNPs in_pool=%s" % (sfield(s, "cM"), sfield(s, "SNPs"),
                                  sfield(s, "Kit") in pool_kits) for s in other))

# ---------------------------------------------------------------- segment index
seg_by_kit = collections.defaultdict(list)
for s in SEGS:
    try:
        seg_by_kit[sfield(s, "Kit")].append(
            (str(sfield(s, "Chr")).strip(), int(float(sfield(s, "B37 Start Posn"))),
             int(float(sfield(s, "B37 End Posn"))), float(sfield(s, "cM"))))
    except (ValueError, TypeError):
        pass
rep("SEG distinct kits in segments file", len(seg_by_kit))
rep("SEG segment kits that are in the 1900 pool",
    len(set(seg_by_kit) & pool_kits))

# --------------------------------------------- 5 SUGGESTION-TIGHT overlap thresholds
xsegs_auto = []
for k in XKITS:
    for (c, a, b, cm) in seg_by_kit.get(k, []):
        if c.upper() != "X":
            xsegs_auto.append((c, a, b))
print("      X-certified kits' own AUTOSOMAL segments: %d" % len(xsegs_auto))

def tight_at(minbp):
    hits = set()
    for kit, segs in seg_by_kit.items():
        if kit in XKITS or kit not in {r["kit_num"] for r in NEW}:
            continue
        for (c, a, b, cm) in segs:
            if c.upper() == "X":
                continue
            for (c2, a2, b2) in xsegs_auto:
                if c2 == c and min(b, b2) - max(a, a2) >= minbp:
                    hits.add(kit); break
            if kit in hits: break
    return hits

t5  = tight_at(5_000_000)
t1  = tight_at(1)
t10 = tight_at(10_000_000)
newkits = {r["kit_num"] for r in NEW}
def rows_for(kits): return sum(1 for r in NEW if r["kit_num"] in kits)
rep("5 SUGGESTION-TIGHT rows @>=5Mb overlap", rows_for(t5), "(kits=%d)" % len(t5))
rep("5b TIGHT rows @>=1bp", rows_for(t1), "(kits=%d)" % len(t1))
rep("5c TIGHT rows @>=10Mb", rows_for(t10), "(kits=%d)" % len(t10))

# --------------------------------------------- 6 piles / X-anchored / SUGGESTION-PILE
pile_members = [{m["kit"] for m in c["members"]} for c in TRI]
x_piles = [i for i, ms in enumerate(pile_members) if ms & XKITS]
rep("6 piles containing an X-certified kit", len(x_piles), "indices=%s" % x_piles)
in_xpile = set().union(*[pile_members[i] for i in x_piles]) if x_piles else set()
in_xpile_new = (in_xpile & newkits) - XKITS
rep("6b NEW-pool kits in any X-anchored pile (excl X kits)", len(in_xpile_new))
rep("6b2 NEW-pool kits in any X-anchored pile (incl X kits)", len(in_xpile & newkits))
pile_only = in_xpile_new - t5
rep("6c SUGGESTION-PILE rows (X-pile minus TIGHT)", rows_for(pile_only), "(kits=%d)" % len(pile_only))

# --------------------------------------------- 7 father-side-candidate
tags = collections.Counter(c.get("tag") for c in SIDE)
print("      CLUSTERS_SIDETAGGED tag counts: %s" % dict(tags))
assert len(SIDE) == len(TRI)
fath_idx = [i for i, c in enumerate(SIDE) if "FATHER" in str(c.get("tag", "")).upper()]
moth_idx = [i for i, c in enumerate(SIDE) if "MOTHER" in str(c.get("tag", "")).upper()]
rep("7 piles tagged FATHER-side candidate", len(fath_idx))
rep("7b piles tagged MOTHER-side", len(moth_idx))
rep("7c MOTHER-tagged piles subset of X-anchored piles",
    "%s (mother=%s xanchored=%s)" % (set(moth_idx) <= set(x_piles), moth_idx, x_piles))
fath_kits = set().union(*[pile_members[i] for i in fath_idx]) if fath_idx else set()
fath_only = (fath_kits & newkits) - XKITS - t5 - pile_only
rep("7d father-side-candidate rows (only in father piles)", rows_for(fath_only),
    "(kits=%d)" % len(fath_only))

# --------------------------------------------- 8 unplaced
placed = XKITS | t5 | pile_only | fath_only
unplaced_rows = sum(1 for r in NEW if r["kit_num"] not in placed)
rep("8 unplaced rows", unplaced_rows)
rep("8b arithmetic 1771-2-67-286-44", len(NEW) - 2 - 67 - 286 - 44)

# --------------------------------------------- 9 contradiction rows
moth_kits_all = XKITS | t5 | pile_only
contra = {k for k in moth_kits_all if k in fath_kits}
rep("9 mother-side rows also in a FATHER-side pile", rows_for(contra), "(kits=%d)" % len(contra))

# --------------------------------------------- 10 pile 1 detail
for i in x_piles:
    if i not in moth_idx:
        c, st = TRI[i], SIDE[i]
        rep("10 X-anchored pile NOT tagged MOTHER",
            "cluster index %d: chr %s %d-%d span %.1f Mb members %d tag=%r" % (
                i, c["chr"], int(c["start"]), int(c["end"]),
                (c["end"] - c["start"]) / 1e6, len(c["members"]), st.get("tag")))

# --------------------------------------------- 11 strength bands
b100 = sum(1 for c in cms if c >= 100)
b50 = sum(1 for c in cms if 50 <= c < 100)
b20 = sum(1 for c in cms if 20 <= c < 50)
b7 = sum(1 for c in cms if 7 <= c < 20)
rep("11 strength bands >=100 | 50-99 | 20-49 | 7-19",
    "%d | %d | %d | %d" % (b100, b50, b20, b7))
rep("11b max S = strength(max cM)", "%.4f" % X.strength(max(cms)))

# --------------------------------------------- 12/13 surname join
classes, by_ahn, persons = X.build_chart_index()
rep("12 chart surname classes", len(classes))
allkeys = collections.Counter()
for cn, e in classes.items():
    for k in e["keys"]:
        allkeys[k] += 1
rep("12b total normalisation keys over classes", sum(len(e["keys"]) for e in classes.values()))
rep("12c keys owned by >1 class", [k for k, v in allkeys.items() if v > 1] or "none")

key2class = {}
for cn, e in classes.items():
    for k in e["keys"]:
        key2class[k] = cn

def tokens(name):
    s = re.sub(r"[\(\)\[\]]", " ", str(name or ""))
    return [t for t in re.split(r"[^A-Za-zÀ-ɏ'\-]+", s) if len(re.sub(r"[^A-Za-zÀ-ɏ]", "", t)) >= 3]

last_hits, amb_hits = collections.Counter(), collections.Counter()
n_last, n_amb, no_tok, one_tok, star = 0, 0, 0, 0, 0
james_amb = 0
for r in NEW:
    nm = r.get("name") or ""
    if nm.strip().startswith("*"):
        star += 1
    tk = tokens(nm)
    if not tk:
        no_tok += 1
    elif len(tk) == 1:
        one_tok += 1
    if not tk:
        continue
    lastc = None
    for k in X.keys_of(tk[-1]):
        if k in key2class:
            lastc = key2class[k]; break
    if lastc:
        n_last += 1; last_hits[lastc] += 1
    else:
        hit = None
        for t in tk[:-1]:
            for k in X.keys_of(t):
                if k in key2class:
                    hit = key2class[k]; break
            if hit: break
        if hit:
            n_amb += 1; amb_hits[hit] += 1
            if classes[hit]["display"].lower().startswith("james"):
                james_amb += 1
rep("13 last-token surname hits", n_last)
rep("13b top last-token classes",
    ", ".join("%s %d" % (classes[c]["display"], n) for c, n in last_hits.most_common(8)))
rep("14 AMBIGUOUS (non-final token only) hits", n_amb)
rep("14b of those, class James", james_amb)
rep("15 rows with no 3+-letter token", no_tok)
rep("15b rows with exactly one token", one_tok)
rep("15c rows whose name starts with '*'", star)

# --------------------------------------------- 16/17 rare branches
ycnt = sum(1 for r in NEW if str(r.get("Y_haplo") or "").strip())
mcnt = sum(1 for r in NEW if str(r.get("MT_haplo") or "").strip())
rep("16 rows publishing any Y", ycnt)
rep("16b rows publishing any mt", mcnt)
ym = [r for r in NEW if str(r.get("Y_haplo") or "").strip() == "R-M167"]
rep("16c Y == R-M167 rows", "%d: %s" % (len(ym), [r["shared_cm"] for r in ym]))
mt = [r for r in NEW if str(r.get("MT_haplo") or "").strip() in ("H13a1a1", "H13a1a1a")]
rep("16d mt in {H13a1a1,H13a1a1a}", "%d: %s" % (len(mt), [r["shared_cm"] for r in mt]))
rep("16d2 mt == H13a1a1a exactly",
    sum(1 for r in NEW if str(r.get("MT_haplo") or "").strip() == "H13a1a1a"))
rep("16d3 mt == H13a1a1 exactly",
    sum(1 for r in NEW if str(r.get("MT_haplo") or "").strip() == "H13a1a1"))
nz = [r for r in NEW if str(r.get("Y_haplo") or "").strip() == "R-Z209"]
rep("17 Y == R-Z209 rows", "%d: %s" % (len(nz), [r["shared_cm"] for r in nz]))
h13a1a = [r for r in NEW if str(r.get("MT_haplo") or "").strip() == "H13a1a"]
h13a1d = [r for r in NEW if str(r.get("MT_haplo") or "").strip() == "H13a1d"]
rep("17b mt == H13a1a", "%d: %s" % (len(h13a1a), [r["shared_cm"] for r in h13a1a]))
rep("17c mt == H13a1d", "%d: %s" % (len(h13a1d), [r["shared_cm"] for r in h13a1d]))
rep("17d near-branch total (Z209 + H13a1a + H13a1d)",
    len(nz) + len(h13a1a) + len(h13a1d))

# --------------------------------------------- 18 segments present
have = sum(1 for r in NEW if r["kit_num"] in seg_by_kit)
rep("18 rows with >=1 documented segment", have)
rep("18b rows with none", len(NEW) - have)

# --------------------------------------------- 19 trees
ged = sum(1 for r in NEW if str(r.get("id_ged") or "").strip())
wt = sum(1 for r in NEW if (r.get("WikiTreeID") or 0) != 0 or str(r.get("WikiTreeNameID") or "").strip())
either = sum(1 for r in NEW if str(r.get("id_ged") or "").strip()
             or (r.get("WikiTreeID") or 0) != 0 or str(r.get("WikiTreeNameID") or "").strip())
both = ged + wt - either
rep("19 tree GEDCOM", ged)
rep("19b tree WikiTree", wt)
rep("19c tree either", "%d (%.1f%%)" % (either, 100.0 * either / len(NEW)))
rep("19d rows with BOTH", both)

# --------------------------------------------- 21 record side
slots = X.empty_slots(by_ahn)
oc = X.open_conflicts()
rep("21 persons in record/persons.json", len(persons))
rep("21b ahn slots filled (distinct ahn)", len(by_ahn))
rep("21c empty slots", len(slots))
rep("21d open conflicts", len(oc))

# --------------------------------------------- 22 query ambiguity
q6 = collections.Counter((r["shared_cm"], r["largest"], r["overlap"], r["days"],
                          r["sex"], r.get("source")) for r in NEW)
amb6 = sum(n for q, n in q6.items() if n > 1)
q2 = collections.Counter((r["shared_cm"], r["largest"]) for r in NEW)
amb2 = sum(n for q, n in q2.items() if n > 1)
rep("22 rows sharing a 6-column query with another row", amb6)
rep("22b rows ambiguous under (shared_cm,largest) only", amb2)

# --------------------------------------------- 20 X inheritance path
xp = X.x_path(by_ahn)
rep("20 X-path empty slots", "%d: %s" % (len(xp["empty_slots_on_path"]), xp["empty_slots_on_path"]))
rep("20b ahn 48 on the X path", 48 in set(xp["on_chart"]) | set(xp["empty_slots_on_path"]))

json.dump([{"label": a, "mine": str(b), "note": c} for a, b, c in OUT],
          open(os.path.join(ROOT, "scratch", "dna", "_audit_out", "audit_recompute.json"), "w",
               encoding="utf-8"), indent=1)
print("\nwrote scratch/dna/_audit_out/audit_recompute.json")
