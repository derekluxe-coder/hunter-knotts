#!/usr/bin/env python3
"""
integrity.py — catch JUDGEMENT failures mechanically, not by resolving to be careful.

publish.py already guarantees that everything in the database reaches every
output. It cannot tell whether a fact is TRUE. This file narrows that gap by
turning classes of judgement error into arithmetic.

Each check exists because a specific mistake was actually made on 30 Aug 2026:

  A. CONTRADICTION      Two events asserting different dates for the same
                        event-type on the same person, with no conflict logged.
                        (I read Ada's hour as 9am against a record saying 5am,
                        and Dea's month as Nov against Apr, and published both
                        before catching it.)
  B. IMPOSSIBLE         Death before birth, marriage before twelve, a parent
                        born after a child, a mother over fifty at a birth.
                        (The Werb generation error would have shown here had
                        the elder Valentin's dates been recorded.)
  C. UNNAMED IDENTITY   A parentage or identity claim whose own quote does not
                        contain the person's name. (The 1777 baptism only became
                        safe when her 1801 marriage named her father directly.)
  D. UNCORROBORATED     A CONFIRMED fact resting on a single source with no
                        second record agreeing. Not an error — but it must be
                        counted and visible, never invisible.
  E. STALE CONFLICT     A conflict marked RESOLVED whose resolution cites no
                        source, or an OPEN conflict with no resolves_if.
  F. ORPHAN QUOTE       A quote that does not appear to come from the document
                        it cites (no shared distinctive token).

Exit code is non-zero for A, B, C and E. D and F are reported as warnings and
counted, because a legitimate single-source fact exists and must not be blocked —
only made impossible to overlook.
"""
import json, os, re, sys, unicodedata

ROOT = os.environ.get("HK_ROOT") or os.path.dirname(os.path.abspath(__file__))
# Where an evidence_file named in a coverage ledger may live. A page marked
# READ must have its image in one of these, or the claim is unsupported.
_HOME = os.path.dirname(ROOT)
SEARCH_DIRS = [ROOT, "/tmp",
               os.path.join(ROOT, "media"), os.path.join(ROOT, "record"),
               os.path.join(_HOME, "mat"), os.path.join(_HOME, "mat2"),
               os.path.join(_HOME, "mat3"), os.path.join(_HOME, "mat4"),
               os.path.join(_HOME, "snap", "main"),
               os.path.join(_HOME, "snap", "main", "media"),
               os.path.join(_HOME, "deploy", "main", "media")]
REC = os.path.join(ROOT, "record")
errors, warnings = [], []


def err(code, msg):
    errors.append(f"[{code}] {msg}")


def warn(code, msg):
    warnings.append(f"[{code}] {msg}")


def norm(s):
    s = unicodedata.normalize("NFKD", s or "")
    return "".join(c for c in s if not unicodedata.combining(c)).lower()


def year(d):
    m = re.match(r"(\d{4})", str(d or ""))
    return int(m.group(1)) if m else None


events = json.load(open(f"{REC}/events.json"))
persons = json.load(open(f"{REC}/persons.json"))
conflicts = json.load(open(f"{REC}/conflicts.json"))
negatives = json.load(open(f"{REC}/negatives.json"))
sources = {s["id"]: s for s in json.load(open(f"{REC}/sources.json"))}
# every registered source id, for citation checks that must resolve
_SOURCE_IDS = set(sources)

# 4 Sep 2026: this set used to hold EVERY ahn that ever had a conflict, resolved
# or not, so check A stayed silent for a person for ever after their first
# question was settled. A settled conflict is not a licence to contradict.
_SETTLED = ("RESOLVED", "CLOSED", "SETTLED", "EXPLAINED")
conflicted_ahn = {c.get("subject_ahn") for c in conflicts
                  if not any(w in str(c.get("status") or "").upper() for w in _SETTLED)}
conflict_text = norm(json.dumps(conflicts, ensure_ascii=False))

# ---------------------------------------------------------- A. CONTRADICTION
# 4 Sep 2026, when the silencing above was removed: only the once-in-a-life events
# can contradict each other. Service, residence, migration and the like recur.
# A point date inside a recorded range agrees with it. And a contradiction is
# "logged" when an OPEN conflict sits on the person, or when any conflict, whatever
# its status, names one of the events involved (C037 settled ahn 10's birth date;
# the losing event stays in the record, marked, and the conflict is its explanation).
_ONCE = ("birth", "baptism", "death", "burial", "marriage")

def _yr_span(d):
    d = str(d)
    if "/" in d:
        lo, hi = d.split("/", 1)
        return year(lo) or 0, year(hi) or 9999
    y = year(d)
    return y, y

def _dates_compatible(dates):
    spans = [_yr_span(d) for d in dates]
    lo = max(a for a, _ in spans)
    hi = min(b for _, b in spans)
    return lo <= hi and any("/" in str(d) for d in dates)

by_key = {}
for e in events:
    if e.get("person_ahn") is None or not e.get("date") or e["type"] not in _ONCE:
        continue
    by_key.setdefault((e["person_ahn"], e["type"]), []).append(e)
