#!/usr/bin/env python
"""INDEPENDENT privacy audit of the two placement artifacts.

Does not import or reuse the writer's gate() nor the writer's own verifier.
Builds its own universe of personal values from the four GEDmatch captures and
searches the finished artifact TEXT for each one.
"""
import json, os, re, collections

ROOT = r"C:/users/derek/hunter-knotts"
G = os.path.join(ROOT, "dna", "gedmatch")
ART = [os.path.join(G, "NEW_COUSIN_PLACEMENT_20260920.json"),
       os.path.join(G, "NEW_COUSIN_PLACEMENT_20260920.md")]
TEXT = {p: open(p, encoding="utf-8").read() for p in ART}

def L(n): return json.load(open(os.path.join(G, n), encoding="utf-8"))
NEW = L("NEW_vs_FTDNA_20260919.json")
POOL = L("onetomany_20260919.json")["data"]
SEGB = L("segments_20260919.json")
TRI = L("TRIANGULATION_CLUSTERS.json")

kits, emails, names = set(), set(), set()
for r in NEW + POOL:
    for f in ("kit_num", "kit_num_ext"):
        if str(r.get(f) or "").strip(): kits.add(str(r[f]).strip())
    if str(r.get("email") or "").strip(): emails.add(str(r["email"]).strip())
    if str(r.get("name") or "").strip(): names.add(str(r["name"]).strip())
    if str(r.get("WikiTreeNameID") or "").strip(): names.add(str(r["WikiTreeNameID"]).strip())
    if str(r.get("id_ged") or "").strip(): kits.add(str(r["id_ged"]).strip())
hdr = SEGB["rows"][0]; ci = {h: i for i, h in enumerate(hdr)}
for s in SEGB["segments"]:
    kits.add(str(s[ci["Kit"]]).strip())
    names.add(str(s[ci["Name"]]).strip())
    if str(s[ci["Email"]]).strip(): emails.add(str(s[ci["Email"]]).strip())
for c in TRI:
    for m in c["members"]:
        kits.add(str(m.get("kit") or "").strip()); names.add(str(m.get("name") or "").strip())
kits.discard(""); emails.discard(""); names.discard("")

# record's own published vocabulary - the chart legitimately names these people
rec_tokens = set()
for fn in ("persons.json", "prose.json", "events.json", "conflicts.json"):
    p = os.path.join(ROOT, "record", fn)
    if os.path.exists(p):
        rec_tokens |= {t.lower() for t in re.findall(r"[A-Za-zÀ-ɏ]{3,}",
                                                     open(p, encoding="utf-8").read())}

name_tokens = set()
for n in names:
    for t in re.findall(r"[A-Za-zÀ-ɏ]{3,}", n):
        name_tokens.add(t)

universe = sorted(kits | emails | names)
print("UNIVERSE: kits=%d emails=%d display-names=%d  -> full values=%d"
      % (len(kits), len(emails), len(names), len(universe)))
print("          + 3+-letter tokens of display names = %d  (grand total %d)"
      % (len(name_tokens), len(universe) + len(name_tokens)))

leaks = collections.defaultdict(list)
frag = collections.defaultdict(list)
for p, txt in TEXT.items():
    low = txt.lower()
    for v in universe:
        if not v: continue
        if re.search(r"(?<![A-Za-z0-9])" + re.escape(v) + r"(?![A-Za-z0-9])", txt, re.I):
            leaks[p].append(("FULL-VALUE", v))
    for t in sorted(name_tokens):
        tl = t.lower()
        if tl in rec_tokens:        # the chart itself publishes this word
            continue
        if re.search(r"\b" + re.escape(tl) + r"\b", low):
            frag[p].append(t)

for p in ART:
    print("\n=== %s ===" % os.path.basename(p))
    print("  FULL personal values found : %d  %s" % (len(leaks[p]), leaks[p][:20]))
    ft = frag[p]
    print("  name TOKENS found (not in the record's own vocabulary): %d" % len(ft))
    for t in ft[:40]:
        m = re.search(r".{0,45}\b" + re.escape(t.lower()) + r"\b.{0,45}", TEXT[p].lower())
        print("     %-16s ctx: ...%s..." % (t, m.group(0) if m else "?"))

# structural regexes, my own
for p, txt in TEXT.items():
    print("\n--- regex sweep %s ---" % os.path.basename(p))
    for label, rx in (("kit-shaped [A-Z]{1,2}\\d{6,7}", r"\b[A-Z]{1,2}\d{6,7}\b"),
                      ("any 6+ digit run",              r"(?<!\d)\d{6,}(?!\d)"),
                      ("email",                          r"[\w.%+\-*]+@[\w.\-]+\.\w+"),
                      ("masked email",                   r"\w*\*{2,}@"),
                      ("wikitree-id shaped",             r"\b[A-Z][a-z]+-\d{2,6}\b"),
                      ("url",                            r"https?://\S+")):
        hits = re.findall(rx, txt)
        u = sorted(set(hits))
        print("   %-28s hits=%-5d distinct=%-4d %s" % (label, len(hits), len(u), u[:8]))
