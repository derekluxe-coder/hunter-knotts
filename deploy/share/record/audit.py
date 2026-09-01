#!/usr/bin/env python3
"""
audit.py — look for everything I have not been checking.

Written 31 Aug 2026 after Derek found three separate rendering bugs in a row and
asked, fairly, why he had to keep pressing. The honest answer was that my checks
covered what I had already been burned by. This looks at everything else.

Nothing here is a fix. It is a list of what is wrong, so it can be argued with.
"""
import json, os, re, sys, urllib.request, html as H
from collections import Counter, defaultdict

ROOT = os.environ.get("HK_ROOT") or os.path.dirname(os.path.abspath(__file__))
REC, OUT = os.path.join(ROOT, "record"), os.path.join(ROOT, "out")
MAIN = "https://dmhtree.netlify.app/"
findings = []


def note(sev, area, msg):
    findings.append((sev, area, msg))


def get(u):
    return urllib.request.urlopen(
        urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=90).read()


persons = json.load(open(f"{OUT}/persons_joined.json"))
events = json.load(open(f"{REC}/events.json"))
sources = json.load(open(f"{REC}/sources.json"))
conflicts = json.load(open(f"{REC}/conflicts.json"))
page = get(MAIN).decode("utf-8", "replace")
dbhtml = get(MAIN + "database.html").decode("utf-8", "replace")
ged = get(MAIN + "record/hunter-knotts.ged").decode("utf-8", "replace")

s = page.index("[", page.find("var P = ["))
depth = 0; instr = False; esc = False
for k in range(s, len(page)):
    c = page[k]
    if esc: esc = False; continue
    if c == "\\": esc = True; continue
    if c == '"': instr = not instr; continue
    if instr: continue
    if c == "[": depth += 1
    elif c == "]":
        depth -= 1
        if depth == 0:
            P = json.loads(page[s:k + 1]); break

# ---------------------------------------------------------------- 1. THE GALLERY
gal = page[:page.find("var P = [")]
gal_imgs = set(re.findall(r'<a href="(media/[^"]+)"', gal))
card_docs = {d[0] for p in P for d in (p.get("docs") or [])}
imaged = {s_["id"] for s_ in sources if s_.get("on_server")}
orphan = imaged - gal_imgs
if orphan:
    note("HIGH", "public gallery",
         f"{len(orphan)} of {len(imaged)} documents are NOT in the site's own RECORDS & EVIDENCE "
         f"gallery. They are reachable only by opening the right person's card. Anyone browsing "
         f"the evidence section sees {len(gal_imgs)}. I noticed this on 30 Aug and never fixed it.")

# --------------------------------------------------------------- 2. THE GEDCOM
xrefs = set(re.findall(r"^0 @([^@]+)@ ", ged, re.M))
ptrs = set(re.findall(r"^[12] (?:FAMC|FAMS|HUSB|WIFE|CHIL|SOUR|SUBM) @([^@]+)@", ged, re.M))
if ptrs - xrefs:
    note("HIGH", "GEDCOM", f"dangling pointers: {sorted(ptrs - xrefs)[:5]}")
lvl_bad = [l for l in ged.splitlines() if not re.match(r"^\d+ ", l)]
if lvl_bad:
    note("HIGH", "GEDCOM", f"{len(lvl_bad)} malformed lines")
n_fam = len(re.findall(r"^0 @F\d+@ FAM", ged, re.M))
n_ind = len(re.findall(r"^0 @P\d{4}@ INDI", ged, re.M))
no_sex = n_ind - len(re.findall(r"^1 SEX ", ged, re.M))
if no_sex > 0:
    note("MEDIUM", "GEDCOM",
         f"{no_sex} of {n_ind} individuals carry NO SEX tag. Most genealogy programs will import "
         f"them as unknown, and some will refuse to place them in a pedigree chart.")
# CORRECTED: PLAC sits at level 2 under BIRT/DEAT/BURI, not level 1.
# The first version of this check looked at level 1 and reported a
# false finding against my own export.
if not re.search(r"^2 PLAC ", ged, re.M):
    note("LOW", "GEDCOM", "no PLAC tags reached the export")