for (ahn, typ), evs in by_key.items():
    # A person may marry more than once. Two marriage dates are only a
    # contradiction if they name the SAME spouse; different spouses mean a
    # widowing and a remarriage, which is ordinary life. This check fired on
    # Grover Knotts, widowed 1949 and remarried 1951, and was wrong to.
    if typ == "marriage":
        spouses = {(e.get("spouse_name") or e.get("spouse_ahn") or "?") for e in evs}
        if len(spouses) == len(evs):
            continue
    dates = {}
    for e in evs:
        dates.setdefault(str(e["date"])[:10], []).append(e["event_id"])
    if len(dates) > 1:
        # A finer date refining a coarser one is not a contradiction.
        ys = {d[:4] for d in dates}
        precise = sorted(dates, key=len, reverse=True)
        if len(ys) > 1 or not all(precise[0].startswith(d) for d in dates):
            if _dates_compatible(dates):
                continue
            ids = [i for v in dates.values() for i in v]
            logged = ahn in conflicted_ahn or any(norm(i) in conflict_text for i in ids)
            if not logged:
                err("A", f"ahn {ahn} has conflicting {typ} dates {sorted(dates)} "
                         f"({ids}) and NO conflict is logged")

# ------------------------------------------------------------- B. IMPOSSIBLE
fact = {}
for e in events:
    a = e.get("person_ahn")
    if a is None or not e.get("date"):
        continue
    if e["type"] in ("birth", "baptism"):
        fact.setdefault(a, {}).setdefault("birth", year(e["date"]))
    if e["type"] == "death":
        fact.setdefault(a, {}).setdefault("death", year(e["date"]))
    if e["type"] == "marriage":
        fact.setdefault(a, {}).setdefault("marriage", year(e["date"]))
for a, f in fact.items():
    b, d, m = f.get("birth"), f.get("death"), f.get("marriage")
    if b and d and d < b:
        err("B", f"ahn {a}: death {d} precedes birth {b}")
    if b and d and d - b > 110:
        err("B", f"ahn {a}: implied age {d - b} exceeds 110")
    if b and m and m - b < 12:
        err("B", f"ahn {a}: marriage {m} at age {m - b}")
for p in persons:
    for a in p["ahn"]:
        for parent, label in ((a * 2, "father"), (a * 2 + 1, "mother")):
            cb, pb = fact.get(a, {}).get("birth"), fact.get(parent, {}).get("birth")
            if cb and pb:
                if pb >= cb:
                    err("B", f"ahn {parent} ({label}) born {pb} is not before child ahn {a} born {cb}")
                elif cb - pb > 55 and label == "mother":
                    err("B", f"ahn {parent} (mother) would be {cb - pb} at the birth of ahn {a}")
                elif cb - pb < 14:
                    err("B", f"ahn {parent} ({label}) would be {cb - pb} at the birth of ahn {a}")

# -------------------------------------------------------- C. UNNAMED IDENTITY
IDENT = ("parentage", "identity_statement", "marriage", "index_entry")
for e in events:
    if e["type"] not in IDENT or not e.get("person_name"):
        continue
    q = norm(e.get("quote", "") + " " + e.get("basis", ""))
    toks = [t for t in re.findall(r"[A-Za-z\u00C0-\u024F]{4,}", e["person_name"])
            if norm(t) not in ("the", "elder", "younger", "child", "daughter", "son", "wife")]
    if toks and not any(norm(t) in q for t in toks):
        if str(e.get("confidence", "")).startswith("CONFIRMED"):
            err("C", f"{e['event_id']}: CONFIRMED {e['type']} for '{e['person_name']}' "
                     f"but the quote never names them")
        else:
            warn("C", f"{e['event_id']}: {e['type']} for '{e['person_name']}' — quote does not name them")

# ------------------------------------------------------- D. UNCORROBORATED
single = []
for e in events:
    if not str(e.get("confidence", "")).startswith("CONFIRMED"):
        continue
    if len(e.get("source_ids") or []) < 2:
        others = [o for o in events
                  if o is not e and o.get("person_ahn") == e.get("person_ahn")
                  and o["type"] == e["type"] and o.get("date") == e.get("date")]
        if not others:
            single.append(e["event_id"])
# A single-source CONFIRMED fact is now a HARD ERROR unless it carries an
# explicit justification, or is marked as inherited debt. The 50 that existed
# when this rule was written on 30 Aug 2026 are grandfathered ONCE, counted, and
# printed on every run so the debt cannot grow quietly or be forgotten.
GRANDFATHER_CUTOFF = "E0071"
for eid in single:
    e = next(x for x in events if x["event_id"] == eid)
    if e.get("single_source_reason"):
        continue
    if eid <= GRANDFATHER_CUTOFF:
        warn("D", f"{eid}: single-source CONFIRMED — inherited debt, needs corroboration or a stated reason")
    else:
        err("D", f"{eid}: CONFIRMED on ONE source with no corroboration and no "
                 f"single_source_reason. Corroborate it, justify it, or grade it PROBABLE.")

