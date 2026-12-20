#!/usr/bin/env python
"""INDEPENDENT privacy audit, fast set-intersection form.

Tokenises the finished artifact text ONCE, then intersects that token set with the
universe of personal values from the four GEDmatch captures. Independent of both the
writer's gate() and the writer's own verifier.
"""
import json, os, re, collections

ROOT = r"C:/users/derek/hunter-knotts"
G = os.path.join(ROOT, "dna", "gedmatch")
ART = ["NEW_COUSIN_PLACEMENT_20260920.json", "NEW_COUSIN_PLACEMENT_20260920.md"]

def L(n): return json.load(open(os.path.join(G, n), encoding="utf-8"))
NEW, POOL = L("NEW_vs_FTDNA_20260919.json"), L("onetomany_20260919.json")["data"]
SEGB, TRI = L("segments_20260919.json"), L("TRIANGULATION_CLUSTERS.json")

kits, emails, names, wt, ged = set(), set(), set(), set(), set()
for r in NEW + POOL:
    for f in ("kit_num", "kit_num_ext"):
        if str(r.get(f) or "").strip(): kits.add(str(r[f]).strip())
    if str(r.get("email") or "").strip(): emails.add(str(r["email"]).strip())
    if str(r.get("name") or "").strip(): names.add(str(r["name"]).strip())
    if str(r.get("WikiTreeNameID") or "").strip(): wt.add(str(r["WikiTreeNameID"]).strip())
    if str(r.get("id_ged") or "").strip(): ged.add(str(r["id_ged"]).strip())
ci = {h: i for i, h in enumerate(SEGB["rows"][0])}
for s in SEGB["segments"]:
    kits.add(str(s[ci["Kit"]]).strip()); names.add(str(s[ci["Name"]]).strip())
    if str(s[ci["Email"]]).strip(): emails.add(str(s[ci["Email"]]).strip())
for c in TRI:
    for m in c["members"]:
        kits.add(str(m.get("kit") or "").strip()); names.add(str(m.get("name") or "").strip())
for S in (kits, emails, names, wt, ged): S.discard("")

universe = kits | emails | names | wt | ged
print("PERSONAL-VALUE UNIVERSE (my own count, independent of theirs)")
print("  kit_num/kit_num_ext : %d" % len(kits))
print("  emails (masked)     : %d" % len(emails))
print("  display names       : %d" % len(names))
print("  WikiTreeNameID      : %d" % len(wt))
print("  id_ged              : %d" % len(ged))
print("  TOTAL distinct      : %d" % len(universe))

name_tokens = {t for n in names for t in re.findall(r"[A-Za-z\u00C0-\u024F]{3,}", n)}
print("  + 3+-letter name tokens: %d   (universe + tokens = %d)"
      % (len(name_tokens), len(universe | name_tokens)))

rec_tokens = set()
for fn in ("persons.json", "prose.json", "events.json", "conflicts.json",
           "sources.json", "negatives.json"):
    p = os.path.join(ROOT, "record", fn)
    if os.path.exists(p):
        rec_tokens |= {t.lower() for t in
                       re.findall(r"[A-Za-z\u00C0-\u024F]{3,}", open(p, encoding="utf-8").read())}
print("  record's own vocabulary (legitimately publishable): %d tokens" % len(rec_tokens))

TOKRX = re.compile(r"[A-Za-z\u00C0-\u024F0-9_.*@+\-']+")
for a in ART:
    path = os.path.join(G, a)
    txt = open(path, encoding="utf-8").read()
    toks = set(TOKRX.findall(txt))
    lowtoks = {t.lower() for t in toks}
    print("\n=== %s  (%d bytes, %d distinct tokens) ===" % (a, len(txt), len(toks)))

    # 1. whole personal values appearing as a standalone token
    hit_full = sorted({v for v in universe if v.lower() in lowtoks})
    print("  [A] whole personal VALUES present as a token : %d" % len(hit_full))
    for v in hit_full[:20]:
        print("      %r" % v)

    # 2. whole personal values appearing as a SUBSTRING anywhere (catches embedded kits)
    low = txt.lower()
    hit_sub = sorted({v for v in universe if len(v) >= 5 and v.lower() in low})
    print("  [B] personal values present as a SUBSTRING (len>=5): %d" % len(hit_sub))
    for v in hit_sub[:20]:
        i = low.find(v.lower())
        print("      %-28r ctx: ...%s..." % (v, txt[max(0, i-40):i+len(v)+40].replace("\n", " ")))

    # 3. name tokens not in the record's own vocabulary
    hit_tok = sorted({t for t in name_tokens
                      if t.lower() in lowtoks and t.lower() not in rec_tokens})
    print("  [C] display-name TOKENS present and NOT in record vocabulary: %d" % len(hit_tok))
    for t in hit_tok:
        m = re.search(r".{0,50}\b" + re.escape(t) + r"\b.{0,50}", txt, re.I)
        print("      %-18s ctx: ...%s..." % (t, m.group(0).replace("\n", " ") if m else "?"))

    # 4. structural regexes
    print("  [D] regex sweep:")
    for label, rx in (("kit-shaped [A-Z]{1,2}\\d{6,7}", r"\b[A-Z]{1,2}\d{6,7}\b"),
                      ("any run of 6+ digits",          r"(?<!\d)\d{6,}(?!\d)"),
                      ("email",                          r"[\w.%+\-*]+@[\w.\-]+\.\w+"),
                      ("masked email fragment",          r"\*{2,}@"),
                      ("wikitree-id shaped",             r"\b[A-Z][a-z]+\-\d{2,6}\b"),
                      ("http url",                       r"https?://\S+"),
                      ("'ekit'",                         r"(?i)ekit"),
                      ("'profileUrl'",                   r"(?i)profileurl")):
        h = re.findall(rx, txt)
        u = sorted(set(h))
        flag = ""
        if label.startswith("any run") and u:
            # 6+ digit runs are expected: they are bp coordinates and SNP/overlap counts
            inpool = [x for x in u if x in {str(k) for k in kits} or x in
                      {str(r.get("k2")) for r in POOL}]
            flag = "  <-- of these, %d collide with a k2/kit id: %s" % (len(inpool), inpool[:5])
        print("      %-30s hits=%-6d distinct=%-5d %s%s"
              % (label, len(h), len(u), u[:6], flag))
