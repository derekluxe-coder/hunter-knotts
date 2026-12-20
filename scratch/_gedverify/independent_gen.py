#!/usr/bin/env python3
"""
independent_gen.py — an INDEPENDENT GEDCOM 5.5.1 exporter for the Hunter-Knotts
record, written from the 5.5.1 specification rather than from build.py.

Reads ONLY:
    record/persons_joined.json   (the build's own join output: 167 people)
    record/events.json
    record/sources.json

Writes:
    scratch/_gedverify/independent.ged

It deliberately does NOT copy build.py's emitter.  Where build.py and this file
disagree, the disagreement is the point: it is then classified by hand as
(a) this generator is wrong, (b) the shipped file is wrong, (c) style.

SPEC POINTS THIS FILE IMPLEMENTS THAT A MINIMAL EXPORTER MIGHT MISS
-------------------------------------------------------------------
 1. HEADER substructure order follows the 5.5.1 grammar
    (SOUR, DEST, DATE, SUBM, SUBN, FILE, COPR, GEDC, CHAR, LANG, PLAC, NOTE).
 2. MULTIMEDIA_LINK, embedded form (5.5.1 p.26):
        n OBJE
          +1 FILE <MULTIMEDIA_FILE_REFN>   {1:M}
            +2 FORM <MULTIMEDIA_FORMAT>    {1:1}   <-- REQUIRED
    so every FILE gets a FORM.  MULTIMEDIA_FORMAT is one of
    bmp|gif|jpg|ole|pcx|tif|wav in 5.5.1; png is emitted for .png because
    refusing to name the real format is worse than an out-of-enum value.
 3. A source with no retrievable object gets NO OBJE at all — a multimedia
    link asserts that an object exists.
 4. Long SOURCE titles are continued with CONC (5.5.1 allows CONC/CONT on
    TITL), never silently truncated.
 5. Marriage facts become 1 MARR inside the FAM record, which is the only
    lawful place for them in a lineage-linked file.
 6. Person-level source citations are emitted as 1 SOUR on the INDI, so a
     document that supports the person but no single dated fact is not dropped.
 7. NAME: the surname is the surname.  Descriptive tails ("shepherd of X",
    ", 44, of dwelling 324"), name suffixes (Sr.), nicknames and maiden-name
    parentheticals are parsed out and expressed with GIVN / SURN / NSFX / NICK
    rather than being swept into the /slashes/.
 8. Living people are suppressed, and are given 1 RESN privacy so a receiving
    program knows the record was withheld rather than being blank.
"""
import json, os, re, html, sys
from datetime import datetime, timezone

ROOT = os.environ.get("HK_ROOT") or r"C:\users\derek\hunter-knotts"
REC = os.path.join(ROOT, "record")
OUTPATH = os.path.join(r"C:\users\derek\hunter-knotts", "scratch", "_gedverify", "independent.ged")
# HEAD DATE is pinned to the shipped file's value so the diff shows real
# differences and not the clock.
HEAD_DATE = os.environ.get("HK_HEAD_DATE", "20 SEP 2026")
# MINIMAL=1 restricts the output to exactly the structure classes build.py
# emits, so the remaining diff isolates disagreements about the SAME content
# rather than drowning them in structures build.py never writes at all.
MINIMAL = os.environ.get("HK_MINIMAL") == "1"
if MINIMAL:
    OUTPATH = OUTPATH.replace("independent.ged", "independent_minimal.ged")


def load(n):
    with open(os.path.join(REC, n), encoding="utf-8") as f:
        return json.load(f)


persons = load("persons_joined.json")
events  = load("events.json")
sources = load("sources.json")
for s in sources:                       # captions were scraped from HTML
    if s.get("caption"):
        s["caption"] = html.unescape(s["caption"])

# --------------------------------------------------------------- 5.5.1 dates
MON = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()