# ------------------------------------------------------- E. STALE CONFLICT
for c in conflicts:
    st = str(c.get("status", "")).upper()
    cid = c.get("conflict_id", "?")
    # 4 Sep 2026: CLOSED and SETTLED are RESOLVED by another name and carry the
    # same duty; EXPLAINED must say what was found. Before this, both fell
    # through every branch and were checked for nothing.
    if any(w in st for w in ("RESOLVED", "CLOSED", "SETTLED")):
        if not c.get("resolution"):
            err("E", f"{cid}: marked {st.split()[0]} with no resolution written")
        if not c.get("evidence"):
            err("E", f"{cid}: marked {st.split()[0]} citing no evidence")
    elif "EXPLAINED" in st:
        if not (c.get("resolution") or c.get("what_i_found")):
            err("E", f"{cid}: marked EXPLAINED but records no explanation (resolution / what_i_found)")
    elif "OPEN" in st or "NARROWED" in st:
        if not (c.get("resolves_if") or c.get("next") or c.get("candidate_explanations")):
            err("E", f"{cid}: open with no resolves_if — a dead end with no route out")
    # 17 Sep 2026 — THE EVIDENCE LIST WAS NEVER CHECKED AGAINST THE RECORD.
    # The branches above demand that a resolved or narrowed conflict CITE
    # evidence, and nothing ever checked that the cited ids exist. A plausible
    # media filename written from memory - "media/351_1900_census_Monroe_Twp_
    # Madison_Co_Indiana.jpg" against the real "media/351_1900_census_Monroe_
    # Twp_Madison_IN_sheet8B_Knotts_hh160.jpg" - passed this gate cleanly and
    # was caught by hand afterwards. A citation that resolves to nothing is
    # decoration, and this is the one check that makes it impossible.
    for _ev in (c.get("evidence") or []):
        _evs = str(_ev)
        if not _evs.startswith("media/"):
            continue  # prose or an event/negative id, checked elsewhere
        if _evs not in _SOURCE_IDS:
            err("E", f"{cid}: cites evidence {_evs}, which is not a registered "
                     f"source in record/sources.json. A citation that resolves "
                     f"to nothing is decoration.")

# --------------------------------------------------------- F. ORPHAN QUOTE
for e in events:
    q = norm(e.get("quote", ""))
    if not q:
        continue
    for sid in e.get("source_ids") or []:
        s = sources.get(sid)
        if not s:
            continue
        hay = norm((s.get("caption") or "") + " " + (s.get("transcription") or "") + " " + sid)
        qtok = {t for t in re.findall(r"[a-z0-9]{5,}", q)}
        htok = {t for t in re.findall(r"[a-z0-9]{5,}", hay)}
        if qtok and htok and not (qtok & htok):
            warn("F", f"{e['event_id']}: quote shares no distinctive word with {sid}")
        break

# ============================================================================
# COVERAGE: NO CLAIM ABOUT A RANGE MAY BE WRITTEN IN PROSE
# ============================================================================
# On 31 Aug 2026 Claude wrote "essentially all of 1747-1752" having read six
# folios of eight. Generation XI was on one of the two skipped. That sentence
# was not a decision to mislead; it was a fluent summary that rounded a gap
# away, and nothing could tell the difference between it and a true one.
#
# The fix is to stop letting Claude WRITE coverage claims at all. A search over
# a range must carry a `coverage` object enumerating EVERY unit with a status,
# and every unit marked read must name a FILE THAT EXISTS ON DISK. The summary
# sentence is then computed from that object. Claude cannot narrate having read
# something whose image was never fetched, because the file would not be there.
#
# This works whether or not Claude's self-report is trustworthy, which is the
# only kind of safeguard worth having.
# Units actually opened, read from the append-only log that look.py writes.
try:
    sys.path.insert(0, ROOT)
    from look import opened_units as _ou
    OPENED = _ou()
except Exception:
    OPENED = set()

HEDGE = re.compile(r"\b(essentially|virtually|substantially|broadly|mostly|"
                   r"most of|nearly all|almost all|the rest (are|were) similar|"
                   r"and so on|etc\.?)\b", re.I)

for n in negatives:
    nid = n.get("negative_id", "?")
    blob = " ".join(str(n.get(k) or "") for k in ("where", "result", "folios_read", "what_this_bounds"))
    cov = n.get("coverage")

    # (1) A range claim with no enumeration is not allowed.
    looks_like_range = re.search(r"\b(folios?|pages?|images?|reels?|volumes?)\b.*?\b\d+\s*(?:-|to|through|\u2013)\s*\d+", blob, re.I)
    if looks_like_range and not cov:
        err("COVERAGE", f"{nid}: describes a RANGE of folios/pages but carries no `coverage` "
                        f"enumeration. Every unit in the range must be listed with a status. "
                        f"A prose summary of what was covered is not acceptable.")

    # (2) Hedge words are banned outright in coverage prose.
    m = HEDGE.search(blob)
    if m:
        err("COVERAGE", f"{nid}: uses the hedge word '{m.group(0)}' in a coverage statement. "
                        f"Hedges hide gaps. State the units read and the units not read.")

    # (3) Anything claimed READ must point at a file that exists.
    if cov:
        units = cov.get("units") or {}
        for unit, rec in units.items():
            if not isinstance(rec, dict):
                err("COVERAGE", f"{nid}: unit {unit} is not a record with a status")
                continue
            st = rec.get("status")
            if st not in ("read", "not_read", "not_applicable"):
                err("COVERAGE", f"{nid}: unit {unit} has status {st!r}; must be "
                                f"read / not_read / not_applicable")
            if st == "read":
                # THE LEDGER MUST NOT BE HAND-TYPED.
                # The first version of this gate accepted a hand-written set of
                # "frames viewed". That is Claude reporting again: a frame could
                # be typed in having never been opened, and the check passed
                # because the FILE EXISTED — downloading is not looking.
                # A unit may now only be marked read if look.py logged it.
                if OPENED and str(unit) not in OPENED:
                    err("COVERAGE", f"{nid}: unit {unit} is marked READ but never passed through "
                                    f"look.py — there is no line in read_log.jsonl for it. "
                                    f"Downloading a page is not reading it.")
                ev = rec.get("evidence_file")
                if not ev:
                    err("COVERAGE", f"{nid}: unit {unit} is marked READ but names no evidence_file. "
                                    f"A page is not read unless its image is on disk.")
                elif not any(os.path.exists(os.path.join(p, ev)) for p in SEARCH_DIRS):
                    # A FRESH SESSION HAS THE RECORD BUT NOT THE WORKING IMAGES.
                    # This fired on a cold-start test and would have blocked every
                    # new session from publishing anything. A missing working file
                    # is not evidence the claim is false \u2014 the read_log line is
                    # the claim's support, and it travels with the record.
                    if str(unit) in OPENED:
                        warn("COVERAGE", f"{nid}: unit {unit} cites {ev}, which is not in this "
                                        f"workspace. The read_log line stands; re-download the "
                                        f"volume to re-examine it.")
                    else:
                        err("COVERAGE", f"{nid}: unit {unit} is marked READ citing {ev}, which "
                                       f"does not exist AND has no read_log line. Unsupported.")
        # (4) the declared range must be fully enumerated
        rng = cov.get("range_declared")
        if rng and isinstance(rng, list) and len(rng) == 2:
            lo, hi = rng
            missing = [str(u) for u in range(int(lo), int(hi) + 1) if str(u) not in units]
            if missing:
                err("COVERAGE", f"{nid}: declares the range {lo}-{hi} but {len(missing)} units are "
                                f"not enumerated at all: {missing[:8]}. Every unit must be accounted for.")

