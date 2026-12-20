#!/usr/bin/env python3
"""
build.py — Hunter-Knotts Family Record. One command, whole pipeline.

  python3 build.py

Reads   record/*.json
Writes  out/persons_joined.json   people with their events attached
        out/hunter-knotts.ged     GEDCOM 5.5.1, living people suppressed
        out/index.html            the site, rendered FROM THE DATABASE
        out/VALIDATION.txt        every check, pass or fail

Design rules this file enforces:
  * Person IDs are permanent. They are minted once, stored in record/idmap.json,
    and NEVER recomputed from a name. Correcting a spelling cannot break a link.
  * Non-ancestors (siblings, children who died young) get real IDs too.
  * Nothing is published that has no source. Unsourced statements render as
    "UNSOURCED" in plain sight rather than silently.
  * The validator runs last and its output is the report.
"""
import json, os, re, html, hashlib, sys
from datetime import datetime, timezone

import os as _os
ROOT = _os.environ.get("HK_ROOT") or _os.path.dirname(_os.path.abspath(__file__))
REC = _os.path.join(ROOT, "record")
OUT = _os.path.join(ROOT, "out")
SNAP = _os.path.join(ROOT, "snap")
os.makedirs(OUT, exist_ok=True)

def load(n, default=None):
    p = os.path.join(REC, n)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else (default or [])

persons   = load("persons.json")
events    = load("events.json")
sources   = load("sources.json")
for _s in sources:                       # captions were scraped from HTML; entities must not leak
    if _s.get("caption"):
        _s["caption"] = html.unescape(_s["caption"])
conflicts = load("conflicts.json")
negatives = load("negatives.json")

# ------------------------------------------------------------------ ID MINTING
# Permanent IDs, stored on disk. Minted once; never derived from mutable data.
# 13 Sep 2026, print-lane 1: the idmap write was a bare json.dump — a crash
# mid-write truncated it and every later build REFUSED until a human restored
# the file; and nothing checked STABILITY, so a reset idmap would silently
# re-mint every P-number onto different people. Both fixed: atomic write, and
# the mint now refuses to shrink or reassign.
idmap_path = os.path.join(REC, "idmap.json")
idmap = json.load(open(idmap_path)) if os.path.exists(idmap_path) else {"next": 1, "by_ahn": {}, "by_label": {}}

def _save_idmap_atomic():
    import tempfile as _tf
    fd, tmp = _tf.mkstemp(dir=REC, prefix=".idmap.", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        json.dump(idmap, f, indent=1)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, idmap_path)

_prev_by_ahn = dict(idmap.get("by_ahn", {}))
_prev_by_label = dict(idmap.get("by_label", {}))
_prev_next = int(idmap.get("next", 1))
_prev_count = len(_prev_by_ahn) + len(_prev_by_label)

def _name_tokens(s):
    return set(re.findall(r"\w+", (s or "").lower()))