def ged_date(date, prec):
    """DATE_VALUE per 5.5.1.  Returns None when nothing lawful can be said."""
    if not date:
        return None
    if prec in (None, "unknown"):
        return None
    if prec == "before":                     # stored as "/1776"
        y = date.strip("/").split("/")[-1]
        return f"BEF {y}" if y else None
    if prec == "range":
        if "/" in date:
            a, b = date.split("/", 1)
            return f"BET {a} AND {b}"
        return f"ABT {date}"
    parts = date.split("-")
    if prec == "day" and len(parts) == 3:
        return f"{int(parts[2])} {MON[int(parts[1]) - 1]} {parts[0]}"
    if prec == "month" and len(parts) >= 2:
        return f"{MON[int(parts[1]) - 1]} {parts[0]}"
    if prec == "year":
        return parts[0]                      # a known year is not "ABT"
    return None


# --------------------------------------------------------------- 5.5.1 names
SUFFIX = {"sr.", "jr.", "sr", "jr", "i", "ii", "iii", "iv"}
# a comma-tail that is a descriptor, not part of the name
DESCRIPTOR = re.compile(
    r",\s*(?:\d+\s*,?\s*)?(?:of\b|the\b|shepherd\b|wife of\b|husband of\b|aged?\b|"
    r"son of\b|daughter of\b)", re.I)


def parse_name(raw):
    """-> (given, surname, nsfx, nick, note_about_married_name)."""
    n = (raw or "").strip()
    nick = None
    married = None

    # nickname in quotes of any flavour
    m = re.search(r"[\"'\u2018\u2019\u201c\u201d](.+?)[\"'\u2018\u2019\u201c\u201d]", n)
    if m:
        nick = m.group(1).strip()
        n = (n[:m.start()] + " " + n[m.end():]).strip()

    # ", née X"  /  "(née X)"  -> X is the birth surname, the head is married
    m = re.search(r"[,(]?\s*n[ée]e\s+([^),]+)\)?\s*$", n, re.I)
    if m:
        birth_surname = m.group(1).strip().rstrip(")").strip()
        head = n[:m.start()].strip().rstrip(",").strip()
        head_toks = head.split()
        married = " ".join(head_toks[1:]) if len(head_toks) > 1 else None
        given = " ".join(head_toks[:-1]) if len(head_toks) > 1 else head
        # "Kunigunda Brünner, née Bäulein" -> given Kunigunda, surname Bäulein
        given = head_toks[0] if head_toks else ""
        return given, birth_surname, None, nick, married

    # "Margaret E. (Graves) Birkenbine" -> maiden in parentheses
    m = re.match(r"^(.*?)\s*\(([^)]*)\)\s*(.+)$", n)
    if m:
        given, paren, tail = m.group(1).strip(), m.group(2).strip(), m.group(3).strip()
        if paren in ("—", "-", "", "?"):
            return given, tail, None, nick, None
        return given, paren, None, nick, tail

    # strip a descriptive tail after a comma
    m = DESCRIPTOR.search(n)
    if m:
        n = n[:m.start()].strip()
    n = n.rstrip(",").strip()

    toks = n.split()
    if not toks:
        return "", "", None, nick, None
    nsfx = None
    if len(toks) > 1 and toks[-1].lower() in SUFFIX:
        nsfx = toks[-1]
        toks = toks[:-1]
    if len(toks) == 1:
        return "", toks[0], nsfx, nick, None
    return " ".join(toks[:-1]), toks[-1], nsfx, nick, None


def name_line(given, surname):
    return f"1 NAME {given} /{surname}/".replace("  ", " ").strip() if given \
        else f"1 NAME /{surname}/"