# ============================================================================
# A SURNAME READ FROM HANDWRITING MUST BE MAGNIFIED FIRST
# ============================================================================
# On 31 Aug / 1 Sep 2026, three entries in the Mechenried registers were read at
# page scale as BRÜNNER. At 4x they were BRÜCKNER, BRENNER and BRÜCKNERIN —
# three different families, one of them in a different village. A fourth,
# genuinely Brünner, was only distinguishable at 4x as well.
#
# Claude did not magnify by default. A reading produced at page scale FEELS the
# same as a correct one, so nothing prompted a closer look; magnification
# happened only when something else raised doubt, which made the check a matter
# of luck. Derek asked why it had not been done from the start. It should have
# been.
#
# So: any event drawn from a handwritten parish register must record the
# magnification at which the name was read. No magnification, no event.
_HANDWRITTEN = ("matricula", "03159", "03160", "03161", "parish", "pfarrmatrikel",
                "kirchenbuch", "register, folio", "marriage bond", "gravestone", "headstone")
_MAGWORD = re.compile(r"\b(\d+(\.\d+)?x|magnif|zoom|enlarg|4x|5x|6x)\b", re.I)
for e in events:
    if e.get("subject_is_not_a_person"):
        continue
    blob = " ".join(str(e.get(k) or "") for k in ("basis", "source_ids", "note")).lower()
    srcs = " ".join(str(x) for x in (e.get("source_ids") or [])).lower()
    if not any(t in blob or t in srcs for t in _HANDWRITTEN):
        continue
    rb = str(e.get("read_by") or "")
    # A fact resting on a narrative or an index has no image to magnify. It must
    # say so rather than silently pass — the debt is that the document itself
    # was never captured.
    if "NO MAGNIFICATION POSSIBLE" in rb:
        continue
    if not _MAGWORD.search(rb):
        err("MAGNIFY", f"{e['event_id']}: drawn from a handwritten register or stone, but read_by does "
                       f"not record a magnification. Three surnames were misread at page scale on "
                       f"31 Aug 2026. Magnify, then state the factor in read_by.")

# ------------------------------------------- G. QUOTE EDITED WITHOUT RE-READING
# The danger Derek named on 30 Aug 2026: a check can be satisfied by editing the
# DATA instead of verifying the FACT, and the record then looks more verified
# than before. That happened within an hour of integrity.py being written —
# two quotes were widened from memory while read_by still claimed a direct
# image read. Any quote edit must now carry its own re-verification.
for e in events:
    note = norm(e.get("note", ""))
    rb = norm(e.get("read_by", ""))
    if ("quote widened" in note or "quote edited" in note or "quote corrected" in note):
        if "re-verified" not in rb and "reverified" not in rb:
            err("G", f"{e['event_id']}: quote was edited but read_by does not record a re-read "
                     f"of the image — the record claims more verification than was done")

# ------------------------------------------ H. AMBIGUOUS READING PUBLISHED AS FACT
# The wall: a glyph that the source did not capture at a distinguishable
# resolution cannot be resolved by any algorithm. What CAN be enforced is that
# such a reading is never published as if it were settled. Any event whose note
# admits illegibility, a withdrawal, or a competing reading must NOT be graded
# CONFIRMED at a precision finer than the evidence supports.
AMBIG = ("not legible", "illegible", "will not resolve", "withdrawn", "not claimed",
         "uncertain", "two readings", "does not hold", "not securely legible")
# SCOPING NOTE, 30 Aug 2026: the first version of this check fired on E0028,
# where the unresolved glyph is the HOUR of death while the DATE is secure and
# proven by the certificate's own age arithmetic. That was a false positive, and
# shipping it would have made the machine enforce a wrong assumption — the exact
# risk Derek named. The check now fires only when the ambiguity is about the
# DATE itself, and only when the note does not also assert the date is secure.
DATE_WORDS = ("date", "day", "month", "year", "digit")
for e in events:
    blob = norm((e.get("note") or "") + " " + (e.get("basis") or ""))
    if not any(a in blob for a in AMBIG):
        continue
    if not str(e.get("confidence", "")).startswith("CONFIRMED"):
        continue
    if e.get("date_precision") != "day":
        continue
    # which clause carries the ambiguity?
    clauses = [c for c in re.split(r"[.;]", blob) if any(a in c for a in AMBIG)]
    about_date = any(any(w in c for w in DATE_WORDS) for c in clauses)
    date_asserted_secure = "date is secure" in blob or "date is confirmed" in blob
    if about_date and not date_asserted_secure:
        err("H", f"{e['event_id']}: the note says the DATE itself is unresolved, yet the fact is "
                 f"CONFIRMED to the day. Coarsen the precision or drop the grade.")