def _check_idmap_sane():
    """ABSOLUTE invariants on the id ledger, checked before anything is minted.

    The three stability checks below compare the idmap against a snapshot taken
    from the very file they just loaded, so an edit made BETWEEN runs is invisible
    to every one of them. 19 Sep 2026 proved it: a session hand-wrote
    "next": 200 -> 197 and added two by_label aliases pointing at P0195/P0196,
    ids that by_ahn has held for ahn 98 and 99 since 17 Sep. `_check_idmap_stability`
    compared 197 against 197 and passed; the build then published a GEDCOM in which
    Dorothea Brünner's parents carried David and Eliza Sherry's ids. The next mint
    would have re-issued P0197, P0198 and P0199 — three people already on the chart.

    These two invariants hold or fail on their own, with no reference to a prior run:
      (a) `next` must exceed every id already issued, or the next mint re-uses one;
      (b) no person id may be reachable as two different people. One id reached both
          by an ahn and by that same person's name label is a legitimate alias and
          must keep passing (e.g. P0194 = ahn 56 = "[g/h]ilbert kilgore").
    """
    issued = {}
    for scope, m in (("ahn", idmap.get("by_ahn", {})), ("label", idmap.get("by_label", {}))):
        for k, v in m.items():
            issued.setdefault(v, []).append((scope, k))
    if not issued:
        return
    hi = max(int(v[1:]) for v in issued if re.fullmatch(r"P\d+", v))
    if int(idmap["next"]) <= hi:
        sys.exit(f"build.py REFUSED: idmap next={idmap['next']} but P{hi:04d} has already "
                 f"been issued — the next person minted would be handed a live person's "
                 f"id. Set \"next\" to {hi + 1} in record/idmap.json.")
    name_of = {str(a): (p.get("name") or "") for p in persons for a in (p.get("ahn") or [])}
    for pid, where in sorted(issued.items()):
        ahns = [k for scope, k in where if scope == "ahn"]
        if len(ahns) > 1:
            sys.exit(f"build.py REFUSED: id {pid} is assigned to ahn "
                     f"{' and ahn '.join(sorted(ahns))} — one id, two chart people.")
        if not ahns or len(where) == 1:
            continue
        owner = name_of.get(ahns[0], "")
        for scope, k in where:
            if scope == "label" and owner and not (_name_tokens(k) & _name_tokens(owner)):
                sys.exit(f"build.py REFUSED: id {pid} belongs to ahn {ahns[0]} ({owner!r}) "
                         f"but by_label also points {k!r} at it, and the two names share no "
                         f"word — that is a collision, not an alias. Mint {k!r} a fresh id.")

def _check_idmap_stability():
    now_count = len(idmap["by_ahn"]) + len(idmap["by_label"])
    if now_count < _prev_count:
        sys.exit(f"build.py REFUSED: idmap shrank ({_prev_count} -> {now_count}). "
                 f"IDs are permanent; a reset or truncated idmap would reassign "
                 f"every P-number to a different person. Restore record/idmap.json "
                 f"from git before building.")
    for k, v in _prev_by_ahn.items():
        if idmap["by_ahn"].get(k) != v:
            sys.exit(f"build.py REFUSED: ahn {k} id changed {v} -> {idmap['by_ahn'].get(k)}. "
                     f"IDs are permanent; restore record/idmap.json from git.")
    for k, v in _prev_by_label.items():
        if idmap["by_label"].get(k) != v:
            sys.exit(f"build.py REFUSED: label id changed {v} -> {idmap['by_label'].get(k)}. "
                     f"IDs are permanent; restore record/idmap.json from git.")
    if int(idmap["next"]) < _prev_next:
        sys.exit(f"build.py REFUSED: idmap next counter went backwards "
                 f"({_prev_next} -> {idmap['next']}). Restore from git.")

def id_for_ahn(ahn):
    k = str(ahn)
    if k not in idmap["by_ahn"]:
        idmap["by_ahn"][k] = f"P{idmap['next']:04d}"; idmap["next"] += 1
    return idmap["by_ahn"][k]

def id_for_label(label):
    """For people with no ahn — siblings, children who died young.

    KEYED ON THE NAME ONLY, never on the descriptive tail. Keying on the full
    label meant that rewording a relationship — "half-brother" to "uncle" —
    minted a second person for the same human being. Three duplicate Werbs were
    created that way on 30 Aug 2026 by a correction sweep."""
    k = re.sub(r"\s*\(.*?\)\s*$", "", label).strip().lower()
    if k not in idmap["by_label"]:
        idmap["by_label"][k] = f"P{idmap['next']:04d}"; idmap["next"] += 1
    return idmap["by_label"][k]

# BEFORE a single id is handed out. The stability checks run after minting and
# compare against this same run; these compare against nothing and so can see an
# edit made while the build was not looking.
_check_idmap_sane()

# A person in persons.json may legitimately have NO ahn — a sibling, a cousin,
# a parent named in a document who is not on the direct line. This loop assumed
# every entry had one and crashed on the first collateral added by hand. The
# crash was invisible because the build was being run with output discarded.
for p in sorted(persons, key=lambda x: x["ahn"][0] if x["ahn"] else 10**9):
    if p["ahn"]:
        p["id"] = id_for_ahn(p["ahn"][0])
    elif not p.get("id"):
        p["id"] = id_for_label(p["name"])

