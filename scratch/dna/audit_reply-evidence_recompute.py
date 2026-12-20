#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Independent re-derivation of the reply-evidence headline numbers.
Written from scratch by the auditor. Does NOT import or reuse tools/dna_reply_log.py.
Prints NO kit numbers, emails, eKit tokens or personal names.
"""
import io, json, os, re, hashlib
from collections import Counter

ROOT = r"C:\users\derek\hunter-knotts"
def J(p):
    with io.open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return json.load(f)

O = J("dna/gedmatch/onetomany_20260919.json")
ROWS = O["data"]
TC = J("scratch/night_ahn331/target_contacts.json")
TRK = J("scratch/dna/REPLY_TRACKER.json")

print("=== A5 pull size / capture time ===")
print("  len(data)      =", len(ROWS))
print("  rows field     =", O.get("rows"))
print("  captured_utc   =", O.get("captured_utc"))

def nz(v):
    return v is not None and str(v).strip() != ""

print("\n=== A6 rows carrying a Y / an mt haplogroup ===")
ny = sum(1 for r in ROWS if nz(r.get("Y_haplo")))
nm = sum(1 for r in ROWS if nz(r.get("MT_haplo")))
print("  non-empty Y_haplo  =", ny)
print("  non-empty MT_haplo =", nm)
# sanity: what do "empty" values look like
print("  distinct falsy Y values:", Counter(repr(r.get("Y_haplo")) for r in ROWS if not nz(r.get("Y_haplo"))).most_common(5))
print("  distinct falsy MT values:", Counter(repr(r.get("MT_haplo")) for r in ROWS if not nz(r.get("MT_haplo"))).most_common(5))

# map kit -> tag privately, in memory only
KIT2TAG = {t["kit"]: t["tag"] for t in TC}
TAGKITS = set(KIT2TAG)

def tag_of(r):
    return KIT2TAG.get(r.get("kit_num"))

print("\n=== A7 Y_haplo == 'R-M167' ===")
m167 = [r for r in ROWS if (r.get("Y_haplo") or "").strip() == "R-M167"]
print("  count =", len(m167))
for r in m167:
    print("    tag=%-20s shared_cm=%s largest=%s id_family=%r" %
          (tag_of(r), r.get("shared_cm"), r.get("largest"), r.get("id_family")))

print("\n=== A8 Y_haplo == 'R-Z209' ===")
z209 = [r for r in ROWS if (r.get("Y_haplo") or "").strip() == "R-Z209"]
print("  count =", len(z209))
for r in z209:
    print("    tag=%-20s shared_cm=%s largest=%s id_family=%r" %
          (tag_of(r), r.get("shared_cm"), r.get("largest"), r.get("id_family")))

print("\n=== A9 MT_haplo H13a1a1a / H13a1a1 ===")
c = Counter((r.get("MT_haplo") or "").strip() for r in ROWS)
print("  H13a1a1a =", c.get("H13a1a1a", 0))
print("  H13a1a1  =", c.get("H13a1a1", 0))
print("  any MT starting H13:", sorted((k, v) for k, v in c.items() if k.startswith("H13")))

print("\n=== A10 H13a1a1a carriers NOT among the 8 letters ===")
h = [r for r in ROWS if (r.get("MT_haplo") or "").strip() == "H13a1a1a"]
print("  total H13a1a1a =", len(h), " of which letter targets =", sum(1 for r in h if tag_of(r)))
for r in h:
    if not tag_of(r):
        print("    NON-TARGET: shared_cm=%s largest=%s sex=%s source=%r kit_type=%r id_family=%r id_ged=%r" %
              (r.get("shared_cm"), r.get("largest"), r.get("sex"), r.get("source"),
               r.get("kit_type"), r.get("id_family"), r.get("id_ged")))

print("\n=== A11 DF27-family Y rows NOT among the 8 letters ===")
PAT = re.compile(r"M167|SRY2627|Z209|Z198|Z195|DF27", re.I)
df = [r for r in ROWS if PAT.search(r.get("Y_haplo") or "")]
print("  total DF27-family rows =", len(df),
      " haplos:", Counter((r.get("Y_haplo") or "").strip() for r in df).most_common())
for r in df:
    if not tag_of(r):
        print("    NON-TARGET: Y=%s shared_cm=%s largest=%s id_family=%r id_ged=%r sex=%s" %
              (r.get("Y_haplo"), r.get("shared_cm"), r.get("largest"),
               r.get("id_family"), r.get("id_ged"), r.get("sex")))

print("\n=== A12 letter targets with a GEDCOM attached (id_family non-zero) ===")
bykit = {}
for r in ROWS:
    bykit.setdefault(r.get("kit_num"), []).append(r)
n_ged = 0
for t in TC:
    rs = bykit.get(t["kit"], [])
    if not rs:
        print("    tag=%-20s NOT FOUND in pull" % t["tag"]); continue
    r = rs[0]
    fam = r.get("id_family")
    has = bool(fam) and str(fam) not in ("0", "", "None")
    n_ged += 1 if has else 0
    print("    tag=%-20s id_family=%r id_ged=%r -> gedcom=%s  (contacts.gedcom=%r)" %
          (t["tag"], fam, r.get("id_ged"), has, t.get("gedcom")))
print("  targets with GEDCOM =", n_ged, "of", len(TC))

print("\n=== A13 chromosome-8 overlap between two mother-line recipients ===")
S = J("dna/gedmatch/segments_20260919.json")
segs = S["segments"]
print("  segments file captured_utc =", S.get("captured_utc"), " len(segments)=", len(segs), " rows=", S.get("rows"))
print("  segment row keys:", list(segs[0].keys()))
def segtag(s):
    for k in ("kit_num", "kit", "matchkit", "kit2", "Kit"):
        if k in s and s[k] in KIT2TAG:
            return KIT2TAG[s[k]]
    return None
present = Counter()
for s in segs:
    t = segtag(s)
    if t:
        present[t] += 1
print("  letter targets present in segment file:", dict(present))
chr8 = {}
for s in segs:
    t = segtag(s)
    if not t:
        continue
    ch = str(s.get("chr") or s.get("chromosome") or s.get("Chr"))
    if ch == "8":
        chr8.setdefault(t, []).append(s)
for t, ss in sorted(chr8.items()):
    for s in ss:
        print("    %-20s chr8 %s-%s cM=%s snps=%s" %
              (t, s.get("start") or s.get("b37_start"), s.get("end") or s.get("b37_end"),
               s.get("cm") or s.get("cM"), s.get("snps") or s.get("SNPs")))
def iv(s):
    return int(s.get("start") or s.get("b37_start")), int(s.get("end") or s.get("b37_end"))
tags = sorted(chr8)
for i in range(len(tags)):
    for j in range(i + 1, len(tags)):
        for a in chr8[tags[i]]:
            for b in chr8[tags[j]]:
                a0, a1 = iv(a); b0, b1 = iv(b)
                lo, hi = max(a0, b0), min(a1, b1)
                if hi > lo:
                    print("    OVERLAP %s x %s : %d-%d = %.4f Mb" %
                          (tags[i], tags[j], lo, hi, (hi - lo) / 1e6))

print("\n=== A14 queue_ledger open slots ===")
try:
    Q = J("record/queue_ledger.json")
    ks = list(Q.keys()) if isinstance(Q, dict) else "LIST"
    print("  keys:", ks)
    for k, v in (Q.items() if isinstance(Q, dict) else []):
        if isinstance(v, list):
            print("   list %s len=%d" % (k, len(v)))
        elif isinstance(v, dict):
            print("   dict %s keys=%s" % (k, list(v.keys())[:12]))
        else:
            print("   %s = %r" % (k, str(v)[:80]))
except Exception as e:
    print("  ERROR:", e)

print("\n=== A2 seeded / sent / replies in the tracker ===")
T = TRK["targets"]
print("  targets seeded =", len(T))
print("  date_sent non-null =", sum(1 for t in T if t.get("date_sent")))
print("  date_replied non-null =", sum(1 for t in T if t.get("date_replied")))
print("  reply_verbatim non-null =", sum(1 for t in T if t.get("reply_verbatim")))
print("  statuses:", Counter(t.get("status", "(no status key)") for t in T).most_common())
print("  tags:", [t["tag"] for t in T])

print("\n=== A15 privacy sweep of the three artifacts ===")
ARTS = ["tools/dna_reply_log.py", "scratch/dna/REPLY_TRACKER.json", "scratch/dna/REPLY_PROTOCOL.md"]
KITRE = re.compile(r"\b[A-Z]{1,2}[0-9]{6,}\b")
EMAILRE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
EKITRE = re.compile(r"_ekit=|ekit", re.I)
B64RE = re.compile(r"\b[A-Za-z0-9+/]{16,}={1,2}\b")
PROFRE = re.compile(r"profileUrl", re.I)
live_kits = set(t["kit"] for t in TC)
live_emails = set()
for t in TC:
    if t.get("email"):
        live_emails.add(t["email"])
    raw = t.get("raw") or ""
    for m in EMAILRE.finditer(raw):
        live_emails.add(m.group(0))
    for m in KITRE.finditer(raw):
        live_kits.add(m.group(0))
print("  live kit strings known: %d ; live email strings known: %d" % (len(live_kits), len(live_emails)))
for a in ARTS:
    txt = io.open(os.path.join(ROOT, a), encoding="utf-8", errors="replace").read()
    em = EMAILRE.findall(txt)
    kt = KITRE.findall(txt)
    ek = EKITRE.findall(txt)
    b6 = B64RE.findall(txt)
    pf = PROFRE.findall(txt)
    hits_kit = sorted(k for k in live_kits if k in txt)
    hits_em = sorted(e for e in live_emails if e in txt)
    print("  %-34s bytes=%6d  at_char=%d  email_re=%d%s  kitshape_re=%d%s  ekit=%d  b64=%d  profileUrl=%d"
          % (a, len(txt.encode("utf-8")), txt.count("@"),
             len(em), (" " + repr(em[:4]) if em else ""),
             len(kt), (" " + repr(kt[:6]) if kt else ""),
             len(ek), len(b6), len(pf)))
    print("       LIVE-kit membership hits: %s | LIVE-email membership hits: %s"
          % (("NONE" if not hits_kit else "LEAK x%d" % len(hits_kit)),
             ("NONE" if not hits_em else "LEAK x%d" % len(hits_em))))

print("\n=== sha256 of artifacts (for the refusal test) ===")
for a in ARTS:
    h = hashlib.sha256(io.open(os.path.join(ROOT, a), "rb").read()).hexdigest()
    print("  %-34s %s" % (a, h[:16]))