# --------------------------------------------------- I. ELIDED TRANSCRIPTION
# On 31 Aug 2026 a transcription published "..." over a passage that HAD been
# read — hiding "in Wald ad Parochiam Eydhausen pertinente", a searchable
# location. An ellipsis is honest only when the text was genuinely not read.
# NOTE: `sources` is a dict keyed by id, so iterate its VALUES.
for _src in sources.values():
    _t = _src.get("transcription") or ""
    if "..." in _t and not (_src.get("transcription_note") or ""):
        warn("I", f"{_src['id']}: transcription contains an ellipsis with no note saying why. "
                  f"If the text was read, publish it.")

# ------------------------------- J. CITATION POINTS AT THE WRONG DOCUMENT
# Derek, 31 Aug 2026: "What good are the rules if they can be broken?"
# The rule "a citation without an image is incomplete work" lived only as prose
# in RESUME.md. Nothing enforced it, so on 31 Aug a negative search that had
# examined FOLIO 64 cited the image of FOLIO 97, and a finding drawn from four
# household sheets cited an index page instead. Both pointed at real images —
# just the wrong ones. A wish is not a rule. This makes it one.
FOLIO_RE = re.compile(r"\b(?:folio|fol\.?|page|p\.)\s*(\d{1,3})\b", re.I)

def refs(text):
    return {m.group(1) for m in FOLIO_RE.finditer(text or "")}

def check_citation(kind, ident, claim_text, source_ids):
    claimed = refs(claim_text)
    if not claimed:
        return
    cited = set()
    for sid in source_ids or []:
        s_ = sources.get(sid)
        if not s_:
            continue
        cited |= refs((s_.get("citation") or "") + " " + (s_.get("caption") or ""))
    if cited and not (claimed & cited):
        err("J", f"{kind} {ident}: the text speaks of folio/page {sorted(claimed)} but every cited "
                 f"document is of folio/page {sorted(cited)} — the citation points at the wrong image")

for e in events:
    if e["type"] in ("method_finding", "date_correction", "CORRECTION", "identity_statement"):
        continue                      # these discuss other records by design
    check_citation("event", e["event_id"], e.get("quote"), e.get("source_ids"))
for n in negatives:
    check_citation("negative", n.get("negative_id", "?"), n.get("where"), n.get("source_ids"))

# every cited source must actually have an image on the server
for e in events:
    for sid in e.get("source_ids") or []:
        s_ = sources.get(sid)
        if s_ and not s_.get("on_server"):
            if s_.get("image_pending"):
                # THE ESCAPE HATCH BECAME THE LOOPHOLE.
                # image_pending was added on 31 Aug 2026 to unblock a genuine
                # case: FamilySearch images that could be read but not copied.
                # It was then used ELEVEN times as a way to skip capturing
                # images that COULD have been captured — including a whole NARA
                # file whose pages sit on a public server and were never even
                # attempted. Derek asked why the rule had not held. It had not
                # held because setting one flag turned a hard error into a
                # warning, with nothing checking whether capture was tried.
                #
                # A pending image must now name the ROUTES ATTEMPTED and their
                # errors. "I have not tried" is no longer a passing state.
                routes = str(s_.get("capture_attempted") or "")
                if len(routes) < 40:
                    err("J", f"{e['event_id']}: cites {sid}, marked image_pending WITHOUT a record of "
                             f"capture having been attempted. Set capture_attempted to the routes tried "
                             f"and their exact errors, or capture the image.")
                else:
                    warn("J", f"{e['event_id']}: cites {sid} — read and cited in full; capture attempted "
                              f"and failed. Debt, not error.")
            else:
                err("J", f"{e['event_id']}: cites {sid}, which has no image on the server")
for n in negatives:
    if n.get("source_ids"):
        continue
    if not n.get("negative_id"):
        warn("J", "a legacy negative search carries no image and no id — inherited from the "
                  "Stage-1 extraction, never triaged")
    else:
        err("J", f"negative {n['negative_id']}: records a search with NO image of what was "
                 f"examined. Publish the page that was read.")

# ------------------------------------------ K. EVENT FILED ON THE WRONG PERSON
# 2 Sep 2026: E0208 recorded the death of "Agnes Heinlein" on ahn 331, whose
# person of record is Anna Brünner née Bäulein (E0098, and C035 settled it on
# 31 Aug). Nothing compared the two names. build.py joins by ahn alone, so the
# chart, database.html and the GEDCOM all published Anna dead by June 1777
# while E0070 has her baptising a son on 22 Jan 1780 — and every gate passed.
# An event may only sit on an ahn whose recorded given name appears somewhere
# in the event's own person_name, and a "(chart: ...)" gloss must agree too.
_by_ahn = {}
for _p in persons:
    for _a in _p.get("ahn") or []:
        _by_ahn.setdefault(_a, []).append(_p)

def _fold(name):
    # The clerks write K and C for the same man (E0096 name_note: Kaspar /
    # Caspar / Kaspari). A spelling is not an identity; fold it before comparing.
    return norm(name).replace("c", "k")

def _given(name):
    head = re.split(r"\(|,|\bnee\b|\bnata\b|\bnatae\b|\bgeb\b", _fold(name), maxsplit=1)[0]
    toks = re.findall(r"[a-z]+", head)
    return toks[0] if toks else ""