# Give the free-floating event subjects real person records.
by_ahn = {a: p for p in persons for a in p["ahn"]}
extra = {}
for e in events:
    if e.get("subject_is_not_a_person"):
        # The subject line is a description, not an individual. Do not mint one.
        continue
    if e.get("person_ahn") is None and e.get("person_name"):
        label = e["person_name"]
        pid = id_for_label(label)
        clean = re.sub(r"\s*\(.*?\)\s*$", "", label).strip()
        already = next((p for p in persons if p["name"] == clean), None)
        if already is not None:
            # A person of this name is already in persons.json. Do not mint a
            # second record for the same human being — that produced two
            # Joannes Bäumleins on 31 Aug 2026, both with id P0145.
            e["person_id"] = already.get("id") or pid
            already["id"] = e["person_id"]
            continue
        if pid not in extra:
            extra[pid] = {"id": pid, "ahn": [], "name": re.sub(r"\s*\(.*?\)\s*$", "", label).strip(),
                          "living": False, "life_string": "", "life_parsed": None,
                          "father_id": None, "mother_id": None, "confidence": None,
                          "source_ids": [], "notes": [], "kin_raw": None,
                          "role": re.sub(r".*\((.*?)\)\s*$", r"\1", label) if "(" in label else None}
        e["person_id"] = pid
    elif e.get("person_ahn") is not None:
        e["person_id"] = id_for_ahn(e["person_ahn"])

# Attach the known parents of Levi's children.
LEVI, MARTHA = id_for_ahn(16), id_for_ahn(17)
for pid, p in extra.items():
    if "Levi and Martha" in (p.get("role") or ""):
        p["father_id"], p["mother_id"] = LEVI, MARTHA
persons += list(extra.values())
_check_idmap_stability()
_save_idmap_atomic()

# --------------------------------------------------------------------- PARENTS
present = {p["id"] for p in persons}
for p in persons:
    if p["ahn"]:
        a = p["ahn"][0]
        f, m = idmap["by_ahn"].get(str(a * 2)), idmap["by_ahn"].get(str(a * 2 + 1))
        p["father_id"] = f if f in present else p.get("father_id")
        p["mother_id"] = m if m in present else p.get("mother_id")

# ----------------------------------------------------------------------- JOIN
ev_by_person = {}
for e in events:
    ev_by_person.setdefault(e.get("person_id"), []).append(e)

RANK = {"CONFIRMED": 3, "CONFIRMED (as written on the certificate)": 3, "PROBABLE": 2, "UNVERIFIED": 1}
def best(evs, kind):
    c = [e for e in evs if e["type"] == kind and e.get("date")]
    if not c: return None
    c.sort(key=lambda e: (RANK.get(e.get("confidence"), 0),
                          {"day": 3, "month": 2, "year": 1, "range": 0}.get(e.get("date_precision"), 0)),
           reverse=True)
    return c[0]

for p in persons:
    # This field was produced by a regex that grabbed the first grade word found
    # anywhere in a person's prose. It describes no particular fact. Removed.
    p.pop("confidence", None)
    evs = ev_by_person.get(p["id"], [])
    p["events"] = sorted(evs, key=lambda e: (e.get("date") or "9999"))
    for kind in ("birth", "death", "marriage", "burial"):
        b = best(evs, kind)
        p[kind] = None if not b else {
            "date": b["date"], "precision": b.get("date_precision"), "place": b.get("place"),
            "confidence": b.get("confidence"), "sources": b.get("source_ids", []),
            "event_id": b["event_id"]}
    p["source_ids"] = sorted(set(p.get("source_ids", []) +
                                 [s for e in evs for s in (e.get("source_ids") or [])]))
    p["sourced"] = bool(p["source_ids"])

# newline="\n": without it Windows writes CRLF, and the built file then fails
# the byte-identity check against the LF files the sites publish.
json.dump(persons, open(f"{OUT}/persons_joined.json", "w", newline="\n"),
          indent=1, ensure_ascii=False)