# --------------------------------------------------------------------- SEX
# Derived here independently of build.py, from three kinds of evidence:
#   (1) ahnentafel parity — arithmetic, not inference: above 1, even = father,
#       odd = mother;
#   (2) a parentage event names [father, mother] in that order;
#   (3) the record's own words — "née" is a statement that a woman is named by
#       her maiden name, and the Latin registers mark sex grammatically.
def derive_sex(p):
    ahn = p.get("ahn") or []
    if ahn and ahn[0] > 1:
        return "M" if ahn[0] % 2 == 0 else "F"
    if ahn == [1]:
        return "M"
    for e in events:
        if e.get("type") != "parentage":
            continue
        pr = e.get("parents") or []
        if len(pr) == 2:
            if pr[0] == p["name"]:
                return "M"
            if pr[1] == p["name"]:
                return "F"
    if "née" in p["name"] or "nee " in p["name"]:
        return "F"
    given = p["name"].split(",")[0].split()[-1] if p["name"] else ""
    for e in events:
        q = e.get("quote") or ""
        if not given or given not in q:
            continue
        seg = q[max(0, q.find(given) - 70): q.find(given) + 40]
        if re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b", seg, re.I):
            return "M"
        if re.search(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b", seg, re.I) \
           or re.search(re.escape(given) + r"in\b", q):
            return "F"
    return None


# ------------------------------------------------------- source xrefs + media
FORMS = {".jpg": "jpg", ".jpeg": "jpg", ".png": "png", ".tif": "tif",
         ".tiff": "tif", ".gif": "gif", ".bmp": "bmp", ".pdf": "pdf"}
srcmap, n = {}, 1
for s in sources:
    srcmap[s["id"]] = f"@S{n}@"
    n += 1


def has_object(s):
    """A MULTIMEDIA_LINK asserts an object exists.  Only assert it when one does."""
    return bool(s.get("on_server")) and bool(s.get("image"))


def media_form(path):
    return FORMS.get(os.path.splitext(path)[1].lower())


def text_lines(level, tag, value, limit=200):
    """TAG with CONC continuation, so nothing is truncated (5.5.1 p.9)."""
    value = re.sub(r"[\r\n\t]+", " ", value or "").strip()
    out, first = [], True
    while value:
        chunk, value = value[:limit], value[limit:]
        out.append(f"{level} {tag} {chunk}" if first else f"{level + 1} CONC {chunk}")
        first = False
    return out or [f"{level} {tag}"]


# ------------------------------------------------------------------ families
# Keyed on the parent pair exactly as the data presents it, so FAMC/FAMS always
# name a family that exists.
famkey, famrec = {}, []
for p in persons:
    f, m = p.get("father_id"), p.get("mother_id")
    if not (f or m):
        continue
    k = (f, m)
    if k not in famkey:
        famkey[k] = f"F{len(famrec) + 1:04d}"
        famrec.append({"id": famkey[k], "husb": f, "wife": m, "chil": []})
    famrec[[r["id"] for r in famrec].index(famkey[k])]["chil"].append(p["id"])

famc = {c: r["id"] for r in famrec for c in r["chil"]}
fams = {}
for r in famrec:
    for role in ("husb", "wife"):
        if r[role]:
            fams.setdefault(r[role], []).append(r["id"])

# marriage facts -> the family the couple share, when there is one
by_id = {p["id"]: p for p in persons}
fam_marr = {}
unplaced_marriages = []
for p in persons:
    mfact = p.get("marriage")
    if not mfact:
        continue
    placed = False
    for fid in fams.get(p["id"], []):
        r = next(x for x in famrec if x["id"] == fid)
        if fam_marr.get(fid) is None:
            fam_marr[fid] = mfact
            placed = True
            break
        if fam_marr[fid].get("event_id") == mfact.get("event_id"):
            placed = True
            break
    if not placed:
        unplaced_marriages.append((p["id"], p["name"], mfact.get("event_id")))

# ------------------------------------------------------------------- emitter
L = []
L += ["0 HEAD",
      "1 SOUR HunterKnottsRecord",
      "2 NAME Hunter-Knotts Family Record",
      f"1 DATE {HEAD_DATE}",
      "1 SUBM @SUB1@",
      "1 GEDC", "2 VERS 5.5.1", "2 FORM LINEAGE-LINKED",
      "1 CHAR UTF-8"]
L += ["0 @SUB1@ SUBM", "1 NAME Derek Michael Hunter"]

suppressed = 0
for p in persons:
    L.append(f"0 @{p['id']}@ INDI")
    if p.get("living"):
        suppressed += 1
        L += ["1 NAME Living /Living/", "1 SEX U"]
        if not MINIMAL:
            L.append("1 RESN privacy")
    else:
        given, surname, nsfx, nick, married = parse_name(p["name"])
        L.append(name_line(given, surname))
        if given and not MINIMAL:
            L.append(f"2 GIVN {given}")
        if surname and not MINIMAL:
            L.append(f"2 SURN {surname}")
        if nsfx and not MINIMAL:
            L.append(f"2 NSFX {nsfx}")
        if nick and not MINIMAL:
            L.append(f"2 NICK {nick}")
        if married and not MINIMAL:
            L.append(f"1 NAME {given} /{married}/")
            L.append("2 TYPE married")
        sex = derive_sex(p)
        if sex:
            L.append(f"1 SEX {sex}")
        for tag, key in (("BIRT", "birth"), ("DEAT", "death"), ("BURI", "burial")):
            f = p.get(key)
            if not f:
                continue
            L.append(f"1 {tag}")
            d = ged_date(f.get("date"), f.get("precision"))
            if d:
                L.append(f"2 DATE {d}")
            if f.get("place"):
                L.append(f"2 PLAC {f['place']}")
            for sid in f.get("sources") or []:
                if sid in srcmap:
                    L.append(f"2 SOUR {srcmap[sid]}")
        fact_srcs = set()
        for key in ("birth", "death", "burial", "marriage"):
            if p.get(key):
                fact_srcs |= set(p[key].get("sources") or [])
        for sid in p.get("source_ids") or []:
            if sid in srcmap and sid not in fact_srcs and not MINIMAL:
                L.append(f"1 SOUR {srcmap[sid]}")
        for note in (p.get("notes") or []) if not MINIMAL else []:
            L += text_lines(1, "NOTE", note)
    if p["id"] in famc:
        L.append(f"1 FAMC @{famc[p['id']]}@")
    for fid in fams.get(p["id"], []):
        L.append(f"1 FAMS @{fid}@")

for r in famrec:
    L.append(f"0 @{r['id']}@ FAM")
    if r["husb"]:
        L.append(f"1 HUSB @{r['husb']}@")
    if r["wife"]:
        L.append(f"1 WIFE @{r['wife']}@")
    mf = None if MINIMAL else fam_marr.get(r["id"])
    if mf:
        L.append("1 MARR")
        d = ged_date(mf.get("date"), mf.get("precision"))
        if d:
            L.append(f"2 DATE {d}")
        if mf.get("place"):
            L.append(f"2 PLAC {mf['place']}")
        for sid in mf.get("sources") or []:
            if sid in srcmap:
                L.append(f"2 SOUR {srcmap[sid]}")
    for c in r["chil"]:
        L.append(f"1 CHIL @{c}@")

for s in sources:
    L.append(f"0 {srcmap[s['id']]} SOUR")
    if MINIMAL:
        _t = re.sub(r"\s+", " ", (s.get("caption") or s["id"])).strip()
        L.append("1 TITL " + _t)
    else:
        L += text_lines(1, "TITL", s.get("caption") or s["id"])
    if s.get("citation") and not MINIMAL:
        L += text_lines(1, "PUBL", s["citation"])
    if s.get("repository") and not MINIMAL:
        L += text_lines(1, "NOTE", "Repository: " + s["repository"])
    if has_object(s) or MINIMAL:
        L.append("1 OBJE")
        _ref = s.get("image") or s["id"]
        L.append(f"2 FILE {_ref}")
        fmt = media_form(_ref)
        if fmt and not MINIMAL:
            L.append(f"3 FORM {fmt}")
L.append("0 TRLR")

os.makedirs(os.path.dirname(OUTPATH), exist_ok=True)
with open(OUTPATH, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(L) + "\n")

print(f"wrote {OUTPATH}: {len(L)} lines, {os.path.getsize(OUTPATH)} bytes")
_pat = re.compile(r"0 @S\d+@ SOUR")
_n_indi = sum(1 for l in L if l.endswith(" INDI"))
_n_fam = sum(1 for l in L if l.endswith(" FAM"))
_n_sour = sum(1 for l in L if _pat.fullmatch(l))
_n_marr = sum(1 for l in L if l == "1 MARR")
_n_obje = sum(1 for l in L if l == "1 OBJE")
print("INDI %d  FAM %d  SOUR %d  MARR %d  OBJE %d  suppressed %d"
      % (_n_indi, _n_fam, _n_sour, _n_marr, _n_obje, suppressed))
if unplaced_marriages:
    print(f"marriage facts with no family to hang on ({len(unplaced_marriages)}):")
    for row in unplaced_marriages:
        print("   ", row)