for e in events:
    a = e.get("person_ahn")
    if a is None or e.get("subject_is_not_a_person") or a not in _by_ahn:
        continue
    ename = _fold(e.get("person_name"))
    recorded = {_given(p["name"]) for p in _by_ahn[a]} - {""}
    of_record = " / ".join(p["name"] for p in _by_ahn[a])
    if recorded and not (recorded & set(re.findall(r"[a-z]+", ename))):
        err("K", f"{e['event_id']}: {e['type']} for '{e['person_name']}' is filed on ahn {a}, "
                 f"whose person of record is {of_record} — the event never names that person")
        continue
    m = re.search(r"chart:\s*([^)]*)", ename)
    if m and recorded and _given(m.group(1)) not in recorded:
        err("K", f"{e['event_id']}: glosses itself '(chart: {m.group(1).strip()})' but ahn {a} "
                 f"on the chart is {of_record}")

# --------------------------------------------------- M. ACTIVE AFTER DEATH
# Check B compares a person's own dates with each other. It never asked whether
# someone recorded dead was afterwards recorded marrying, bearing a child, or
# standing in a household. Either the death is wrong or the identity is.
def _bounds(d):
    d = str(d or "")
    if "/" in d:
        lo, hi = d.split("/", 1)
        return year(lo), year(hi)
    y = year(d)
    return y, y

# Pension claims and court records are left out: a widow's claim is filed on
# the soldier's ahn and is, by nature, made after his death (E0182, E0190).
_ALIVE = ("marriage", "household", "household_member", "residence", "occupation",
          "migration", "military_service", "census", "marital_status")
_dead_by = {}
for e in events:
    if e["type"] in ("death", "burial") and e.get("person_ahn") is not None:
        _hi = _bounds(e.get("date"))[1]
        if _hi and _hi < _dead_by.get(e["person_ahn"], (9999,))[0]:
            _dead_by[e["person_ahn"]] = (_hi, e["event_id"])
for e in events:
    _lo = _bounds(e.get("date"))[0]
    if not _lo:
        continue
    a, sp = e.get("person_ahn"), e.get("spouse_ahn")
    if a in _dead_by and e["type"] in _ALIVE and _lo > _dead_by[a][0]:
        err("M", f"{e['event_id']}: {e['type']} dated {e['date']} on ahn {a}, "
                 f"but {_dead_by[a][1]} has them dead by {_dead_by[a][0]}")
    if sp in _dead_by and _lo > _dead_by[sp][0]:
        err("M", f"{e['event_id']}: {e['type']} dated {e['date']} names ahn {sp} as spouse, "
                 f"but {_dead_by[sp][1]} has them dead by {_dead_by[sp][0]}")
    if a is not None and e["type"] in ("birth", "baptism"):
        for parent, label, slack in ((a * 2, "father", 1), (a * 2 + 1, "mother", 0)):
            if parent in _dead_by and _lo > _dead_by[parent][0] + slack:
                err("M", f"{e['event_id']}: ahn {a} born {e['date']}, but the {label} (ahn {parent}) "
                         f"is dead by {_dead_by[parent][0]} per {_dead_by[parent][1]}")

# --------------------------------------- T. RESUME QUEUES A SETTLED CONFLICT
# The scorecard in RESUME.md is regenerated at every publish. The "Next three
# targets" under it were typed by hand and never were. From 1 to 4 Sep 2026 the
# first target sent every session after Agnes Heinlein's burial, "see C035",
# while conflicts.json had carried C035 as RESOLVED since 31 Aug. Three days of
# Transkribus credits and Opus reads went to a question the record had closed.
# A target that names a settled conflict is a stale instruction; the record
# exists so that stale instructions lose to it, and this makes that mechanical.
_resume = os.path.join(REC, "RESUME.md")
if os.path.exists(_resume):
    _blk = re.search(r"\*\*Next three targets.*?(?=\n---|\n## )",
                     open(_resume, encoding="utf-8").read(), re.S)
    if not _blk:
        err("T", "RESUME.md has no '**Next three targets' block — the queue is missing")
    else:
        _status = {c.get("conflict_id"): str(c.get("status") or "").upper() for c in conflicts}
        for _cid in sorted(set(re.findall(r"\bC\d{3}\b", _blk.group(0)))):
            _st = _status.get(_cid)
            if _st is None:
                err("T", f"RESUME.md targets name {_cid}, which is not in conflicts.json")
            elif any(w in _st for w in ("RESOLVED", "CLOSED", "SETTLED", "EXPLAINED")):
                err("T", f"RESUME.md still queues {_cid} as work, but conflicts.json has it "
                         f"'{_st}' — the queue is stale and the record wins")