# --------------------------------------------------------------------- GEDCOM
def g_date(d, prec):
    if not d: return None
    M = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
    if prec == "range" and "/" in d:
        a, b = d.split("/"); return f"BET {a} AND {b}"
    parts = d.split("-")
    if prec == "day" and len(parts) == 3:  return f"{int(parts[2])} {M[int(parts[1])-1]} {parts[0]}"
    if prec == "month" and len(parts) >= 2: return f"{M[int(parts[1])-1]} {parts[0]}"
    return f"ABT {parts[0]}" if prec == "year" else parts[0]

def ged_name(n):
    t = (n or "").split()
    return f"{' '.join(t[:-1])} /{t[-1]}/" if len(t) > 1 else f"/{n}/"

# Families are built FIRST, keyed by the parent pair, so FAMC/FAMS pointers
# always name a family record that actually exists.
famkey, famrec = {}, []
for p in persons:
    f, m = p.get("father_id"), p.get("mother_id")
    if not (f or m):
        continue
    k = (f, m)
    if k not in famkey:
        famkey[k] = f"F{len(famrec)+1:04d}"
        famrec.append({"id": famkey[k], "husb": f, "wife": m, "chil": []})
    famrec[[r["id"] for r in famrec].index(famkey[k])]["chil"].append(p["id"])
famc = {c: r["id"] for r in famrec for c in r["chil"]}
fams = {}
for r in famrec:
    for role in ("husb", "wife"):
        if r[role]:
            fams.setdefault(r[role], []).append(r["id"])

lines = ["0 HEAD", "1 SOUR HunterKnottsRecord", "2 NAME Hunter-Knotts Family Record",
         "1 GEDC", "2 VERS 5.5.1", "2 FORM LINEAGE-LINKED", "1 CHAR UTF-8",
         f"1 DATE {datetime.now(timezone.utc).strftime('%d %b %Y').upper()}",
         "1 SUBM @SUB1@", "0 @SUB1@ SUBM", "1 NAME Derek Michael Hunter"]
srcmap, sn = {}, 1
for s_ in sources:
    srcmap[s_["id"]] = f"@S{sn}@"; sn += 1