# -------------------------------------------------------- 3. THE PEDIGREE ITSELF
by_ahn = {a: p for p in persons for a in p["ahn"]}
gaps = []
for p in persons:
    for a in p["ahn"]:
        if a > 1 and a // 2 not in by_ahn:
            gaps.append((a, p["name"], a // 2))
if gaps:
    note("HIGH", "pedigree",
         f"{len(gaps)} people sit on the chart whose own CHILD is absent, so the line to them is "
         f"broken: e.g. {[(g[0], g[1][:22], 'missing ahn ' + str(g[2])) for g in gaps[:4]]}")

dupes = [n for n, c in Counter(p["name"].strip().lower() for p in persons).items() if c > 1]
if dupes:
    note("MEDIUM", "pedigree", f"{len(dupes)} names appear on more than one person record: {dupes[:5]}")

# -------------------------------------------------- 4. WHAT THE CARDS ACTUALLY CLAIM
tier_no_ev = [(p.get("ahn"), p.get("nm")) for p in P
              if p.get("t") == "c" and not any(
                  e.get("person_ahn") == p.get("ahn") for e in events)]
if tier_no_ev:
    note("HIGH", "cards",
         f"{len(tier_no_ev)} cards display CONFIRMED with no event in the structured record at all, "
         f"e.g. {[t[1][:24] for t in tier_no_ev[:4]]}. Their evidence exists only in the old prose.")

nodoc = [p.get("nm") for p in P if not p.get("docs")]
note("INFO", "cards", f"{len(nodoc)} of {len(P)} cards have no document image filed to them")

# ------------------------------------------------------- 5. THE 'sum' FIELD IS RAW
sum_cards = [(p.get("ahn"), p.get("nm")) for p in P if p.get("sum")]
bad_sum = [(a, n) for a, n in sum_cards
           if re.search(r"<(?!/?(b|i|br|p|ul|li|div|span|strong|em)\b)", 
                        next((x.get("sum") or "") for x in P if x.get("ahn") == a))]
if bad_sum:
    note("MEDIUM", "cards", f"'sum' is injected as RAW HTML; suspicious markup on {bad_sum[:3]}")

# ------------------------------------------------------------- 6. DATABASE.HTML
missing_db = [p["name"] for p in persons if H.escape(p["name"]) not in dbhtml]
if missing_db:
    note("HIGH", "database.html", f"missing people: {missing_db[:5]}")
if dbhtml.count('class="ev"') != len([x for x in sources if x.get("on_server")]):
    note("HIGH", "database.html", "gallery figure count does not match the imaged documents")

# -------------------------------------------------------- 7. SOURCES AND CITATIONS
nocite = [s_["id"] for s_ in sources if not s_.get("citation")]
if nocite:
    note("MEDIUM", "sources",
         f"{len(nocite)} of {len(sources)} documents carry NO formal citation — only a caption. "
         f"A caption is not a citation and cannot be followed back to a repository.")
notrans = [s_["id"] for s_ in sources if not s_.get("transcription")]
note("INFO", "sources", f"{len(notrans)} of {len(sources)} documents have no transcription recorded")
unused = [s_["id"] for s_ in sources
          if s_.get("on_server") and not any(s_["id"] in (e.get("source_ids") or []) for e in events)]
if unused:
    note("MEDIUM", "sources",
         f"{len(unused)} imaged documents are cited by NO event. They are filed but nothing has "
         f"been read out of them into the record.")

# --------------------------------------------------------------- 8. THE CONFLICTS
untriaged = [c["conflict_id"] for c in conflicts if "LEGACY" in str(c.get("status", ""))]
if untriaged:
    note("MEDIUM", "conflicts",
         f"{len(untriaged)} conflicts were auto-extracted from the old prose and have never been "
         f"read by a person: {untriaged[:6]}")

# ------------------------------------------------------------------- REPORT
order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2, "INFO": 3}
findings.sort(key=lambda f: order[f[0]])
print("AUDIT — what is wrong that nothing else checks\n")
print(f"  {len(persons)} people · {len(events)} events · {len(sources)} documents · {len(P)} cards\n")
for sev, area, msg in findings:
    print(f"  [{sev:<6}] {area}")
    for line in re.findall(r".{1,92}(?:\s|$)", msg):
        print(f"            {line.strip()}")
    print()
print(f"  {sum(1 for f in findings if f[0]=='HIGH')} high · "
      f"{sum(1 for f in findings if f[0]=='MEDIUM')} medium · "
      f"{sum(1 for f in findings if f[0]=='LOW')} low · "
      f"{sum(1 for f in findings if f[0]=='INFO')} informational")