# --------------------------------------------------- V. VEINS ARE COVERAGE OBJECTS
# 5 Sep 2026. A "vein" (record/veins.json) is a resource rich enough to exhaust on
# purpose - a parish register series, a family book, a county's marriage books. Its
# sweep is subject to the same law as a negative search: every unit carries a status
# read / not_read / not_applicable; a unit marked read names an evidence file that
# exists; a hedge word in the description fails. Prose like "most of the volume" is
# refused here for the same reason it is refused in negatives.
_vp = os.path.join(REC, "veins.json")
if os.path.exists(_vp):
    try:
        _veins = (json.load(open(_vp, encoding="utf-8")) or {}).get("veins") or []
    except Exception as _e:
        _veins = []
        err("V", f"record/veins.json unreadable: {_e!r}")
    for _v in _veins:
        _vid = _v.get("vein_id", "?")
        _blob = " ".join(str(_v.get(k) or "") for k in ("name", "description", "result", "targets"))
        _m = HEDGE.search(_blob)
        if _m:
            err("V", f"vein {_vid}: uses the hedge word '{_m.group(0)}' - state the units read and the units not read")
        _units = _v.get("units")
        if not isinstance(_units, dict) or not _units:
            err("V", f"vein {_vid}: has no units - a vein is a list of units with a status each, not a description")
            continue
        for _u, _rec in _units.items():
            if not isinstance(_rec, dict) or _rec.get("status") not in ("read", "not_read", "not_applicable"):
                err("V", f"vein {_vid}: unit {_u} has no legal status (read / not_read / not_applicable)")
                continue
            if _rec.get("status") == "read":
                _ev = _rec.get("evidence_file")
                if not _ev:
                    err("V", f"vein {_vid}: unit {_u} is marked READ but names no evidence_file")
                elif not any(os.path.exists(os.path.join(_p, _ev)) for _p in SEARCH_DIRS) and str(_u) not in OPENED:
                    err("V", f"vein {_vid}: unit {_u} is marked READ citing {_ev}, which is not on disk and has no read_log line")

# ------------------------------------------- N / O / P / Q. PROSE MADE INTO CHECKS
# 5 Sep 2026. Derek: "wherever there's prose, hard code it." Four rules that lived
# only in NEXT_SESSION.md / RESUME.md became data with checks (rules/checks/, each
# proven on a planted violation by rules_gate.py). record/policy.json holds every
# number; the checks apply to work registered AFTER the cutoffs there, so the
# record written before the checks existed is grandfathered and listed as debt.
#   N. IDENTITY   a CONFIRMED event citing a document for a person needs an identity
#                 block (record/identities.json): >= 3 facts, >= 1 not a name, each
#                 traceable to a cited source. "Same name is not same person" as code.
#   O. REVIEW     link types and escalation conditions need a second-opinion review;
#                 every new quoted event needs a verifier review; a review that missed
#                 its planted decoy is VOID (record/reviews.json).
#   P. ROUTE LOG  every new document carries route_id + captured, and the route in
#                 record/routes_log.jsonl was written BEFORE the capture (rule 10b).
#   Q. READERS    a new handwritten reading names engine targets with passing runs by
#                 every required reader (policy: cowork-opus + cowork-fable).
#   L. CUTOFF LOCK the cutoffs above are set once (tools/set_gate_cutoffs.py, at integration)
#                 and never move while the gates are in use: any identity block, review or
#                 route dated before cutoffs.set_on means the cutoff was moved to skip a gate.
#   R. NEGATIVES  a "not there" is computed from controlled STRONG reads that provably cover
#                 every unit (engine runs with geometry); Sonnet/OCR passes only ever "scan";
#                 the result must begin with the computed verdict; categorical phrases are
#                 refused unless STRONG; every negative lists what would reopen it. Derek,
#                 5 Sep 2026: a cheap model's wrong "nothing here" must never close a lead.
sys.path.insert(0, os.path.join(ROOT, "rules", "checks"))
try:
    import check_identity as _ci, check_review as _cr, check_route_log as _cl, check_reader_policy as _cq, check_cutoff_lock as _ck, check_negatives as _cn
    _pol_path = os.path.join(REC, "policy.json")
    if not os.path.exists(_pol_path):
        err("N", "record/policy.json is missing - the judgement gates have no numbers to apply")
    else:
        _pol = json.load(open(_pol_path, encoding="utf-8"))
        _ids = json.load(open(os.path.join(REC, "identities.json"), encoding="utf-8")) if os.path.exists(os.path.join(REC, "identities.json")) else []
        _rvs = json.load(open(os.path.join(REC, "reviews.json"), encoding="utf-8")) if os.path.exists(os.path.join(REC, "reviews.json")) else []
        _rds = json.load(open(os.path.join(REC, "readings.json"), encoding="utf-8")) if os.path.exists(os.path.join(REC, "readings.json")) else []
        _src_list = list(sources.values())
        for _x in _ck.evaluate(_pol, _ids, _rvs, _ck._routes(os.path.join(ROOT, (_pol.get("routes") or {}).get("log", "record/routes_log.jsonl")))):
            err("L", _x)
        _errs, _thin, _cov = _ci.evaluate(events, _ids, _src_list, _pol)
        for _x in _errs:
            err("N", _x)
        _errs, _notes, _covby, _flag = _cr.evaluate(events, _rvs, _rds, conflicts, _ids, _src_list, _pol, ROOT)
        for _x in _notes:
            warn("O", _x)
        for _x in _errs:
            err("O", _x)
        _routes = _cl.load_routes(os.path.join(ROOT, (_pol.get("routes") or {}).get("log", "record/routes_log.jsonl")))
        _errs, _oks = _cl.evaluate(_src_list, _routes, _pol)
        for _x in _errs:
            err("P", _x)
        _runs_p = os.path.join(ROOT, "scratch", "vision_test", "engine", "runs.json")
        _runs = json.load(open(_runs_p, encoding="utf-8")) if os.path.exists(_runs_p) else []
        if not _runs:
            warn("Q", "engine ledger (scratch/vision_test/engine/runs.json) not in this workspace - reader policy cannot be checked here")
        _errs, _oks = _cq.evaluate(_rds, _runs, _pol)
        for _x in _errs:
            err("Q", _x)
        _errs, _warns, _nstr = _cn.evaluate(negatives, _runs, _pol)
        _errs += _cn.evaluate_event_claims(events, negatives, _pol)   # absence claims hidden in events
        for _x in _warns:
            warn("R", _x)
        for _x in _errs:
            err("R", _x)