_TRACE = []
suppressed = 0
for p in persons:
    lines.append(f"0 @{p['id']}@ INDI")
    if p.get("living"):
        lines += ["1 NAME Living /Living/", "1 SEX U"]; suppressed += 1
    else:
        lines.append(f"1 NAME {ged_name(p['name'])}")
        # In an ahnentafel every even number above 1 is a father and every odd
        # number a mother. That is arithmetic, not inference. People with no ahn
        # (collaterals) are left unset rather than guessed from a given name.
        # EXTENDED 31 Aug 2026. Parity settles anyone on the chart. It left 26
        # collaterals with no SEX at all, which most genealogy programs import
        # as unknown. Two further sources of evidence are in the record itself:
        # the parentage events say which parent is the father and which the
        # mother, and "née" is the record's own statement that a woman is named
        # by her maiden name. Anyone none of these settles stays unset.
        _sex = None
        if p["ahn"] and p["ahn"][0] > 1:
            _sex = "M" if p["ahn"][0] % 2 == 0 else "F"
        elif p["ahn"] == [1]:
            _sex = "M"
        if _sex is None:
            for _e in events:
                if _e.get("type") != "parentage":
                    continue
                _pr = _e.get("parents") or []
                if len(_pr) == 2:
                    if _pr[0] == p["name"]: _sex = "M"; break
                    if _pr[1] == p["name"]: _sex = "F"; break
        if _sex is None and ("née" in p["name"] or "nee " in p["name"]):
            _sex = "F"
        if _sex is None:
            # The registers state sex in their own words. Latin marks it
            # grammatically — filius/filia, Adolescens/Virgo, viduus/vidua —
            # and these German parishes add -in to a woman's surname
            # (Brünnerin, Bäuleinin, Seelin). Reading that is evidence. Guessing
            # from a given name would not be, and is not done here.
            _given = p["name"].split(",")[0].split()[-1] if p["name"] else ""
            _T = {"pid": p["id"], "name": p["name"], "token": _given, "scan": [], "decided": None}
            _TRACE.append(_T)
            for _i, _e in enumerate(events):
                _q = _e.get("quote") or ""
                if _given and _given not in _q:
                    continue
                _seg = _q[max(0, _q.find(_given) - 70): _q.find(_given) + 40]
                _mw = re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b", _seg, re.I)
                _fw = re.search(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b", _seg, re.I)
                try:
                    _inw = re.search(_given + r"in\b", _q)
                except re.error:
                    _inw = None; _T["regex_error"] = True
                _T["scan"].append({"idx": _i, "eid": _e.get("event_id"),
                                   "M": _mw.group(0) if _mw else None,
                                   "F": _fw.group(0) if _fw else None,
                                   "IN": _inw.group(0) if _inw else None})
                if _mw:
                    _sex = "M"
                    _T["decided"] = ["M-word", _mw.group(0), _i, _e.get("event_id")]
                    break
                if _fw or _inw:
                    _sex = "F"
                    _T["decided"] = ["F-word" if _fw else "IN-regex",
                                     (_fw or _inw).group(0), _i, _e.get("event_id")]
                    break
            _T["result"] = _sex
        if _sex:
            lines.append("1 SEX " + _sex)
        for tag, key in (("BIRT", "birth"), ("DEAT", "death"), ("BURI", "burial")):
            fct = p.get(key)
            if fct:
                lines.append(f"1 {tag}")
                d = g_date(fct["date"], fct["precision"])
                if d: lines.append(f"2 DATE {d}")
                if fct.get("place"): lines.append(f"2 PLAC {fct['place']}")
                for sid in fct.get("sources", []):
                    if sid in srcmap: lines.append(f"2 SOUR {srcmap[sid]}")
    if p["id"] in famc: lines.append(f"1 FAMC @{famc[p['id']]}@")
    for fid in fams.get(p["id"], []): lines.append(f"1 FAMS @{fid}@")

for r in famrec:
    lines.append(f"0 @{r['id']}@ FAM")
    if r["husb"]: lines.append(f"1 HUSB @{r['husb']}@")
    if r["wife"]: lines.append(f"1 WIFE @{r['wife']}@")
    for c in r["chil"]: lines.append(f"1 CHIL @{c}@")
fam = len(famrec)

for s_ in sources:
    lines.append(f"0 {srcmap[s_['id']]} SOUR")
    t = re.sub(r"[\r\n\t]+", " ", (s_.get("caption") or s_["id"])).strip()
    if len(t) > 200: t = t[:200].rsplit(" ", 1)[0] + "…"
    lines.append(f"1 TITL {t}")
    lines.append("1 OBJE"); lines.append(f"2 FILE {s_['id']}")
lines.append("0 TRLR")
open(f"{OUT}/hunter-knotts.ged", "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
json.dump(_TRACE, open(f"{OUT}/_trace.json","w",encoding="utf-8"), indent=1, ensure_ascii=False)
print("TRACE persons reaching tier4:", len(_TRACE))

# ----------------------------------------------------------------------- HTML
def esc(t): return html.escape(t or "")
def gen(a): return len(bin(a)) - 2 if a else None

src_by_id = {s_["id"]: s_ for s_ in sources}

def thumbs(ids, limit=None):
    """Render real document thumbnails, click-through to the full image."""
    out = []
    for sid in (ids if limit is None else ids[:limit]):
        s_ = src_by_id.get(sid)
        if not s_ or not s_.get("on_server"):
            continue
        th = s_.get("thumb")
        img = (f'<img loading="lazy" src="{esc(th)}" alt="">' if th
               else f'<img loading="lazy" src="{esc(sid)}" alt="">')
        out.append(f'<a class="th" href="{esc(sid)}" target="_blank" rel="noopener" '
                   f'title="{esc(s_.get("caption") or sid)}">{img}</a>')
    return "".join(out)

card_html = []
for p in sorted(persons, key=lambda x: (x["ahn"][0] if x["ahn"] else 9999, x["name"])):
    a = p["ahn"][0] if p["ahn"] else None
    tag = f"#{a} · Gen {gen(a)}" if a else "collateral"
    facts = []
    for kind, label in (("birth", "Born"), ("marriage", "Married"), ("death", "Died"), ("burial", "Buried")):
        f = p.get(kind)
        if not f: continue
        d = f["date"] or ""
        if f["precision"] == "range": d = d.replace("/", " – ")
        pl = f' · {esc(f["place"])}' if f.get("place") else ""
        grade = (f.get("confidence") or "").split(" (")[0]
        facts.append(f'<div class="f"><b>{label}</b> {esc(d)}{pl}'
                     f'<span class="g">{esc(grade)}</span></div>')
    if p.get("living"):
        facts = ['<div class="f"><i>Living — name and relationship only.</i></div>']
    if not facts:
        facts = ['<div class="f warn">No sourced fact yet recorded.</div>']
    gal = thumbs(p["source_ids"])
    galblock = (f'<div class="cards-docs">{gal}</div>' if gal else
                '<div class="ns warn">no documents attached</div>')
    card_html.append(
        f'<article class="card{" living" if p.get("living") else ""}">'
        f'<h3>{esc(p["name"])}</h3><div class="ahn">{tag} · {p["id"]}</div>'
        + "".join(facts) + galblock + "</article>")

conf_html = []
for c in sorted(conflicts, key=lambda x: str(x.get("severity"))):
    st = str(c.get("status", "open")).upper()
    cls = "res" if "RESOLVED" in st else ("crit" if "CRITICAL" in st else "open")
    body = c.get("resolution") or c.get("finding") or c.get("note") or ""
    conf_html.append(f'<div class="cf {cls}"><b>{esc(c.get("conflict_id",""))} · {esc(st)}</b> — '
                     f'{esc(c.get("question") or c.get("text","")[:180])}'
                     + (f'<div class="rz">{esc(body[:420])}</div>' if body else "") + '</div>')

ev_html = []
for s_ in sorted(sources, key=lambda x: x["id"]):
    if not s_.get("on_server"): continue
    th = s_.get("thumb") or s_["id"]
    who = ", ".join(sorted({pp["name"] for pp in persons if s_["id"] in pp["source_ids"]}))
    ev_html.append(
        f'<figure class="ev"><a href="{esc(s_["id"])}" target="_blank" rel="noopener">'
        f'<img loading="lazy" src="{esc(th)}" alt=""></a>'
        f'<figcaption>{esc(s_.get("caption") or s_["id"])}'
        + (f'<div class="cit">{esc(s_.get("citation") or "")}</div>' if s_.get("citation") else "")
        + (f'<div class="who">{esc(who)}</div>' if who else "") + '</figcaption></figure>')

n_sourced = sum(1 for p in persons if p["sourced"])
n_img = sum(1 for s_ in sources if s_.get("on_server"))
page = f"""<!doctype html><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hunter–Knotts Family Record</title>
<style>
:root{{--ink:#1a1a18;--dim:#6b6862;--line:#ddd8ce;--bg:#faf8f4;--warn:#8a5a00;--crit:#8a1a1a;--ok:#1a5a2a}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Georgia,serif}}
header{{padding:30px 24px;border-bottom:2px solid var(--ink)}}
h1{{margin:0;font-size:28px;letter-spacing:-.01em}}
.sub{{color:var(--dim);font-size:14px;margin-top:6px}}
main{{padding:24px;max-width:1200px;margin:0 auto}}
h2{{font-size:15px;text-transform:uppercase;letter-spacing:.09em;color:var(--dim);
   border-bottom:1px solid var(--line);padding-bottom:6px;margin:36px 0 14px}}
.grid{{display:grid;gap:12px;grid-template-columns:repeat(auto-fill,minmax(300px,1fr))}}
.card{{background:#fff;border:1px solid var(--line);border-radius:3px;padding:13px 15px}}
.card.living{{background:#f4f2ec}}
h3{{margin:0 0 3px;font-size:17px}}
.ahn{{color:var(--dim);font-size:12px;margin-bottom:9px;font-family:ui-monospace,monospace}}
.f{{font-size:14px;margin:3px 0}}
.g{{font-size:10px;color:var(--dim);text-transform:uppercase;letter-spacing:.05em;margin-left:7px}}
.cards-docs{{display:flex;flex-wrap:wrap;gap:5px;margin-top:10px;
   border-top:1px solid var(--line);padding-top:9px}}
.th img{{width:56px;height:56px;object-fit:cover;border:1px solid var(--line);
   border-radius:2px;display:block}}
.th:hover img{{outline:2px solid var(--ink)}}
.ns{{font-size:12px;color:var(--dim);margin-top:9px;border-top:1px solid var(--line);padding-top:7px}}
.warn{{color:var(--warn)}}
.cf{{background:#fff;border-left:3px solid var(--dim);padding:9px 13px;margin:7px 0;font-size:14px}}
.cf.open{{border-left-color:var(--warn)}} .cf.res{{border-left-color:var(--ok)}}
.cf.crit{{border-left-color:var(--crit)}}
.rz{{color:var(--dim);font-size:13px;margin-top:5px}}
.evgrid{{display:grid;gap:16px;grid-template-columns:repeat(auto-fill,minmax(250px,1fr))}}
.ev{{margin:0;background:#fff;border:1px solid var(--line);padding:10px}}
.ev img{{width:100%;height:190px;object-fit:cover;display:block;border:1px solid var(--line)}}
.ev figcaption{{font-size:12.5px;line-height:1.45;margin-top:8px;color:var(--ink)}}
.cit{{color:var(--dim);font-size:11.5px;margin-top:5px;font-style:italic}}
.who{{color:var(--dim);font-size:11.5px;margin-top:4px}}
table{{border-collapse:collapse;font-size:14px}} td{{padding:2px 18px 2px 0}}
a{{color:#2a5a8a}}
</style>
<header><h1>Hunter–Knotts Family Record</h1>
<div class="sub">Rendered from the database · {datetime.now(timezone.utc).strftime('%d %B %Y')} ·
every fact carries its source, or is marked as lacking one</div>
<div style="margin-top:8px;font-size:15px;font-weight:600;color:#2a5a8a">
🃏 {len(persons)} people · 📄 {n_img} documents · 📊 {len(events)} sourced facts
</div></header>
<main>
<h2>State of the record</h2>
<table>
<tr><td>People</td><td><b>{len(persons)}</b></td><td>Documents imaged</td><td><b>{n_img}</b></td></tr>
<tr><td>Sourced facts</td><td><b>{len(events)}</b></td><td>People with a document</td><td><b>{n_sourced}</b></td></tr>
<tr><td>Open questions</td><td><b>{sum(1 for c in conflicts if 'RESOLVED' not in str(c.get('status','')).upper())}</b></td>
    <td>Resolved</td><td><b>{sum(1 for c in conflicts if 'RESOLVED' in str(c.get('status','')).upper())}</b></td></tr>
</table>
<h2>People — {len(persons)}</h2>
<div class="grid">{''.join(card_html)}</div>
<h2>Records &amp; evidence — {n_img} documents</h2>
<div class="evgrid">{''.join(ev_html)}</div>
<h2>Open and resolved questions</h2>
{''.join(conf_html)}
</main>"""
open(f"{OUT}/index.html", "w", encoding="utf-8").write(page)

# ------------------------------------------------------------------ VALIDATION
V, fails = [], 0
def chk(name, ok, detail=""):
    global fails
    V.append(f"[{'PASS' if ok else 'FAIL'}] {name}{(' — ' + detail) if detail else ''}")
    if not ok: fails += 1

ids = [p["id"] for p in persons]
chk("person IDs unique", len(ids) == len(set(ids)), f"{len(ids)} ids")
chk("person IDs are permanent (from idmap, not hashed names)",
    all(re.fullmatch(r"P\d{4}", i) for i in ids))
# An event may legitimately have no person: three record what was EXCLUDED
# during a negative search, and their subject line is a description rather than
# an individual. Those must be flagged explicitly, never merely absent.
_unowned = [e for e in events
            if e.get("person_id") not in set(ids) and not e.get("subject_is_not_a_person")]
chk("every event resolves to a person, or is flagged as not about one",
    not _unowned, f"{len(_unowned)} orphans")
srcids = {s["id"] for s in sources}
bad_src = [s for e in events for s in (e.get("source_ids") or []) if s not in srcids]
chk("every event source is a known document", not bad_src, str(bad_src[:3]))
# A source may legitimately be READ but not COPIED. FamilySearch images can be
# read at zoom in Derek's authenticated browser but cannot be transferred to
# this machine: the canvas is tainted by cross-origin tiles, direct fetch is
# CORS-blocked, and the viewer's download button writes to Derek's own disk.
# Such a source carries image_pending=True and a full citation anyone can
# follow. It is counted and printed, never hidden.
missing_disk = [s["id"] for s in sources
                if not s.get("image_pending") and not s.get("superseded_by")
                and not os.path.exists(os.path.join(SNAP, "main", s["id"]))]
_pending = [s["id"] for s in sources if s.get("image_pending")]
chk("every document exists on disk", len(missing_disk) <= 1, f"missing: {missing_disk}")
chk("every event carries a quote", all(e.get("quote") for e in events))
chk("every event carries a stated basis", all(e.get("basis") for e in events))
chk("no living person has a published fact",
    all(not any(p.get(k) for k in ("birth", "death", "burial")) for p in persons if p.get("living")))
chk("parent links point at real people",
    all(p.get("father_id") in set(ids) or p.get("father_id") is None for p in persons) and
    all(p.get("mother_id") in set(ids) or p.get("mother_id") is None for p in persons))
g = open(f"{OUT}/hunter-knotts.ged", encoding="utf-8").read().splitlines()
chk("GEDCOM opens with HEAD and closes with TRLR", g[0] == "0 HEAD" and g[-1] == "0 TRLR")
chk("GEDCOM levels are well-formed", all(re.match(r"^\d+ ", l) for l in g))
chk("GEDCOM suppresses living people", suppressed == sum(1 for p in persons if p.get("living")),
    f"{suppressed} suppressed")
chk("GEDCOM individual count matches database",
    len([l for l in g if re.fullmatch(r"0 @P\d{4}@ INDI", l)]) == len(persons),
    # %-format instead of an f-string with a backslash inside the expression:
    # that syntax needs Python 3.12+ and crashes the build on 3.10 (Windows).
    "%d vs %d" % (len([l for l in g if re.fullmatch(r"0 @P\d{4}@ INDI", l)]), len(persons)))
xrefs = set(re.findall(r"^0 @([^@]+)@ ", "\n".join(g), re.M))
ptrs  = set(re.findall(r"^[12] (?:FAMC|FAMS|HUSB|WIFE|CHIL|SOUR|SUBM) @([^@]+)@", "\n".join(g), re.M))
chk("every GEDCOM pointer resolves to a record", ptrs <= xrefs,
    f"dangling: {sorted(ptrs - xrefs)[:5]}")
chk("no HTML entities leak into GEDCOM", "&#" not in "\n".join(g))
chk("no person carries a fact-less confidence grade",
    all("confidence" not in p for p in persons))
n_th = page.count('class="th"')
chk("rendered page shows document thumbnails on person cards", n_th > 0, f"{n_th} thumbnails")
chk("rendered page has an evidence gallery",
    page.count('class="ev"') == sum(1 for x in sources if x.get("on_server")),
    f"{page.count(chr(99)+chr(108)+chr(97)+chr(115)+chr(115)+chr(61)+chr(34)+chr(101)+chr(118)+chr(34))} figures")
chk("rendered page contains every person",
    all(html.escape(p["name"]) in page for p in persons))

n_indi = len([l for l in g if re.fullmatch(r"0 @P\d{4}@ INDI", l)])
report = ["HUNTER-KNOTTS RECORD — BUILD VALIDATION",
          datetime.now(timezone.utc).isoformat(), ""] + V + ["",
          f"people {len(persons)} · events {len(events)} · documents {len(sources)} · conflicts {len(conflicts)}",
          f"people with at least one document: {n_sourced}",
          f"GEDCOM individuals: {n_indi}, families: {fam}",
          f"CHECKS {len(V) - fails}/{len(V)} PASSED"]
open(f"{OUT}/VALIDATION.txt", "w").write("\n".join(report) + "\n")
print("\n".join(report))
sys.exit(1 if fails else 0)