except Exception as _e:  # a check that dies is not a check that passed (rule 20)
    err("N", f"the judgement gates CRASHED: {_e!r}")

# -------------------------------------------------------- S. ID LEDGER SANITY
# 19 Sep 2026: a session minted "the next two free" ids for two people and got
# P0195/P0196 — ids record/idmap.json had already assigned to ahn 98 and ahn 99,
# the only two slots the queue ledger has ever recorded as FILLED. The same edit
# wound "next" back from 200 to 197, so the next three mints would have re-issued
# the ids of three more charted people. Nothing caught it: build.py's stability
# checks compare the idmap against a snapshot of the same file in the same run,
# and nothing here looked at ids at all. The record carried the wrong parents for
# six days while the published site looked perfect, because build.py re-derives
# ids from by_ahn before rendering. These invariants reference no prior run.
try:
    _im = json.load(open(f"{REC}/idmap.json", encoding="utf-8"))
    _issued = {}
    for _scope, _m in (("ahn", _im.get("by_ahn", {})), ("label", _im.get("by_label", {}))):
        for _k, _v in _m.items():
            _issued.setdefault(_v, []).append((_scope, _k))
    if _issued:
        _hi = max(int(v[1:]) for v in _issued if re.fullmatch(r"P\d+", v))
        if int(_im.get("next", 0)) <= _hi:
            err("S", f"idmap next={_im.get('next')} but P{_hi:04d} is already issued — "
                     f"the next person minted takes a live person's id (set next to {_hi + 1})")
        _name_of = {str(a): (p.get("name") or "") for p in persons for a in (p.get("ahn") or [])}
        for _pid, _where in sorted(_issued.items()):
            _ahns = [k for s, k in _where if s == "ahn"]
            if len(_ahns) > 1:
                err("S", f"id {_pid} is assigned to ahn {' and ahn '.join(sorted(_ahns))} "
                         f"— one id cannot be two chart people")
            if not _ahns or len(_where) == 1:
                continue
            _owner = _name_of.get(_ahns[0], "")
            _ot = set(re.findall(r"\w+", _owner.lower()))
            for _scope, _k in _where:
                if _scope == "label" and _ot and not (set(re.findall(r"\w+", _k.lower())) & _ot):
                    err("S", f"id {_pid} is ahn {_ahns[0]} ({_owner!r}) but by_label also points "
                             f"{_k!r} at it — the two names share no word, so this is a collision")
    # the record's own father_id/mother_id must agree with the id ledger, or the
    # record says something different from what the site publishes.
    _ba = _im.get("by_ahn", {})
    for _p in persons:
        if not _p.get("ahn"):
            continue
        _a = _p["ahn"][0]
        for _side, _slot in (("father_id", _a * 2), ("mother_id", _a * 2 + 1)):
            _held, _canon = _p.get(_side), _ba.get(str(_slot))
            if _held and _canon and _held != _canon and str(_held).startswith("P"):
                err("S", f"ahn {_a} ({_p.get('name')!r}) records {_side}={_held}, but ahn {_slot} "
                         f"is {_canon} — {_held} is "
                         f"{_name_of.get(next((k for k, v in _ba.items() if v == _held), ''), 'someone else')!r}")
        if (_p.get("id") or "").startswith("P") and _p["id"] != _ba.get(str(_a)):
            err("S", f"ahn {_a} ({_p.get('name')!r}) stores id {_p['id']} but the ledger says "
                     f"{_ba.get(str(_a))} — a stored id that disagrees with by_ahn is ignored "
                     f"by build.py and silently misleads every reader of the record")
except Exception as _e:
    err("S", f"the id-ledger check CRASHED: {_e!r}")

# ------------------------------------- X. EXHAUSTION (publish.py's Check T)
# 30 Sep 2026 (session 61a66725). publish.py refuses a disputed reading on a
# document above the cutoff that carries no `exhausted` block
# (rules/checks/check_exhaustion.py), but this file - the check sessions run
# DURING the work since 17 Sep - never ran it: twelve readings registered on
# 30 Sep passed here with 0 hard errors and would have failed the next publish
# 8-14 minutes in. Same module, same verdict, seconds instead of minutes.
# (Letter X because this file already uses T for a different check.)
try:
    import check_exhaustion as _cx
    _rp = os.path.join(REC, "readings.json")
    for _x in _cx.evaluate(json.load(open(_rp, encoding="utf-8")) if os.path.exists(_rp) else []):
        err("X", "publish Check T - " + _x)
except Exception as _e:  # a check that dies is not a check that passed (rule 20)
    err("X", f"the exhaustion check CRASHED: {_e!r}")

# ------------------------------------------------------------------ REPORT
print("INTEGRITY — judgement checks")
print(f"  events {len(events)} · persons {len(persons)} · conflicts {len(conflicts)}")
print(f"  hard errors : {len(errors)}")
for x in errors:
    print("   ", x)
print(f"  warnings    : {len(warnings)}")
for x in warnings[:25]:
    print("   ", x)
if len(warnings) > 25:
    print(f"    ... and {len(warnings) - 25} more")
print()
print(f"  UNCORROBORATED CONFIRMED FACTS: {len(single)} of "
      f"{sum(1 for e in events if str(e.get('confidence','')).startswith('CONFIRMED'))} "
      f"— each rests on one document with nothing agreeing with it.")
sys.exit(1 if errors else 0)
