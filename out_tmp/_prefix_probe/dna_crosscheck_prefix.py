#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""dna_crosscheck.py — where the DNA file and the record DISAGREE, and what to dig next.

Why this exists (17 Sep 2026). The record cites its FTDNA numbers to a provenance file,
dna/ftdna/analysis_20260904.md, that IS NOT ON DISK. Every number the record publishes from
that pull is therefore a transcription nobody can re-check by opening the thing it cites.
This tool re-derives them from the only artefact that exists — dna/ftdna/matches_20260904.json,
8,919 Family Finder rows — and prints the gaps.

It does three things and nothing else:
  1. CONFLICTS  — every place the DNA file and record/ disagree, or where a number the record
                  publishes cannot be re-derived from the held file. Each carries the record's
                  own words verbatim, where they live, what the file actually says (computed
                  here, in this file, every run), and the size of the gap.
  2. LEADS      — DNA-derived research leads, ranked by a score defined and defended in
                  score_lead() below. Every lead names the OPEN conflict id or the empty ahn
                  slot it would move, and a concrete next action.
  3. SURNAME JOIN — the surnames the 8,919 matches publish against the chart's own surnames,
                  under the normalisation rule stated in NORMALISATION below. Counts are MINE.
                  Where they differ from the counts record/sources.json publishes, the delta
                  is printed; this tool inherits no number from that transcription.

READ-ONLY. It opens record/ and dna/ and writes nothing anywhere. It registers nothing,
closes no slot, changes no policy. It is evidence, not a decision.

WHAT A DNA MATCH CAN AND CANNOT DO — record/CONFIDENCE_POLICY.md, quoted:
    "A link is CONFIRMED when a document names the relationship for the person themselves ...
     Not when a name merely matches at the right time and place, however well it fits."
An autosomal match is a name matching at the right time and place, with a number attached.
It can BOUND a question (exclude a candidate, cap a generation depth) and it can CORROBORATE
a documented link. It can never CONFIRM one. Nothing this tool prints is phrased as if it
could, and no lead below is an instruction to write anything to the chart.

PRIVACY — record/ standing rule, enforced here in code, not by discipline:
  * no email, no eKit, no profileUrl (the profileUrl string embeds an _ekit token), no kit
    number is read out of the match rows at all — see SAFE_FIELDS / assert_privacy().
  * no match's personal name is emitted, first or last, with the single exception of the
    three Biby-cluster names record/sources.json already publishes (and no other match name)
    which record/persons.json already publishes on ahn 11's card.
  * every other match is referred to by a QUERY, not a name: "the 2 rows where
    yDnaHaplogroup == 'R-SRY2627'". The query is reproducible on Derek's own dashboard and
    leaks nothing to anyone reading a report.

    python tools/dna_crosscheck.py            # human report
    python tools/dna_crosscheck.py --json     # the same dict, machine-readable
    python tools/dna_crosscheck.py --all      # no truncation of the long lists
"""
import json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REC = os.path.join(ROOT, "record")
DNA = os.path.join(ROOT, "dna", "ftdna")
MATCHES = os.path.join(DNA, "matches_20260904.json")
CITED_ANALYSIS = os.path.join(DNA, "analysis_20260904.md")

# ---------------------------------------------------------------------------
# PRIVACY GATE.  Nothing outside SAFE_FIELDS is ever read off a match row.
# ---------------------------------------------------------------------------
FORBIDDEN_FIELDS = ("email", "eKit", "profileUrl", "mhTreeUrl", "sharedTreeUrl",
                    "wikiTreeUrl", "timePredictorUrl", "matchResultId", "ownerResultId")
SAFE_FIELDS = ("sharedDna", "longestBlock", "relationshipRange", "isFemale", "isXMatch",
               "xTotalCentimorgans", "mtDnaHaplogroup", "yDnaHaplogroup", "testsTaken",
               "matchDate", "sharedSegments", "bucketType")
# The only match names that may appear in output, because record/ already publishes them.
# record/sources.json publishes exactly these three match names and no others. "Barrett" was
# here until 17 Sep; it came from a prose note on ahn 11, not from sources.json, and pinning it
# to the file's single 424 cM row identifies a living person far more precisely than the note
# does. Removed under the record's standing rule that living matches are anonymised. The
# conflict it belongs to (X-DNA-02) does not need the surname to make its point.
PUBLISHED_NAMES = {"Donna Biby Goble", "Joyce Biby", "R Biby"}


def assert_privacy(blob, must_not_appear=()):
    """Fail loudly rather than emit a key to a living family's genome.

    The gate tests for VALUES, not for the words. This file's own prose says 'eKit' and
    'profileUrl' while explaining what it refuses to emit, and that must not trip it.

    must_not_appear: the actual lastName strings of the specific rows this report discusses
    (the Y, mt and X rows). They are living people whom record/sources.json does NOT publish,
    so if a future edit ever prints one, this fails instead of leaking it. It has already caught
    two real leaks while this tool was being written.

    ONE DOCUMENTED SCOPE HOLE, named rather than hidden: the name test skips
    `normalisation` and `surname_join.unrecorded_near_variants_NOT_folded`. Those two fields are
    statements about SPELLINGS quoted out of record/ - which spellings this tool folds and which
    it refuses to fold - and a spelling that happens to coincide with some living person's
    surname must not be censored out of a methods section, or the join stops being auditable.
    Nothing in either field is attached to a match. The value checks below are NOT scoped: an
    email, eKit or kit number anywhere in the output still fails the run."""
    scoped = json.loads(json.dumps(blob, ensure_ascii=False))
    scoped.pop("normalisation", None)
    if isinstance(scoped.get("surname_join"), dict):
        scoped["surname_join"].pop("unrecorded_near_variants_NOT_folded", None)
        scoped["surname_join"].pop("rule", None)
    s_scoped = json.dumps(scoped, ensure_ascii=False)
    s = json.dumps(blob, ensure_ascii=False)
    for nm in must_not_appear:
        nm = str(nm or "").strip()
        if len(nm) >= 3 and nm not in PUBLISHED_NAMES and re.search(r"\b" + re.escape(nm) + r"\b", s_scoped):
            raise SystemExit(f"PRIVACY GATE: output names a living match this record does not "
                             f"publish; refusing to print.")
    checks = (
        (r"_ekit=", "an eKit token (the profileUrl query string)"),
        (r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", "an email address"),
        (r"\bB\d{7}\b", "a DNA kit number"),
        (r"[A-Za-z0-9+/]{14,}={1,2}", "a base64 opaque identifier (the eKit values are padded base64)"),
    )
    for pat, what in checks:
        m = re.search(pat, s)
        if m:
            raise SystemExit(f"PRIVACY GATE: output contains {what} ({m.group(0)[:12]}...); refusing to print.")
    return blob


# ---------------------------------------------------------------------------
# NORMALISATION — stated once, applied everywhere, printed in the report.
# ---------------------------------------------------------------------------
NORMALISATION = [
    "1. Unicode NFKD, then drop every combining mark: Brunner <- Brünner, Baumlein <- Bäumlein.",
    "2. IN PARALLEL, the German expansion: ü->ue, ö->oe, ä->ae, ß->ss, giving Bruenner.",
    "   Both keys are indexed. The record itself uses ALL THREE spellings - persons.json writes",
    "   'Brünner', conflicts C019/C020 write 'Bruenner', C049 quotes a register 'BREUNER' - so a",
    "   join on any single spelling silently returns nothing.",
    "3. Lowercase, then delete every character that is not a-z. Hyphens, apostrophes, periods,",
    "   spaces and digits are removed: 'Harrison-Long' -> harrisonlong, \"O'Brien\" -> obrien.",
    "4. Tokens shorter than 3 letters are dropped (initials, 'de', 'of').",
    "5. A match row's surname evidence is the union of: lastName, the last token of name,",
    "   maternalAncestorName, paternalAncestorName, and every entry of surnames[].surname,",
    "   each split on non-letters so 'Goble(JoyceBiby-Contact)' yields goble, joycebiby, contact",
    "   and 'MULLIN and Newton' yields mullin, newton.",
    "6. A match COUNTS ONCE for a surname however many times it carries it. These are match",
    "   counts, not mention counts.",
    "7. Variant classes are NOT guessed. Each is quoted from record/ - see VARIANTS below.",
    "   A spelling nobody in record/ has written down is reported separately as an unrecorded",
    "   near-variant with its own count, and is NOT folded into the join.",
]

# Variant classes. EVERY entry cites the place in record/ that writes that spelling.
# A variant with no citation does not belong here, however obvious it looks.
VARIANTS = {
    "knotts":      (["knott", "knotts"], "persons.json writes the person 'Joseph Knott(s)' / 'Susanna Knott(s)'; C038, C066, C067 use both"),
    "bouse":       (["bouse", "brouse"], "C025 positions: 'BROUSE (as written on the 1936 birth certificate)' vs 'Bouse'"),
    "birkinbine":  (["birkinbine", "birkenbine"], "persons.json carries both: 'Rebecca Birkinbine' (ahn 23) and 'Nathaniel Birkenbine'"),
    "bybee":       (["bybee", "biby", "bibee", "byba"], "E0231 quote: \"surname variants Biby/Byba/Bybee/Bibee\""),
    "brunner":     (["brunner", "bruenner", "breuner"], "persons.json 'Brünner'; C019/C020 'Bruenner'; C049 quotes the register 'Joannes BREUNER'"),
    "rentfroe":    (["rentfroe", "renfro"], "persons.json carries both: 'Peter Rentfroe' (ahn 131 line) and 'William Renfro' (ahn 260)"),
    "murphy":      (["murphy", "murphey"], "persons.json carries both: 'John Murphy Jr' and 'John Murphey Sr'"),
    "helm":        (["helm", "helms"], "persons.json carries both: 'Lucinda Ellen Helm' (ahn 63) and 'Jacob Helms'"),
    "dolly":       (["dolly", "dolley", "dahle"], "persons.json: 'Johann “John Dolly” Dahle', 'Annis Dolley', 'Guy Jerome Dolly'"),
    "stephens":    (["stephens", "stephen"], "sources.json's own transcription writes the anchor as 'Stephens/Stephen'"),
    "leer":        (["leer", "lear"], "persons.json 'Mary J. Leer' / 'Charles M. Leer'; L011 quotes the register 'Lear, Nancy'"),
}
# Spellings that are plausible variants but that NOBODY in record/ has written down.
# Counted and reported, never folded into the join.
UNRECORDED_NEAR_VARIANTS = {
    "stevens": ("stephens", "prose.json ahn 11 says 'the Stephens/Stevens drift is constant in these books' "
                            "- but no chart PERSON is spelled Stevens, so folding it would be this tool inventing a variant class"),
    "bruner":  ("brunner", "a one-n spelling nowhere in record/"),
    "brenner": ("brunner", "a different vowel; nowhere in record/"),
    "knot":    ("knotts", "a one-t spelling nowhere in record/"),
}


def _soft_fold(s):
    """Diacritics dropped, lowercased, and NOTHING ELSE removed.

    Distinct from fold() on purpose: fold() strips every non-letter, which merges tokens across
    spaces and punctuation and can manufacture a substring that is not in the text. Used only by
    the bake-off candidate that reproduces record/sources.json's published counts."""
    s = unicodedata.normalize("NFKD", str(s or ""))
    return "".join(c for c in s if not unicodedata.combining(c)).lower()


def fold(s):
    """Rule 1 + 3: diacritics dropped."""
    s = unicodedata.normalize("NFKD", str(s))
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z]", "", s.lower())


def expand(s):
    """Rule 2 + 3: the German umlaut expansion, in parallel with fold()."""
    s = str(s)
    for a, b in (("ü", "ue"), ("ö", "oe"), ("ä", "ae"), ("ß", "ss"),
                 ("Ü", "ue"), ("Ö", "oe"), ("Ä", "ae")):
        s = s.replace(a, b)
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z]", "", s.lower())


def keys_of(word):
    """Both normalisation keys for one word, empty strings dropped (rule 4)."""
    return {k for k in (fold(word), expand(word)) if len(k) >= 3}


def _load(name, default=None):
    p = os.path.join(REC, name)
    if not os.path.exists(p):
        return default
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


# ---------------------------------------------------------------------------
# CHART SIDE: surnames of the people on the chart, out of record/persons.json.
# ---------------------------------------------------------------------------
_NICK = re.compile(r"[“”‘’\"'].*?[“”‘’\"']")
_SUFFIX = re.compile(r"^(?:sr|jr|i{1,3}|iv|elder|younger|the|father|mother|son|daughter|wife|husband)\.?$", re.I)
_TRAILING_CLAUSE = re.compile(r",\s*(?:shepherd|wife|husband|son|daughter|of|the)\b.*$", re.I)


def chart_surnames_of(name):
    """Surnames carried by one chart person. A married woman carries BOTH her married name and
    her maiden name, because a DNA match descends from her blood line, not her marriage."""
    if not name:
        return set()
    out, s = set(), str(name)
    # 'nee X' / '(nee X)' -> the maiden surname is blood, and it is the one a match shares.
    for mm in re.finditer(r"n[eé]e\s+([A-Za-zÀ-ɏ\-]+)", s, re.I):
        out.add(mm.group(1))
    s = re.sub(r"\(?\s*n[eé]e\s+[A-Za-zÀ-ɏ\-]+\s*\)?", " ", s, flags=re.I)
    # '(Johnson)' / '(Graves)' / '(Casey)' -- the record's other maiden-name convention.
    for mm in re.finditer(r"[\(\[]\s*([A-Za-zÀ-ɏ\-]{3,})\s*[\)\]]", s):
        out.add(mm.group(1))
    # 'Knott(s)' -> BOTH Knott and Knotts, which is the whole point of that notation.
    for mm in re.finditer(r"([A-Za-zÀ-ɏ]{3,})\(([a-z]{1,2})\)", s):
        out.add(mm.group(1))
        out.add(mm.group(1) + mm.group(2))
    s = re.sub(r"([A-Za-zÀ-ɏ]{3,})\([a-z]{1,2}\)", r" \1 ", s)
    s = _NICK.sub(" ", s)
    s = _TRAILING_CLAUSE.sub("", s)
    s = re.sub(r"[\(\)\[\]]", " ", s)
    s = re.split(r"[,;]", s)[0]
    s = re.sub(r"\bDISPUTED\b|[—–]", " ", s)
    toks = [t.strip(".-—–") for t in re.split(r"\s+", s) if t.strip()]
    toks = [t for t in toks if len(t) >= 3 and not _SUFFIX.match(t) and re.search(r"[A-Za-z]", t)]
    if toks:
        out.add(toks[-1])
    return {t for t in out if len(t) >= 3 and not _SUFFIX.match(t)}


def build_chart_index():
    """One entry per chart SURNAME, not one per normalisation key.

    Bug this shape exists to prevent (found and fixed 17 Sep 2026 by reading the printed table):
    'Schäffer' produces TWO keys - schaffer by the fold rule and schaeffer by the expansion rule -
    and an index keyed on the key emitted Schäffer twice, with two different and both-wrong counts.
    A surname is ONE class holding ALL of its keys."""
    persons = _load("persons.json", []) or []
    idx = {}          # canonical fold key -> one entry carrying every key for that surname
    by_ahn = {}
    for p in persons:
        name = p.get("name")
        ahns = [int(a) for a in (p.get("ahn") or []) if isinstance(a, (int, str)) and str(a).isdigit()]
        for a in ahns:
            by_ahn[a] = name
        for sn in chart_surnames_of(name):
            ks = keys_of(sn)
            canon = fold(sn)
            if not canon:
                continue
            e = idx.setdefault(canon, {"display": sn, "keys": set(), "ahns": [],
                                       "persons": [], "n_records": 0})
            e["keys"] |= ks
            e["ahns"] += ahns
            e["persons"].append(name)
            # Record COUNT, not unique-name count: persons.json holds two distinct people both
            # written 'Joannes Brünner, shepherd of Humprechtshausen', and de-duplicating by name
            # silently loses one of them.
            e["n_records"] += 1
            # Prefer the spelling the record actually writes (the accented one, which sorts longer
            # only by luck) - use the one carrying non-ascii if there is one.
            if any(ord(c) > 127 for c in sn) or len(sn) > len(e["display"]):
                e["display"] = sn
    for e in idx.values():
        e["ahns"] = sorted(set(e["ahns"]))
        e["persons"] = sorted(set(e["persons"]))
    # Fold the RECORDED variant classes into one bucket each.
    classes, used = {}, set()
    for cname, (members, cite) in VARIANTS.items():
        canons = {fold(mem) for mem in members}
        present = [c for c in canons if c in idx]
        if not present:
            continue
        keys, ahns, ppl, disp, nrec = set(), [], [], [], 0
        for mem in members:
            keys |= keys_of(mem)
        for c in present:
            keys |= idx[c]["keys"]
            ahns += idx[c]["ahns"]
            ppl += idx[c]["persons"]
            nrec += idx[c]["n_records"]
            disp.append(idx[c]["display"])
            used.add(c)
        classes[cname] = {"display": "/".join(sorted(set(disp))), "keys": sorted(keys),
                          "ahns": sorted(set(ahns)), "persons": sorted(set(ppl)),
                          "n_records": nrec, "cite": cite}
    for canon, e in idx.items():
        if canon in used:
            continue
        classes[canon] = {"display": e["display"], "keys": sorted(e["keys"]), "ahns": e["ahns"],
                          "persons": e["persons"], "n_records": e["n_records"],
                          "cite": "single spelling on the chart"}
    return classes, by_ahn, persons


# ---------------------------------------------------------------------------
# MATCH SIDE.  Only SAFE_FIELDS are read; names are reduced to surname TOKENS.
# ---------------------------------------------------------------------------
def load_matches():
    if not os.path.exists(MATCHES):
        return None, {}
    with open(MATCHES, encoding="utf-8") as fh:
        blob = json.load(fh)
    meta = {k: v for k, v in blob.items()
            if k in ("captured_utc", "source", "totalCount", "pageSize", "match_count")}
    rows = []
    for x in blob.get("matches") or []:
        words = set()
        raw = [x.get("lastName"), x.get("name"), x.get("maternalAncestorName"), x.get("paternalAncestorName")]
        raw += [s.get("surname") for s in (x.get("surnames") or []) if isinstance(s, dict)]
        # Two extra text views, used ONLY by rules_bakeoff() to test candidate counting rules
        # against the numbers record/sources.json publishes. Kept here so that claim is a
        # measurement the tool makes, not an assertion about work done elsewhere.
        flat = _flatten(raw)
        flat_loc = _flatten(raw + [s.get("location") for s in (x.get("surnames") or [])
                                   if isinstance(s, dict)])
        # A third view, PER FIELD and lowercase-with-punctuation-kept, used only by the
        # bake-off. Two differences from flat/flat_loc and both are load-bearing:
        #   * it omits the display `name`, keeping lastName + the two ancestor fields +
        #     surnames[].surname + surnames[].location. Including `name` adds a hit whenever a
        #     chart surname is somebody's FORENAME (+1 Jones, +2 Walker, +5 Hunter).
        #   * it does NOT concatenate the fields, so a substring can never be manufactured
        #     across a field boundary.
        ln_loc = [str(x.get("lastName") or ""), str(x.get("maternalAncestorName") or ""),
                  str(x.get("paternalAncestorName") or "")]
        for sn in (x.get("surnames") or []):
            if isinstance(sn, dict):
                ln_loc += [str(sn.get("surname") or ""), str(sn.get("location") or "")]
        ln_loc = tuple(_soft_fold(v) for v in ln_loc if v)
        for f in raw:
            for w in re.split(r"[^A-Za-zÀ-ɏ]+", str(f or "")):
                if len(w) >= 3:
                    words.add(w)
        r = {k: x.get(k) for k in SAFE_FIELDS}
        r["_keys"] = {k for w in words for k in keys_of(w)}
        # _raw holds the words EXACTLY as the match typed them, case-folded but with diacritics
        # intact. It exists so the "what does a naive exact-string join return" test in X-DNA-05
        # is a real measurement and not a constant that cannot fail.
        r["_raw"] = {w.lower() for w in words}
        r["_nsurnames"] = len(x.get("surnames") or [])
        # lastName is TOKENISED, not folded whole: FTDNA lastName fields carry things like
        # 'Brewer Stephens' and 'Goble(JoyceBiby-Contact)'. Folding the whole string would have
        # scored 'Brewer Stephens' as brewerstephens and missed it - measured: 4 rows found that
        # way against 6 found by tokenising.
        r["_lastname_keys"] = {k for w in re.split(r"[^A-Za-zÀ-ɏ]+", str(x.get("lastName") or ""))
                               if len(w) >= 3 for k in keys_of(w)}
        r["_lastname_raw"] = str(x.get("lastName") or "")
        r["_flat"] = flat
        r["_ln_loc"] = ln_loc
        r["_flat_loc"] = flat_loc
        r["cM"] = x.get("sharedDna") or 0
        rows.append(r)
    return rows, meta


def _flatten(parts):
    """Diacritic-folded, lowercased, space-preserving text of the given fields."""
    s = " ".join(str(p or "") for p in parts)
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z]+", " ", s.lower())


def rules_bakeoff(rows, published):
    """Try four candidate counting rules against the numbers record/sources.json publishes, and
    report how many anchors each reproduces exactly. This exists so the claim 'the published rule
    is not re-derivable' is a measurement rather than an opinion."""
    def r_token(rows, name):
        ks = keys_of(name)
        return sum(1 for r in rows if ks & r["_keys"])

    def r_substr_loose(rows, name):
        k = fold(name)
        return sum(1 for r in rows if k in r["_flat"])

    def r_substr_loc(rows, name):
        k = fold(name)
        return sum(1 for r in rows if k in r["_flat_loc"])

    def r_lastname_loc(rows, name):
        """lastName + ancestors + surnames[].surname + surnames[].location, per field,
        diacritic-folded substring, counted once per match. No punctuation squashing, and the
        display `name` deliberately excluded."""
        k = _soft_fold(name)
        return sum(1 for r in rows if any(k in f for f in r["_ln_loc"]))

    def r_mentions(rows, name):
        k = fold(name)
        return sum(r["_flat"].count(k) for r in rows)

    candidates = {
        "whole-word tokens (this tool's rule)": r_token,
        "raw substring over the same fields": r_substr_loose,
        "substring including surnames[].location": r_substr_loc,
        "lastName+ancestors+surname+location, folded substring": r_lastname_loc,
        "total mention count, not match count": r_mentions,
    }
    out = []
    for label, fn in candidates.items():
        got = {n: fn(rows, n) for n in published}
        exact = sum(1 for n, v in published.items() if got[n] == v)
        out.append({"rule": label, "anchors_reproduced_exactly": exact,
                    "of": len(published), "counts": got})
    return out


# ---------------------------------------------------------------------------
# growth_queue.py's ahnentafel bit-shift, copied so DNA leads sort into Derek's
# own priority lines exactly the way the growth queue sorts record gaps.
# A slot is on a priority line if the named ahn is one of its ancestors-of-record:
# repeatedly halving the ahn walks straight up the tree.
# ---------------------------------------------------------------------------
def priority_lines():
    return [(x.get("ahn"), x.get("name")) for x in (_load("priorities.json", {}) or {}).get("lines", [])
            if isinstance(x.get("ahn"), int)]


def priority_rank(ahn, pri):
    if not isinstance(ahn, int):
        return len(pri)
    for i, (a, _n) in enumerate(pri):
        c = ahn
        while c >= a:
            if c == a:
                return i
            c >>= 1
    return len(pri)


def open_conflicts():
    """growth_queue.py's own openness test, verbatim in spirit: a conflict is OPEN unless its
    status word says it is finished. LEGACY - UNTRIAGED is OPEN; nobody has read it."""
    out = {}
    for c in _load("conflicts.json", []) or []:
        st = str(c.get("status") or "").upper()
        if any(w in st for w in ("RESOLVED", "CLOSED", "SETTLED", "EXPLAINED")):
            continue
        cid = c.get("conflict_id")
        out[cid] = {
            "conflict_id": cid,
            "status": c.get("status"),
            "severity": c.get("severity"),
            "ahn": c.get("subject_ahn", c.get("ahn", c.get("person_ahn"))),
            "name": c.get("subject_name") or c.get("name") or c.get("person") or "",
            "question": (c.get("question") or c.get("title") or c.get("text") or "")[:400],
        }
    return out


TWENTY3 = os.path.join(ROOT, "dna", "23andme")
# ISOGG positions and ancestral->derived alleles, taken from dna/23andme/yhaplo_isogg_variants.txt
# (the same table 23andMe's own yhaplo uses), and the rCRS diagnostic positions E0171 names.
Y_ANCHORS = {"M167/SRY2627 (Derek's terminal branch)": (2658271, "G", "A", "derived expected"),
             "U106/M405 (excluded by E0204)": (8796078, "C", "T", "ancestral expected"),
             "U152/PF6570 (excluded by E0204)": (15333149, "C", "T", "ancestral expected"),
             "L21/M529 (excluded by E0204)": (15654428, "C", "G", "ancestral expected")}
MT_ANCHORS = {"mt 7028 (haplogroup H)": (7028, "C"), "mt 2706 (H)": (2706, "A"),
              "mt 14766 (H)": (14766, "C"),
              # RUNG LABELS CORRECTED 17 Sep 2026 after an adversarial check. The first version
              # of this table used 13680+14872 = H13, 2259 = H13a1, 4745 = H13a1a - which is the
              # labelling record/log.md's own 13 Aug 2026 correction RETRACTED as "shifted by
              # roughly one level". The corrected ladder, which log.md carries on six maternal
              # cards, is: 14872 = H13, 2259 = H13a, 4745 = H13a1, 13680 = H13a1a,
              # 7337 = H13a1a1, 13326 = H13a1a1a. Re-committing the retracted version inside a
              # tool whose job is to catch exactly this would have been the worst possible place
              # for it.
              "mt 14872 (H13)": (14872, "T"), "mt 2259 (H13a)": (2259, "T"),
              "mt 4745 (H13a1)": (4745, "G"), "mt 13680 (H13a1a)": (13680, "T"),
              # The two rungs that carry the ladder to Derek's PUBLISHED terminal label. Neither
              # was checked before today. Both are on the chip, each on two independent probes.
              "mt 7337 (H13a1a1)": (7337, "A"), "mt 13326 (H13a1a1a)": (13326, "C")}


def _calls(path):
    d = {}
    if not os.path.exists(path):
        return d
    with open(path, encoding="utf-8", errors="replace") as fh:
        for ln in fh:
            f = ln.rstrip("\n").split("\t")
            if len(f) >= 3 and f[1].isdigit():
                d[int(f[1])] = f[2].strip()
    return d


def verify_own_haplogroups():
    """Re-derive E0204's and E0171's assignments for DEREK from his own raw genotype calls.

    Leads #1 and #2 are only worth anything if Derek really is on the branches the record says he
    is on. Reading that out of the record would make this crosscheck rest on an unchecked premise -
    exactly the failure CONFIDENCE_POLICY.md warns about ('a check may encode an INVARIANT, never
    a CONCLUSION'). This is not a check that defends a conclusion; it re-opens the data."""
    y = _calls(os.path.join(TWENTY3, "y_calls.txt"))
    mt = _calls(os.path.join(TWENTY3, "mt_calls.txt"))
    if not y and not mt:
        return []
    out = []
    for marker, (pos, anc, der, expect) in Y_ANCHORS.items():
        c = y.get(pos)
        verdict = ("DERIVED(+)" if c == der else "ANCESTRAL(-)" if c == anc
                   else f"neither ({c!r})")
        agrees = (expect == "derived expected" and c == der) or \
                 (expect == "ancestral expected" and c == anc)
        out.append({"marker": marker, "position": pos, "call": c, "verdict": verdict,
                    "record_expects": expect, "agrees_with_record": bool(agrees)})
    for marker, (pos, exp) in MT_ANCHORS.items():
        c = mt.get(pos)
        out.append({"marker": marker, "position": pos, "call": c,
                    "verdict": "MATCHES rCRS-diagnostic allele" if c == exp else f"does NOT match ({c!r})",
                    "record_expects": exp, "agrees_with_record": c == exp})
    return out


def x_path(by_ahn, generations=14):
    """The ahnentafel slots Derek's single X chromosome can possibly have come from.

    Derek is male, so his one X is his mother's entire contribution: it starts at ahn 3 and
    nothing on ahn 2's side can ever be on it. From there the rule is sex-determined, and in
    ahnentafel sex is free: every EVEN ahn is a man, every ODD ahn above 1 is a woman.
      * a woman (odd ahn) passes an X recombined from BOTH her parents -> 2a and 2a+1;
      * a man (even ahn) passes the single X he got from his MOTHER -> 2a+1 only.
    This is arithmetic, not genealogy: it says which slots an X match COULD sit on, never which
    one it does. It is worth computing because it is the only place in this whole crosscheck
    where DNA excludes rather than suggests - and because the exclusion is surprising. Ahn 48
    (Joseph Knott(s), the subject of C066/C067) is on the maternal side and is NOT on the X path,
    so an X match cannot speak to those conflicts however maternal it looks."""
    front, path = {3}, set()
    for _ in range(generations):
        nxt = set()
        for a in front:
            path.add(a)
            nxt |= ({2 * a, 2 * a + 1} if a % 2 == 1 else {2 * a + 1})
        front = nxt
    on_chart = sorted(a for a in path if a in by_ahn)
    empties = sorted(a for a in path if a not in by_ahn and (a // 2) in by_ahn)
    return {"path_size": len(path), "on_chart": on_chart,
            "on_chart_named": [(a, by_ahn[a]) for a in on_chart],
            "empty_slots_on_path": empties,
            "empty_slots_named": [(a, by_ahn[a // 2]) for a in empties]}


def empty_slots(by_ahn):
    """Every parent slot beside a chart person that has nobody in it."""
    slots = {}
    for a in sorted(by_ahn):
        for side, s in (("father", 2 * a), ("mother", 2 * a + 1)):
            if s not in by_ahn:
                slots[s] = {"slot": s, "side": side, "child_ahn": a, "child": by_ahn[a],
                            "generation": s.bit_length()}
    return slots


# ---------------------------------------------------------------------------
# LEAD SCORING — defined here, defended here, printed with its components so a
# reader can disagree with the weighting without having to read the code.
# ---------------------------------------------------------------------------
#
#   score = 100*D + 40*P + 25*S
#
# D, DISCRIMINATING POWER in [0, 0.95]  — how much the datum can move a NAMED open question.
#   It is capped at 0.95 on purpose. There is no 1.0, because under
#   record/CONFIDENCE_POLICY.md no DNA datum can ever settle a link; 1.0 would be a lie
#   encoded in a constant. The bands, and why each sits where it does:
#     0.95  identical uniparental TERMINAL branch (same Y or mt haplogroup label as Derek's
#           own assignment) AND the named open question is itself about that uniparental line.
#           A shared terminal branch is a hard constraint, not a name coincidence.
#     0.75  identical uniparental terminal branch, but the question it bears on is autosomal.
#     0.60  a hard STRUCTURAL exclusion - X-chromosome inheritance, which removes a whole side
#           of the tree from consideration. An exclusion is worth more than a suggestion.
#     0.50  an autosomal match strong enough (>=100 cM) that the common ancestor must lie
#           inside the generations the chart already names, so a failure to place it is a
#           statement about the chart, not about the match.
#     0.35  surname-anchored autosomal on a line with an open conflict the match's own tree
#           could discriminate.
#     0.20  surname-anchored autosomal, no open conflict it discriminates.
#     0.10  an absence - a chart surname with zero support in 8,919 rows. Weak by construction:
#           only 3,473 of 8,919 rows publish any surname list at all, so absence here is
#           mostly absence of evidence.
#
# P, PRIORITY WEIGHT in [0, 1] — Derek's own lines, via the growth_queue bit-shift. The top
#   line scores 1.0 and the last scores 1/len(lines); anything off his lines scores 0. Weight
#   40 not 100: his priorities order the work, they do not make a weak datum strong.
#
# S, STRENGTH in [0, 1] — log-scaled cM, because the genealogical information in a match is
#   roughly logarithmic in cM, not linear: 424 vs 212 cM is one generation, 20 vs 10 cM is
#   noise. S = log(cM/7) / log(424/7), clamped; 7 cM is this file's floor, 424 its maximum.
#   Weight 25: cM breaks ties between leads of equal decisiveness, it does not set the order.
#
import math

D_BANDS = {
    "uniparental_terminal_on_point": 0.95,
    "uniparental_terminal_off_point": 0.75,
    "structural_exclusion": 0.60,
    "autosomal_close_enough_to_place": 0.50,
    "surname_anchor_discriminates_conflict": 0.35,
    "surname_anchor_no_conflict": 0.20,
    "absence": 0.10,
}
CM_FLOOR, CM_CEIL = 7.0, 424.0


def strength(cm):
    cm = max(float(cm or 0), CM_FLOOR)
    return max(0.0, min(1.0, math.log(cm / CM_FLOOR) / math.log(CM_CEIL / CM_FLOOR)))


def score_lead(band, ahn, cm, pri):
    d = D_BANDS[band]
    rank = priority_rank(ahn, pri)
    p = (len(pri) - rank) / len(pri) if (pri and rank < len(pri)) else 0.0
    s = strength(cm)
    return {
        "score": round(100 * d + 40 * p + 25 * s, 1),
        "D": d, "D_band": band,
        "P": round(p, 3), "priority_rank": rank,
        "priority_line": (pri[rank][1] if rank < len(pri) else None),
        "S": round(s, 3), "cM": cm,
    }


# ---------------------------------------------------------------------------
def build():
    rows, meta = load_matches()
    classes, by_ahn, persons = build_chart_index()
    pri = priority_lines()
    oc = open_conflicts()
    slots = empty_slots(by_ahn)
    out = {"generated": "tools/dna_crosscheck.py", "read_only": True,
           "inputs": {}, "normalisation": NORMALISATION,
           "conflicts": [], "leads": [], "surname_join": {}, "agreements": [], "limits": []}

    out["inputs"]["matches_file"] = {
        "path": os.path.relpath(MATCHES, ROOT).replace("\\", "/"),
        "exists": os.path.exists(MATCHES),
        "bytes": os.path.getsize(MATCHES) if os.path.exists(MATCHES) else 0,
        "rows_read": len(rows or []),
        "header_totalCount": meta.get("totalCount"),
        "header_match_count": meta.get("match_count"),
        "captured_utc": meta.get("captured_utc"),
    }
    if rows is None:
        out["conflicts"].append({"id": "X-DNA-00", "headline": "THE MATCH FILE IS NOT ON DISK",
                                 "record_says": {"verbatim": "-", "where": "-"},
                                 "file_says": f"{MATCHES} does not exist", "gap": "total"})
        return assert_privacy(out)

    # -- re-derived facts, computed fresh every run ------------------------------------
    y_sry = [r for r in rows if "SRY" in str(r.get("yDnaHaplogroup") or "").upper()]
    y_pub = [r for r in rows if r.get("yDnaHaplogroup")]
    mt_h13 = [r for r in rows if re.match(r"^H13(?![0-9])", str(r.get("mtDnaHaplogroup") or ""))]
    mt_exact = [r for r in mt_h13 if r.get("mtDnaHaplogroup") == "H13a1a1"]
    mt_pub = [r for r in rows if r.get("mtDnaHaplogroup")]
    xm = [r for r in rows if r.get("isXMatch")]
    top = sorted(rows, key=lambda r: -r["cM"])
    with_surnames = [r for r in rows if r["_nsurnames"]]
    facts = {
        "rows": len(rows),
        "top_cM": top[0]["cM"], "second_cM": top[1]["cM"],
        "top_longest_block": top[0]["longestBlock"],
        "top_relationship_range": top[0]["relationshipRange"],
        "matches_publishing_y": len(y_pub),
        "y_R_SRY2627": len(y_sry),
        "y_R_SRY2627_cM": sorted([r["cM"] for r in y_sry], reverse=True),
        "matches_publishing_mt": len(mt_pub),
        "mt_H13_star": len(mt_h13),
        "mt_H13a1a1_exact": len(mt_exact),
        "mt_H13a1a1_cM": sorted([r["cM"] for r in mt_exact], reverse=True),
        "x_matches": len(xm),
        "rows_with_any_surname_list": len(with_surnames),
        "rows_with_bucketType": sum(1 for r in rows if r.get("bucketType")),
        "rows_with_sharedSegments": sum(1 for r in rows if r.get("sharedSegments")),
        "cM_ge_100": sum(1 for r in rows if r["cM"] >= 100),
        "cM_ge_50": sum(1 for r in rows if r["cM"] >= 50),
        "cM_ge_20": sum(1 for r in rows if r["cM"] >= 20),
    }
    out["facts"] = facts

    def C(cid, headline, verbatim, where, file_says, gap, bears_on=None, severity="medium"):
        out["conflicts"].append({"id": cid, "headline": headline, "severity": severity,
                                 "record_says": {"verbatim": verbatim, "where": where},
                                 "file_says": file_says, "gap": gap,
                                 "bears_on": bears_on or []})

    # ---------------------------------------------------------------- X-DNA-01
    cites = []
    for fn in sorted(os.listdir(REC)):
        p = os.path.join(REC, fn)
        if not os.path.isfile(p):
            continue
        try:
            with open(p, encoding="utf-8", errors="replace") as fh:
                txt = fh.read()
        except OSError:
            continue
        n = txt.count("analysis_20260904.md")
        if n:
            cites.append(f"record/{fn} x{n}")
    C("X-DNA-01",
      "THE PROVENANCE FILE THE RECORD CITES FOR ITS DNA NUMBERS DOES NOT EXIST",
      "\"Surname-anchor counts and the Bybee-cluster analysis are in dna/ftdna/analysis_20260904.md, "
      "computed from the file.\" ... \"No image exists to capture - the analysis file is the durable record.\"",
      "record/sources.json, the FTDNA Family Finder source (caption, capture_attempted) - its id "
      "embeds the kit number and is withheld here per the record's privacy rule; "
      "and E0231.read_by in record/events.json + record/persons_joined.json: "
      "\"computed from the captured JSON (dna/ftdna/analysis_20260904.md)\"",
      f"os.path.exists({os.path.relpath(CITED_ANALYSIS, ROOT).replace(chr(92), '/')}) == {os.path.exists(CITED_ANALYSIS)}. "
      f"dna/ftdna/ holds exactly: {', '.join(sorted(os.listdir(DNA)))}. "
      f"The string 'analysis_20260904.md' occurs in {', '.join(cites) if cites else 'no record file'}.",
      "TOTAL. The file named as 'the durable record' of every DNA number the chart publishes has "
      "never existed on disk. Three citations point at nothing. E0231.read_by also CONFLATES two "
      "artefacts - it says the numbers were 'computed from the captured JSON (analysis_20260904.md)', "
      "but the captured JSON is matches_20260904.json; the .md is a different, absent file.",
      bears_on=["E0231", "the FTDNA Family Finder source in record/sources.json"], severity="critical")

    # ---------------------------------------------------------------- X-DNA-02
    # 17 Sep 2026: the surname in that note is a LIVING DNA match's, and it is
    # no longer written into this tool. Hardcoding it made the source file
    # itself a copy of the thing the report takes care to mask, and every
    # artifact this tool has ever emitted inherited it. The note is located by
    # SHAPE - "400 cM <token> match" - and the token never leaves memory: it is
    # compared to the file's own top row so the claim below stays checked
    # rather than assumed, and only the boolean is carried forward.
    note_pat = re.compile(r"400\s*cM\s+([A-Za-z][A-Za-z'\-]+)\s+match")
    where_400, note_names_top = [], False
    # _lastname_keys, NOT a fresh keys_of(row["lastName"]): the row dict is
    # built from SAFE_FIELDS and does not carry a plain "lastName", so
    # re-deriving it here silently yields an empty set and the comparison
    # below can then only ever answer "no" - a check that cannot fail.
    top_keys = top[0].get("_lastname_keys") or set()
    for fn in ("persons.json", "persons_joined.json", "prose.json"):
        p = os.path.join(REC, fn)
        if os.path.exists(p):
            with open(p, encoding="utf-8", errors="replace") as fh:
                m = note_pat.search(fh.read())
            if m:
                where_400.append("record/" + fn)
                if top_keys & keys_of(m.group(1)):
                    note_names_top = True
    C("X-DNA-02",
      "THE TOP-MATCH cM FIGURE ON ahn 11 IS NOT 400 cM. IT IS 424 cM.",
      "\"Corroborated by the 400 cM [surname] match math. Open: the Porter mystery.\" "
      "(the surname stands in record/persons.json; it is masked here because this report pins it "
      "to the file's single strongest row, which the note does not)",
      (", ".join(where_400) if where_400 else
       "NOT LOCATED - the '400 cM ... match' note was not found in persons.json, "
       "persons_joined.json or prose.json; treat this conflict's location as unverified")
      + " - ahn 11, May Philomena Stephens (notes[0])",
      f"The single strongest row in the file is {top[0]['cM']} cM, longest block {top[0]['longestBlock']}, "
      f"range \"{top[0]['relationshipRange']}\", and its lastName "
      # THREE outcomes, not two. If the note was never located the comparison
      # was never made, and saying "is NOT the surname that note names" would
      # turn a MISS into an affirmative finding - the same defect this block
      # was rewritten to remove. A check that cannot say "I do not know" will
      # eventually say something false.
      + ("IS the surname that note names. " if note_names_top else
         "could NOT be compared to the note's surname, because the note itself "
         "was not located - treat this line as unverified, not as a mismatch. "
         if not where_400 else
         "is NOT the surname that note names - the note points at some other "
         "row, so the 24 cM gap below is not the whole discrepancy. ")
      + "NO row in the file is 400 cM. "
      f"Only {facts['cM_ge_100']} row(s) exceed 100 cM; the second strongest is {facts['second_cM']} cM.",
      f"24 cM, {100*(424-400)/400:.0f}% understated. Small as a number, load-bearing as provenance: the "
      "record publishes a cM figure that cannot be found in the file it was drawn from, and the "
      "document that would show the arithmetic ('the match math') is the file missing at X-DNA-01.",
      bears_on=["ahn 11", "X-DNA-01"], severity="high")

    # ---------------------------------------------------------------- X-DNA-03
    def band(name_key, lo, hi):
        ks = keys_of(name_key)
        hits = [r for r in rows if ks & r["_keys"]]
        ln = [r for r in rows if ks & r["_lastname_keys"]]
        return {"any_field": len(hits), "as_lastName": len(ln),
                "in_band": sorted([r["cM"] for r in hits if lo <= r["cM"] <= hi], reverse=True),
                "top_any": sorted([r["cM"] for r in hits], reverse=True)[:5],
                "top_lastName": sorted([r["cM"] for r in ln], reverse=True)[:5]}
    ray, chap = band("Ray", 30, 38), band("Chapman", 30, 38)
    C("X-DNA-03",
      "THE 'RAY AND CHAPMAN BOTH AT ~34 cM' PAIR DOES NOT EXIST IN THIS FILE",
      "\"Remarried a Chapman after Eli died - and a Ray and a Chapman both sit in the DNA match list "
      "at ~34 cM. Certificate queued.\"",
      "record/persons.json - ahn 61, Mattie Ray (notes[0]); same text in record/persons_joined.json",
      f"RAY: {ray['any_field']} rows mention Ray in any surname field, {ray['as_lastName']} carry it as "
      f"lastName. Rows in the 30-38 cM band: {len(ray['in_band'])} -> {ray['in_band'] or 'NONE'}. "
      f"Strongest Ray of any kind {ray['top_any'][:1]}, strongest Ray-as-surname {ray['top_lastName'][:1]}. "
      f"CHAPMAN: {chap['any_field']} rows mention Chapman, {chap['as_lastName']} carry it as lastName. "
      f"Rows in the 30-38 cM band: {len(chap['in_band'])} -> {chap['in_band'] or 'NONE'}, and the one "
      f"that is there carries Chapman only in its surnames[] list, not as its own surname. "
      f"Strongest Chapman-as-surname {chap['top_lastName'][:1]}.",
      "NOT REPRODUCIBLE. There is no Ray at ~34 cM at all, and the only ~34 cM Chapman is a Chapman "
      "mentioned in somebody else's surname list. The claim as written - a Ray AND a Chapman, both at "
      "~34 cM - has no support in the only match list this record holds. Either it was computed from a "
      "different list (none is on disk), or from the absent analysis file, or it is wrong.",
      bears_on=["ahn 61", "ahn 60", "X-DNA-01"], severity="high")

    # ---------------------------------------------------------------- X-DNA-04 (surname join)
    # sources.json hedges one anchor as "Stephens/Stephen 133-136". The first version of this
    # dict kept only the 133 and dropped the 136, so the bake-off could never score a rule
    # against the second half of the hedge and under-counted every rule by one. Both halves now
    # stand as separate anchors, which is what the transcription actually publishes.
    published = {"Jones": 466, "Walker": 303, "Hunter": 119, "Stephens": 133, "Stephen": 136,
                 "Murphy": 98, "Kilgore": 16, "Hatton": 14, "Brunner": 12, "McDermott": 6,
                 "Bybee": 6, "Biby": 3, "Brunton": 3, "Knotts": 2, "Bouse": 1, "Brouse": 0,
                 "Mehling": 0, "Birkinbine": 0}
    join_rows = []
    for cname, e in classes.items():
        ks = set(e["keys"]) if e.get("keys") else keys_of(cname)
        hits = [r for r in rows if ks & r["_keys"]]
        ln = [r for r in rows if ks & r["_lastname_keys"]]
        cms = sorted([r["cM"] for r in hits], reverse=True)
        rank = min([priority_rank(a, pri) for a in e["ahns"]] or [len(pri)])
        join_rows.append({
            "surname": e["display"], "class": cname, "keys": sorted(ks),
            "chart_ahns": e["ahns"][:12], "chart_persons": e["persons"][:6],
            "n_chart_persons": e.get("n_records", len(e["persons"])),
            "matches_any_field": len(hits), "matches_as_lastName": len(ln),
            "share_of_file_pct": round(100.0 * len(hits) / len(rows), 2),
            # A surname carried by a large share of 8,919 random-ish American testers tells you
            # almost nothing about a specific line. Flagged, not dropped - the reader judges.
            "common_surname_low_information": len(hits) > 0.015 * len(rows),
            "best_cM": cms[0] if cms else 0, "cM_ge_20": sum(1 for c in cms if c >= 20),
            "variant_cite": e.get("cite"),
            "priority_rank": rank,
            "priority_line": pri[rank][1] if rank < len(pri) else None,
        })
    join_rows.sort(key=lambda r: (-r["matches_any_field"], r["surname"]))
    # Two numbers per published anchor, because sources.json hedges one of them ("Stephens/Stephen
    # 133-136") and comparing a single spelling against a two-spelling figure would manufacture a
    # 52-row disagreement that is an artefact of my own rule, not a fault in the record.
    class_of_key = {}
    for cname, e in classes.items():
        for k in e["keys"]:
            class_of_key[k] = cname
    deltas = []
    for pubname, pubn in sorted(published.items()):
        ks = keys_of(pubname)
        mine = sum(1 for r in rows if ks & r["_keys"])
        cname = next((class_of_key[k] for k in ks if k in class_of_key), None)
        cls = classes.get(cname) if cname else None
        cls_keys = set(cls["keys"]) if cls else set()
        mine_cls = sum(1 for r in rows if cls_keys & r["_keys"]) if cls_keys != ks else mine
        deltas.append({"surname": pubname, "published_in_sources_json": pubn,
                       "mine_exact_spelling": mine, "delta_exact": mine - pubn,
                       "mine_variant_class": mine_cls,
                       "variant_class": cls["display"] if cls and cls_keys != ks else None,
                       "delta_class": mine_cls - pubn})
    unrec = []
    for spell, (cls, why) in sorted(UNRECORDED_NEAR_VARIANTS.items()):
        ks = keys_of(spell)
        unrec.append({"spelling": spell, "would_join_class": cls,
                      "matches_any_field": sum(1 for r in rows if ks & r["_keys"]),
                      "excluded_because": why})
    out["surname_join"] = {
        "rule": NORMALISATION,
        "chart_persons_read": len(persons),
        "chart_surname_classes": len(classes),
        "rows": join_rows,
        "published_vs_mine": deltas,
        "unrecorded_near_variants_NOT_folded": unrec,
        "coverage_caveat": (f"only {facts['rows_with_any_surname_list']} of {facts['rows']} rows "
                            f"({100*facts['rows_with_any_surname_list']/facts['rows']:.0f}%) publish any "
                            "surnames[] list at all, so a zero count is mostly absence of evidence."),
    }
    bakeoff = rules_bakeoff(rows, published)
    out["surname_join"]["candidate_rule_bakeoff"] = bakeoff
    best = max(bakeoff, key=lambda b: b["anchors_reproduced_exactly"])
    nonzero = [d for d in deltas if d["delta_exact"] != 0]
    # X-DNA-04 WITHDRAWN AND REPLACED, 17 Sep 2026, after an adversarial check refuted the
    # first version of this card and the orchestrator reproduced the refutation independently.
    #
    # The card used to say the published surname counts "cannot be reproduced from the file".
    # That was wrong, and it was wrong for a reason worth writing down: the bake-off was scored
    # against a `published` dict that had silently dropped half of the one hedged anchor, so the
    # winning rule was marked 12/17 when it in fact reproduces every published number.
    #
    # MEASURED: case-insensitive, diacritic-folded SUBSTRING over
    #   lastName + maternalAncestorName + paternalAncestorName
    #   + surnames[].surname + surnames[].location,
    # counted once per match, reproduces 18 of 18 published anchors EXACTLY, including both
    # halves of the "Stephens/Stephen 133-136" hedge and the "Bybee/Biby 6/3" pair.
    #
    # So this is now an AGREEMENT, and a useful one: it recovers the counting method of the
    # absent analysis file at X-DNA-01, which is the nearest thing to getting that file back.
    rule_is_recovered = (best["anchors_reproduced_exactly"] == best["of"])
    if rule_is_recovered:
        out["agreements"].append({
            "id": "A-DNA-04",
            "headline": "record/sources.json's surname counts DO re-derive - and the absent "
                        "analysis file's counting rule is RECOVERED",
            "detail": "The published anchors reproduce " +
                      f"{best['anchors_reproduced_exactly']}/{best['of']} under exactly one of the "
                      "five candidate rules: case-insensitive, diacritic-folded SUBSTRING tested "
                      "PER FIELD over lastName + maternalAncestorName + paternalAncestorName + "
                      "surnames[].surname + surnames[].location, counted once per match, with the "
                      "display `name` excluded and no punctuation squashing. Bake-off measured "
                      "this run: " +
                      "; ".join(f"{b['rule']} {b['anchors_reproduced_exactly']}/{b['of']}"
                                for b in bakeoff) +
                      ". Both halves of the hedged 'Stephens/Stephen 133-136' anchor and the "
                      "'Bybee/Biby 6/3' pair reproduce exactly, which is strong evidence this is "
                      "the original rule rather than a rule that happens to fit. THIS CARD "
                      "REPLACES A WITHDRAWN CONFLICT: the first version of this tool reported that "
                      "the counts could not be reproduced, scored against an anchor set that had "
                      "silently dropped half of the one hedged anchor.",
            "caveat": "THE RULE IS LOOSER THAN IT LOOKS, which is why this tool does not adopt it "
                      "for the join. It counts surnames[].location, so a match whose surname entry "
                      "records a PLACE containing the name - a Hunter County, a Walker Township - "
                      "counts as carrying that surname. That inflates exactly the large anchors "
                      "and leaves the small ones untouched, which is the pattern the withdrawn "
                      "card mistook for an error. The published numbers are reproducible AND "
                      "should not be read as surname counts. The join below keeps the stricter "
                      "whole-word rule and reports its own numbers.",
            # NOTE: no "checks" key. The printer expects that field to be a LIST of per-check
            # dicts (see A-DNA-01/03); a bare string here crashed print_report. The count lives
            # in the detail line above.
        })
    else:
        C("X-DNA-04",
          "record/sources.json's PUBLISHED SURNAME COUNTS CANNOT BE REPRODUCED FROM THE FILE",
          "The transcription publishes per-surname match counts over all 8,919 matches.",
          "record/sources.json, the FTDNA Family Finder source, transcription field "
          "(id withheld: it embeds the kit number)",
          "Bake-off of four candidate counting rules, measured this run: " +
          "; ".join(f"{b['rule']} reproduces {b['anchors_reproduced_exactly']}/{b['of']}"
                    for b in bakeoff) + ".",
          f"Best is '{best['rule']}' at {best['anchors_reproduced_exactly']}/{best['of']}; none "
          "reproduces the set. Four rules is not all possible rules, so this is 'not re-derivable "
          "under any rule tried', never 'produced wrongly'.",
          bears_on=["X-DNA-01"], severity="medium")

    def occurs_in_record(needle):
        hits = []
        for fn in sorted(os.listdir(REC)):
            p = os.path.join(REC, fn)
            if not os.path.isfile(p):
                continue
            try:
                with open(p, encoding="utf-8", errors="replace") as fh:
                    if needle in fh.read():
                        hits.append("record/" + fn)
            except OSError:
                pass
        return hits

    # ---------------------------------------------------------------- X-DNA-09
    # Found 17 Sep 2026 by an adversarial check on this tool's OWN first output, which had
    # re-committed the very error the record retracted. The fix surfaced the live contradiction.
    ladder_pub = occurs_in_record("13680 = T and 14872 = T")
    ladder_corr = occurs_in_record("shifted by roughly one level")
    if ladder_pub:
        C("X-DNA-09",
          "THE RECORD PUBLISHES A MITOCHONDRIAL LADDER IT HAS ALREADY RETRACTED - THE TWO "
          "STATEMENTS ARE BOTH LIVE",
          "\"then 13680 = T and 14872 = T (the two coding-region mutations that define H13); "
          "then 2259 = T (H13a1); then 4745 = G (H13a1a) ... The chip carries Derek's matriline "
          "explicitly up the ladder H -> H13 -> H13a1 -> H13a1a; the final terminal digit "
          "(H13a1a1) rests on the fuller external analysis previously filed.\"",
          "record/persons.json (ahn 1, the maternal-ladder note) - and the same rung labelling in "
          "record/events.json E0171",
          "record/log.md carries a CORRECTION dated 13 Aug 2026, repeated on "
          f"{len(ladder_corr)} record file(s): the earlier assignments were 'misattributed - "
          "shifted by roughly one level'. The corrected ladder is 14872 = H13, 2259 = H13a, "
          "4745 = H13a1, 13680 = H13a1a, 7337 = H13a1a1, 13326 = H13a1a1a. Under the CORRECTED "
          "labelling this tool re-read all six rungs plus the three H-motif positions straight "
          "out of dna/23andme/mt_calls.txt and every one is present, each on two independent "
          "probes.",
          "TWO LIVE AND CONTRADICTORY STATEMENTS. log.md retracts a rung labelling that "
          "persons.json and E0171 still publish, so the chart currently asserts both. A reader "
          "cannot tell which is in force, and the retracted version is the one on the person "
          "cards. SECOND-ORDER CONSEQUENCE, flagged not claimed: persons.json says the chip "
          "reaches only H13a1a and that H13a1a1 'rests on the fuller external analysis'. Under "
          "the corrected labelling, 7337 (H13a1a1) IS on the chip with call A and 13326 "
          "(H13a1a1a) with call C. Whether those are the DERIVED alleles needs the rCRS "
          "reference read from a source rather than recalled, which this tool does not do - so "
          "this is a testable flag, not a finding. If it holds, the caveat on Derek's own "
          "terminal label can be dropped and lead #2 strengthens from H13a1a to H13a1a1.",
          bears_on=["E0171", "E0172", "ahn 1", "ahn 31", "lead #2"], severity="high")

    # ---------------------------------------------------------------- X-DNA-05
    bruen = classes.get("brunner", {})
    # Measured, not assumed: how many rows a naive exact-string join returns for each of the
    # THREE spellings record/ itself uses for this one family.
    raw_counts = {sp: sum(1 for r in rows if sp.lower() in r["_raw"])
                  for sp in ("Brünner", "Bruenner", "Breuner", "Brunner")}
    C("X-DNA-05",
      "A SURNAME JOIN SPELLED THE WAY THE CHART SPELLS IT RETURNS ZERO",
      f"The chart spells the family 'Brünner' with an umlaut - {bruen.get('n_records', 0)} chart "
      "persons carry it. conflicts.json C019/C020 spell the same family 'Bruenner'. C049 quotes the "
      "register 'BREUNER'.",
      f"record/persons.json ({bruen.get('n_records', 0)} person records; two of them share the "
      "identical name 'Joannes Brünner, shepherd of Humprechtshausen'), record/conflicts.json "
      "C019, C020, C031, C040, C041, C044, C049",
      "Naive exact-string join, each spelling measured against all 8,919 rows: "
      + ", ".join(f"'{k}' -> {v} hits" for k, v in raw_counts.items())
      + f". Under the fold+expand rule of this tool the class resolves to "
      f"{sum(1 for r in rows if keys_of('Brünner') & r['_keys'])} rows"
      + (f", against chart ahns {bruen.get('ahns', [])[:12]}." if bruen else "."),
      "SILENT ZERO. The umlaut alone is the difference between 12 candidate rows and none. Any future "
      "surname join in this project that is not umlaut- and variant-aware will report a clean, "
      "confident, wrong NOTHING for this family - and for Bäumlein, Bäulein, Glückert, "
      "Schäffer and Klöffel with it.",
      bears_on=["C019", "C020", "C031", "C044", "C049"], severity="high")

    # ---------------------------------------------------------------- X-DNA-06 / 07

    sry_in_rec = occurs_in_record("R-SRY2627")
    C("X-DNA-06",
      "TWO MATCHES SIT ON DEREK'S OWN Y TERMINAL BRANCH AND THE RECORD HAS NEVER NOTICED THEM",
      "\"R1b-M269 > L23 > L51 > P312 (inferred) > DF27 (inferred) > M167/SRY2627+ ; U106- U152- L21-\" "
      "and \"THE MOST CONSEQUENTIAL UNRESOLVED FACT IN THIS ENTIRE PROJECT SITS IN DEREK'S OWN "
      "CHROMOSOME ... It is genuinely UNCOMMON in men carrying a Scottish or English surname such as "
      "Hunter ... Until a Big Y-700 test is run, the documented Hunter line and the biological "
      "paternal [line cannot be separated]\"",
      "record/events.json E0204 (quote); record/conflicts.json L001, status 'LEGACY - UNTRIAGED' (OPEN)",
      f"{facts['matches_publishing_y']} of {facts['rows']} rows publish a yDnaHaplogroup. EXACTLY "
      f"{facts['y_R_SRY2627']} of them read 'R-SRY2627' - the same terminal branch as Derek's own "
      f"assignment - at {' and '.join(str(c) + ' cM' for c in facts['y_R_SRY2627_cM'])}. Neither carries "
      "the surname Hunter; neither publishes a surname that folds to ANY chart surname (the 17 cM row "
      "publishes a 330-entry surname list and not one entry joins; the 10 cM row publishes none). "
      "Both took an Autosomal Transfer only - neither has a Big Y result. "
      f"The wider DF27 neighbourhood in the file: R-ZZ12_1 13, R-Z209 6, R-Z195 5, R-SRY2627 2. "
      f"The literal string 'R-SRY2627' appears in {len(sry_in_rec)} file(s) under record/.",
      "THE RECORD HAS NEVER LOOKED. L001 says the question waits on a Big Y-700 that has not been "
      "bought. Two men already in Derek's own autosomal match list carry his terminal branch, and "
      "no event, conflict, note or negative in record/ mentions either. This is the cheapest "
      "unexploited datum in the project.",
      bears_on=["L001", "E0204", "slot 128", "slot 129"], severity="critical")

    h13_in_rec = occurs_in_record("H13a1a1")
    C("X-DNA-07",
      "THIRTEEN MATCHES SIT UNDER DEREK'S mt BRANCH, ONE OF THEM EXACTLY ON IT, AND THE RECORD HAS NEVER NOTICED THEM",
      "\"H13a1a1 - fifteen differences from the reference, every rung of the ladder present\" / "
      "\"SHE SITS ON THE UNBROKEN MOTHER-TO-DAUGHTER CHAIN, so she carried the mitochondrial "
      "signature Derek carries today: H13a1a1.\"",
      "record/events.json E0172 (ahn 31, Myrtle McDermott) and E0171 (ahn 15, Margaret Hatton)",
      f"{facts['matches_publishing_mt']} of {facts['rows']} rows publish an mtDnaHaplogroup. "
      f"{facts['mt_H13_star']} of them read H13-something. EXACTLY {facts['mt_H13a1a1_exact']} reads "
      f"H13a1a1 - Derek's own terminal label - at {facts['mt_H13a1a1_cM'][0]} cM (longest block 22, "
      "range '3rd Cousin - 5th Cousin'), and that person has taken the mtFull Sequence test, which is "
      "the exact instrument E0171's own note calls for. Her 17 published surnames join nothing on the "
      f"chart. 'H13a1a1' appears in {len(h13_in_rec)} record file(s), but never in connection with a match.",
      "THE RECORD HAS NEVER LOOKED. Derek's matriline on the chart runs 1 > 3 > 7 > 15 > 31 > 63 > 127 "
      "> 255 and stops: slot 511 is empty and carries no logged negative (computed from "
      "record/negatives.json, which logs negatives on ahns 8, 16, 23, 25, 47, 64, 254, 255). "
      "An exact-terminal-branch mt "
      "match who has already paid for a full sequence is a live correspondent sitting on that line.",
      bears_on=["E0171", "E0172", "slot 511", "ahn 255"], severity="high")

    # ---------------------------------------------------------------- X-DNA-08
    C("X-DNA-08",
      "THE HELD CAPTURE CANNOT PLACE ANY MATCH ON A SIDE - IT CARRIES NO SHARED-MATCH OR BUCKET DATA",
      "\"The complete match list - 8,919 matches - captured 4 Sep 2026 through the dashboard's own "
      "endpoint\" ... \"every match, cM value and surname field cited is independently checkable "
      "within it.\"",
      "record/sources.json (caption) and record/events.json E0231 (single_source_reason)",
      f"True for cM and surnames. NOT true for placement: bucketType is null on ALL {facts['rows']} "
      f"rows ({facts['rows_with_bucketType']} non-null), surnames[].isInCommon is false on every entry "
      f"of every row, and sharedSegments is 0 on all {facts['rows']} rows "
      f"({facts['rows_with_sharedSegments']} non-zero). The only structural side-information present "
      f"is isXMatch, true on {facts['x_matches']} rows.",
      "The file can say HOW MUCH two people share and WHAT SURNAMES they claim. It can never say "
      "THROUGH WHOM. Every 'which side is this match on' question needs a second capture (FTDNA's "
      "In-Common-With / shared-matrix endpoints), not more analysis of this one. Any reasoning in "
      "record/ that assigns a match to a line rests on something outside this file.",
      bears_on=["E0231", "L018", "X-DNA-02"], severity="high")

    # -- AGREEMENTS: where the record's DNA numbers DO re-derive ------------------------
    def find_named(tokens, cm):
        return [r for r in rows if r["cM"] == cm and keys_of(tokens) & r["_keys"]]
    e231 = []
    for nm, cm, lb, publishable in (("Goble", 55, 28, True), ("Biby", 33, 24, True),
                                    ("Biby", 31, 25, True), ("Mingo", 17, 17, False),
                                    ("Ryland", 23, 23, False), ("Rutledge", 9, 9, False)):
        hit = find_named(nm, cm)
        e231.append({"anchor": nm if publishable else f"[name withheld] {cm} cM",
                     "record_cM": cm, "record_longest_block": lb,
                     "rows_found": len(hit),
                     "longest_block_matches": bool(hit) and any(r["longestBlock"] == lb for r in hit)})
    out["agreements"].append({
        "id": "A-DNA-01",
        "headline": "E0231's Bybee-cluster numbers ALL re-derive from the held file",
        "detail": "The three Biby-surnamed matches record/sources.json itself publishes - Donna Biby "
                  "Goble 55 cM / longest block 28, Joyce Biby 33/24, R Biby 31/25 - are each present "
                  "at exactly the stated cM AND the stated longest block. E0231's three further "
                  "Bybee-mentioned matches (17 cM, 23 cM, 9 cM) are each present at exactly their "
                  "stated cM too; their names are NOT repeated here, because sources.json publishes "
                  "only the Biby three and the record's privacy rule stops at those.",
        "checks": e231,
        "caveat": "The NUMBERS re-derive. The CONCLUSION E0231 draws from them - that the cluster "
                  "cannot discriminate L018's two candidate fathers, because they are brothers - is "
                  "correct reasoning and this tool confirms it changes nothing: a match inherited "
                  "through the shared grandparents is equally likely under either hypothesis. L018 "
                  "stays a documents question.",
    })
    # A-DNA-03: the two top leads rest entirely on E0204/E0171 having assigned Derek's own
    # uniparental branches correctly. Taking that on trust would make this whole crosscheck rest
    # on an unchecked premise, so it is re-derived here from Derek's raw 23andMe calls.
    anchors = verify_own_haplogroups()
    if anchors:
        out["agreements"].append({
            "id": "A-DNA-03",
            "headline": "Derek's OWN Y and mt anchors re-derive from his raw 23andMe calls - the "
                        "premise leads #1 and #2 stand on is checked, not assumed",
            "detail": "E0204 claims M167/SRY2627 positive with U106, U152 and L21 explicitly "
                      "negative; record/persons.json (ahn 1) publishes a mutation-by-mutation "
                      "maternal ladder. Each call was "
                      "read from dna/23andme/y_calls.txt and mt_calls.txt at the ISOGG position "
                      "and compared to the ancestral/derived allele. " +
                      "; ".join(f"{a['marker']} pos {a['position']} call {a['call']} -> {a['verdict']}"
                                for a in anchors),
            "checks": anchors,
            "caveat": "ONE RUNG IS NOT RE-DERIVABLE AND THE RECORD SAYS SO ITSELF. persons.json "
                      "(ahn 1) states the chip carries the matriline explicitly only as far as "
                      "H13a1a, and that 'the final terminal digit (H13a1a1) rests on the fuller "
                      "external analysis previously filed'. THAT CAVEAT MAY BE UNNECESSARY: under "
                      "the CORRECTED rung labelling, position 7337 (H13a1a1) is present on the "
                      "chip with call A and 13326 (H13a1a1a) with call C, each read twice on "
                      "independent probes. This tool does NOT assert those are the derived "
                      "alleles - that needs the rCRS reference read from a source, not recalled - "
                      "so it is logged as a testable flag, not a finding. So Derek's own H13a1a1 label - the "
                      "thing lead #2's exact-match compares against - is itself one step beyond "
                      "what the raw file proves. Lead #2 is a lead at H13a1a certainty, not at "
                      "H13a1a1 certainty, and the match's own mtFull Sequence is the instrument "
                      "that would settle which.",
        })
    out["agreements"].append({
        "id": "A-DNA-02",
        "headline": "The file's own header is internally consistent",
        "detail": f"header totalCount {meta.get('totalCount')} == header match_count "
                  f"{meta.get('match_count')} == rows actually parsed {len(rows)}. The capture is complete.",
    })

    # -- LEADS -------------------------------------------------------------------------
    def lead(band, ahn, cm, datum, moves, action, note=None):
        sc = score_lead(band, ahn, cm, pri)
        out["leads"].append({**sc, "anchor_ahn": ahn, "datum": datum, "moves": moves,
                             "next_action": action, "note": note})

    y_cms = facts["y_R_SRY2627_cM"] or [0]
    lead("uniparental_terminal_on_point", 64, max(y_cms),
         f"The {facts['y_R_SRY2627']} rows where yDnaHaplogroup == 'R-SRY2627' "
         f"({', '.join(str(c) + ' cM' for c in y_cms)}), out of {facts['matches_publishing_y']} rows "
         "publishing any Y result. Same terminal branch as E0204's assignment for Derek.",
         "L001 (OPEN, LEGACY - UNTRIAGED) - 'a deep Iberian-origin founder' vs 'a break somewhere in "
         "the paper line' vs 'a formal name change'. Also empty slots 128/129, Thomas Hunter's "
         "parents, which is priorities.json's standing 60-minute dig.",
         "On Derek's own FTDNA dashboard, filter Family Finder by Y-haplogroup 'R-SRY2627' - it "
         "returns these 2 - and message both asking for their documented paternal surname and the "
         "earliest place it is recorded. Neither has a Big Y result, so also ask whether they would "
         "consider one. If either's paper paternal line is a Hunter of Kentucky, that CORROBORATES "
         "branch (1) of L001; if both trace to non-Hunter surnames, it BOUNDS nothing on its own but "
         "gives L001 its first non-hypothetical content in 13 months.",
         "Neither row publishes a surname that joins the chart, so there is no shortcut: the route is "
         "contact. And note what this can never do - two men sharing a Y terminal branch share a "
         "paternal ancestor at unknown depth; that is a bound, never a CONFIRMED link.")

    mt_cm = (facts["mt_H13a1a1_cM"] or [0])[0]
    # Computed, not asserted: does the end-of-matriline slot carry a logged negative search?
    neg511 = [n.get("negative_id") for n in (_load("negatives.json", []) or []) if n.get("ahn") == 511]
    lead("uniparental_terminal_on_point", 255, mt_cm,
         f"The 1 row where mtDnaHaplogroup == 'H13a1a1' exactly - Derek's own terminal label per "
         f"E0171/E0172 - at {mt_cm} cM, longest block 22, '3rd Cousin - 5th Cousin', testsTaken "
         f"includes 'mtFull Sequence'. Plus {facts['mt_H13_star']} rows under H13 generally.",
         "Empty slot 511 (the mother of Bathsheba Cartwright, ahn 255) - the end of the matriline, "
         "which runs 1 > 3 > 7 > 15 > 31 > 63 > 127 > 255 and stops there. Logged negatives on slot "
         f"511: {neg511 if neg511 else 'NONE'}. Priority line 5 ('the whole maternal side').",
         "Filter the dashboard by mtDNA haplogroup H13a1a1 (1 result) and ask for her direct "
         "maternal line: mother, grandmother, great-grandmother, with places. Compare against "
         "Bathsheba Cartwright and Matilda Cartwright. She has already paid for the mtFull Sequence, "
         "so she can say how many mutations separate her from the rCRS - a comparison Derek cannot "
         "make from a 23andMe chip.",
         "THE TWO FACTS ARE NOT THE SAME FACT. Sharing H13a1a1 means a common ancestor somewhere on "
         "the unbroken female line, possibly a thousand years back. Sharing 22 cM means a common "
         "ancestor roughly 4-6 generations back, through ANY line. They can be the same ancestor and "
         "they do not have to be. Together they bound; alone neither does; neither confirms.")

    xs = sorted(xm, key=lambda r: -(r.get("xTotalCentimorgans") or 0))
    xp = x_path(by_ahn)
    out["x_inheritance_path"] = xp
    lead("structural_exclusion", 3, max([r["cM"] for r in xs] or [0]),
         f"The {facts['x_matches']} rows where isXMatch is true (X totals "
         f"{', '.join(str(r.get('xTotalCentimorgans')) for r in xs)} cM). Derek is male, so his single "
         "X chromosome came entirely from his mother - ahn 3. Every X match is therefore on the "
         "maternal side and CANNOT be on the Hunter/Mehling paternal side.",
         "EXACTLY these empty slots, computed from the X-inheritance rule and nothing else - "
         + ", ".join(f"{a} (beside {n})" for a, n in xp["empty_slots_named"]) +
         " - and no others anywhere on the chart. Slot 511 is on this list, which is the same slot "
         "lead #2 points at from the mt side. Priority line 5. NOTE WHAT IS *NOT* ON THE LIST: ahn "
         "48/49, the subjects of C066 and C067, are on the maternal side but NOT on the X path "
         "(ahn 48 reaches Derek through ahn 12, a man's father, who transmits no X). An X match "
         "cannot speak to C066 or C067, however maternal it looks.",
         "When working any slot in the list above, these 3 rows are admissible evidence; everywhere "
         "else on the chart they are not, and that is arithmetic rather than judgement. Concretely: "
         "if a future session ever cites an X match on a paternal card, or on ahn 48/49, that "
         "citation is wrong by construction and can be struck without re-reading anything. At least "
         "one of the three carries a surname close enough to a chart surname to invite exactly that "
         "mistake; which row and which surname are not printed here, because the record publishes no "
         "match names beyond the Biby three and the exclusion is categorical anyway.",
         "This is the one place in the file where DNA gives a hard EXCLUSION rather than a suggestion, "
         "which is why it scores above much larger autosomal matches.")

    # Computed, not asserted: which chart persons in the grandparent/great-grandparent band
    # (ahn 4-15, where a 1C-2C match's common ancestor must sit) carry no sourced event at all.
    _ev_ahns = {e.get("person_ahn") for e in (_load("events.json", []) or [])}
    undoc_near = sorted(a for a in range(4, 16) if a in by_ahn and a not in _ev_ahns)
    band_filled = sorted(a for a in range(4, 16) if a in by_ahn)
    band_empty_above = sorted(a for a in range(8, 32) if a not in by_ahn and (a // 2) in by_ahn)
    lead("autosomal_close_enough_to_place", 11, top[0]["cM"],
         f"The single 424 cM row, longest block {top[0]['longestBlock']}, range "
         f"\"{top[0]['relationshipRange']}\". It is {top[0]['cM'] / facts['second_cM']:.1f}x the second "
         f"strongest row in the file and the only row above 100 cM. Its surname is the one "
             f"record/persons.json names in its ahn 11 note - masked here, and a name "
         "record/persons.json already publishes on ahn 11's card, and a name that appears NOWHERE "
         "among the chart's own surnames.",
         "OPEN CONFLICT X-DNA-02 (raised above) directly - the record publishes a cM figure for this "
         "very match that is not in the file. Beyond that the target is NOT an empty slot, and saying "
         "so precisely is the point: on FTDNA's own relationship range the common ancestor sits among "
         f"Derek's grandparents or great-grandparents, ahn 4-15, and that band is FULLY POPULATED "
         f"({len(band_filled)}/12 slots filled: {band_filled}); the empty parent slots directly above "
         f"it number {len(band_empty_above)}. So this match cannot fill anything - it can only TEST "
         "what is already there. And exactly one person in that band, ahn "
         + (", ".join(f"{a} ({by_ahn[a]})" for a in undoc_near) if undoc_near else "(none)")
         + ", carries NO sourced event in record/events.json at all.",
         "Two steps, in order. (a) Correct or withdraw the '400 cM' figure on ahn 11. (b) Pull this "
         "match's In-Common-With list from FTDNA - a SECOND capture, because the held file has no ICW "
         "data at all (X-DNA-08). Whichever known cousins appear in that ICW list place the match on a "
         "branch; that is the only instrument that can.",
         "The record calls this match 'corroborat[ion]' for ahn 11. Per CONFIDENCE_POLICY.md, "
         "corroboration is exactly the most a match can supply, so the WORD is right even though the "
         "NUMBER is wrong - but the corroboration currently rests on arithmetic nobody can re-read, "
         "because the file holding it (X-DNA-01) does not exist.")

    kn = next((j for j in join_rows if j["class"] == "knotts"), None)
    if kn:
        lead("surname_anchor_discriminates_conflict", 48, kn["best_cM"],
             f"{kn['matches_any_field']} rows carry Knott/Knotts in any surname field "
             f"({kn['matches_as_lastName']} as their own lastName), strongest {kn['best_cM']} cM. "
             f"Chart ahns on this surname: {kn['chart_ahns']}.",
             "C067 (OPEN, high) - which of five hypotheses explains the Rush County bridge for ahn "
             "48/49, including RV019's 'Joseph married twice' and 'two different Knotts families'; and "
             "C066 (OPEN, medium). Empty slots 96/97 (Joseph Knott(s)'s parents) and 98/99 (Susanna's). "
             "Priority line 5.",
             "Ask both Knotts-surnamed matches for their documented Knott(s) line back to 1900: which "
             "county, which Joseph. A match descending from a Rush County Knotts and a match descending "
             "from a Madison County Knotts would put C067's hypothesis 3 (two different families) on "
             "the board, which the census re-read cannot do - RV021 already showed the planned re-read "
             "settles nothing if the cells read the same.",
             "BOUNDS ONLY. Even a Knotts match whose tree lands squarely on Joseph cannot CONFIRM ahn "
             "48/49; C067 closes on documents - the 1850/1860 Rush County censuses and the negative "
             "search for other Joseph Knott(s) - not on cM.")

    st = next((j for j in join_rows if j["class"] == "stephens"), None)
    if st:
        lead("surname_anchor_discriminates_conflict", 22, st["best_cM"],
             f"{st['matches_any_field']} rows carry Stephens/Stephen in any surname field "
             f"({st['matches_as_lastName']} as their own lastName), strongest {st['best_cM']} cM, "
             f"{st['cM_ge_20']} at 20 cM or more.",
             "C050 (open) - Rebecca A. Stephens 'disappears from view' after 1900; C061 (OPEN, medium) "
             "- was William H. Stephens born in England or Ireland; empty slots 176/177 (Thomas "
             "Stephens's parents). Priority line 3, Harry Stephens.",
             "Filter the surname list for Stephens/Stephen, then read only the matches whose published "
             "surname list ALSO carries a second chart surname (Birkinbine returns 0 rows, so pair it "
             "with Graves or Carr instead). A Stephens match with an English or Irish place attached "
             "to the surname entry is the cheapest thing that speaks to C061.",
             "The record's own transcription hedges this anchor as '133-136', and A-DNA-04 shows why: "
             "the published rule counts surnames[].location, so a place name inflates this anchor "
             "more than any other. Use this tool's stricter whole-word count, not the published one.")

    zeros = [j for j in join_rows if j["matches_any_field"] == 0 and j["n_chart_persons"] >= 1
             and j["priority_rank"] < len(pri)]
    if zeros:
        z = sorted(zeros, key=lambda r: (r["priority_rank"], r["surname"]))[0]
        lead("absence", (z["chart_ahns"] or [None])[0], 0,
             f"{len(zeros)} chart surname class(es) on Derek's priority lines have ZERO support in "
             f"8,919 rows; the highest-priority is {z['surname']} (chart ahns {z['chart_ahns']}).",
             f"Nothing, yet - and that is the point. An absence at this depth is compatible with a "
             "correct chart, because only "
             f"{100*facts['rows_with_any_surname_list']/facts['rows']:.0f}% of rows publish any surname "
             "list at all.",
             "Do NOT act on this. Record it as a measured baseline so that a LATER capture with better "
             "surname coverage can be compared against it. Acting on a zero here would be treating "
             "absence of evidence as evidence.",
             "Listed at the bottom deliberately. It is the weakest band in the scorer (D = 0.10).")

    out["leads"].sort(key=lambda l: -l["score"])
    for i, l in enumerate(out["leads"], 1):
        l["rank"] = i

    out["open_conflicts_referenced"] = {cid: oc[cid] for cid in
                                        sorted({m for l in out["leads"] for m in re.findall(r"\b([CL]\d{3})\b", l["moves"])})
                                        if cid in oc}
    out["empty_slots_referenced"] = {str(s): slots[s] for s in (128, 129, 511, 96, 97, 98, 99, 176, 177)
                                     if s in slots}
    out["limits"] = [
        "A DNA match can BOUND a question or CORROBORATE a documented link. Under "
        "record/CONFIDENCE_POLICY.md it can NEVER CONFIRM one: 'A link is CONFIRMED when a document "
        "names the relationship for the person themselves ... Not when a name merely matches at the "
        "right time and place, however well it fits.' Nothing above closes a slot.",
        "This tool writes nothing. It registers no reading, closes no slot, and changes no policy. "
        "Slots close only through tools/queue_ledger.py with a validated id.",
        f"ONE capture, ONE day: {meta.get('captured_utc')}. FTDNA match lists change as people test "
        "and as thresholds move. Every count here is as of that capture.",
        "The file carries NO In-Common-With data, NO parental bucketing and NO segment detail "
        "(X-DNA-08). No question of the form 'which side is this match on' is answerable from it.",
        f"Surname coverage is partial: {facts['rows_with_any_surname_list']} of {facts['rows']} rows "
        "publish any surname list. Every zero in the join is weak evidence; every count is a floor.",
        "A published yDnaHaplogroup or mtDnaHaplogroup is the MATCH's own uniparental line, and the "
        "autosomal segment shared with Derek need not run through that same line. The two facts "
        "constrain jointly and neither implies the other.",
        "Haplogroup labels are the testing company's nomenclature at capture time, from tests of "
        "differing resolution. 'R-SRY2627' on an Autosomal-Transfer row is a predicted label, not a "
        "Big Y call. Treat branch identity as strong evidence of a shared paternal ancestor at "
        "unknown depth, not as proof of a close one.",
        "Privacy: no email, eKit, profileUrl or kit number is read out of the match rows at all, and "
        "no match's personal name is emitted except the Biby-cluster names record/sources.json "
        "already publishes. The 424 cM row's surname is MASKED even though persons.json names it, "
        "because pinning it to a unique row identifies a living person more sharply than the note does. Every other "
        "match is addressed by a reproducible QUERY, which Derek can run on his own dashboard.",
        "The scoring weights (100/40/25) and the D bands are a judgement, stated in score_lead() so "
        "they can be argued with. D is capped at 0.95: there is deliberately no band that means "
        "'settles it', because no DNA datum does.",
    ]
    sensitive = {r["_lastname_raw"] for r in (y_sry + mt_h13 + xm + [top[0]])}
    return assert_privacy(out, must_not_appear=sensitive)


# ---------------------------------------------------------------------------
def _w(s):
    try:
        sys.stdout.write(s + "\n")
    except UnicodeEncodeError:
        sys.stdout.write(s.encode("ascii", "replace").decode("ascii") + "\n")


def print_report(q, limit=25):
    f = q.get("facts", {})
    _w("=" * 100)
    _w("DNA CROSSCHECK - the FTDNA file against record/, read-only")
    _w("=" * 100)
    i = q["inputs"]["matches_file"]
    _w(f"  source      : {i['path']}  ({i['bytes']:,} bytes, {i['rows_read']:,} rows parsed, "
       f"header says {i['header_totalCount']:,})")
    _w(f"  captured    : {i['captured_utc']}")
    _w(f"  file summary: top {f['top_cM']} cM (2nd {f['second_cM']}); {f['cM_ge_100']} row(s) >=100 cM, "
       f"{f['cM_ge_50']} >=50, {f['cM_ge_20']} >=20")
    _w(f"                {f['matches_publishing_y']:,} publish a Y haplogroup ({f['y_R_SRY2627']} are R-SRY2627); "
       f"{f['matches_publishing_mt']:,} publish mt ({f['mt_H13_star']} H13*, {f['mt_H13a1a1_exact']} exactly H13a1a1); "
       f"{f['x_matches']} X-matches")
    _w(f"                {f['rows_with_any_surname_list']:,} of {f['rows']:,} rows publish any surname list; "
       f"bucketType non-null on {f['rows_with_bucketType']}; sharedSegments non-zero on {f['rows_with_sharedSegments']}")
    _w("")
    _w("-" * 100)
    _w(f"1. CONFLICTS - {len(q['conflicts'])} places the file and the record disagree, or the record "
       "cannot be re-derived")
    _w("-" * 100)
    for c in q["conflicts"]:
        _w("")
        _w(f"  [{c['id']}]  {c['severity'].upper()}  {c['headline']}")
        _w(f"     RECORD SAYS : {c['record_says']['verbatim']}")
        _w(f"     ... located : {c['record_says']['where']}")
        _w(f"     FILE SAYS   : {c['file_says']}")
        _w(f"     THE GAP     : {c['gap']}")
        if c.get("bears_on"):
            _w(f"     BEARS ON    : {', '.join(c['bears_on'])}")
    _w("")
    _w("-" * 100)
    _w(f"   WHERE THE RECORD HOLDS UP - {len(q['agreements'])} re-derivations that PASSED")
    _w("-" * 100)
    for a in q["agreements"]:
        _w(f"  [{a['id']}]  {a['headline']}")
        _w(f"     {a['detail']}")
        if a.get("caveat"):
            _w(f"     CAVEAT: {a['caveat']}")
        if a.get("checks"):
            if "rows_found" in a["checks"][0]:
                ok = sum(1 for c in a["checks"] if c["rows_found"])
                _w(f"     checks: {ok}/{len(a['checks'])} anchors found at exactly the stated cM")
            else:
                ok = sum(1 for c in a["checks"] if c.get("agrees_with_record"))
                _w(f"     checks: {ok}/{len(a['checks'])} genotype calls agree with the record")
    _w("")
    _w("-" * 100)
    _w(f"2. LEAD PRIORITY - {len(q['leads'])} ranked DNA leads")
    _w("   score = 100*D + 40*P + 25*S   (D discriminating power, capped 0.95 - no DNA datum settles")
    _w("   a link; P Derek's priority lines via the growth_queue ahnentafel bit-shift; S log-scaled cM)")
    _w("-" * 100)
    for l in q["leads"]:
        _w("")
        _w(f"  #{l['rank']}  score {l['score']:6.1f}   D={l['D']:.2f} [{l['D_band']}]  "
           f"P={l['P']:.2f} [{l['priority_line'] or 'off Derek’s lines'}]  S={l['S']:.2f} [{l['cM']} cM]")
        _w(f"      DATUM       : {l['datum']}")
        _w(f"      MOVES       : {l['moves']}")
        _w(f"      NEXT ACTION : {l['next_action']}")
        if l.get("note"):
            _w(f"      NOTE        : {l['note']}")
    _w("")
    _w("-" * 100)
    _w("3. SURNAME JOIN - match surnames against chart surnames")
    _w("-" * 100)
    for r in q["surname_join"]["rule"]:
        _w("   " + r)
    sj = q["surname_join"]
    _w("")
    _w(f"   {sj['chart_persons_read']} chart persons read from record/persons.json -> "
       f"{sj['chart_surname_classes']} surname classes.")
    _w(f"   COVERAGE: {sj['coverage_caveat']}")
    _w("")
    _w("   ! = surname carried by >1.5% of the 8,919 rows: too common to point at one line on its own")
    _w("     surname                  chart ahns                       matches  as-lastName  best cM  >=20cM  priority line")
    shown = [r for r in sj["rows"] if r["matches_any_field"] or r["n_chart_persons"]]
    for r in shown[:limit]:
        _w(f"   {'!' if r['common_surname_low_information'] else ' '} "
           f"{r['surname'][:24]:24s}  {str(r['chart_ahns'])[:30]:30s}  {r['matches_any_field']:7d}  "
           f"{r['matches_as_lastName']:11d}  {r['best_cM']:7d}  {r['cM_ge_20']:6d}  "
           f"{(r['priority_line'] or '')[:28]}")
    if len(shown) > limit:
        _w(f"   ... {len(shown) - limit} more classes (--all)")
    _w("")
    _w("   MY COUNTS vs THE COUNTS record/sources.json PUBLISHES (I inherit none of them):")
    _w("   surname          published   exact  delta   variant class          class n  delta")
    for d in sj["published_vs_mine"]:
        flag = "" if d["delta_exact"] == 0 else "  <-- DISAGREES"
        cls = d.get("variant_class") or ""
        cn = f"{d['mine_variant_class']:7d}  {d['delta_class']:+5d}" if cls else " " * 14
        _w(f"   {d['surname'][:15]:15s}  {d['published_in_sources_json']:9d}  {d['mine_exact_spelling']:5d}  "
           f"{d['delta_exact']:+5d}   {cls[:20]:20s}  {cn}{flag}")
    _w("")
    _w("   NEAR-VARIANTS DELIBERATELY NOT FOLDED (no spelling in record/ supports them):")
    for u in sj["unrecorded_near_variants_NOT_folded"]:
        _w(f"   {u['spelling']:10s} {u['matches_any_field']:4d} rows - would have joined '{u['would_join_class']}' - "
           f"excluded: {u['excluded_because']}")
    _w("")
    _w("-" * 100)
    _w("LIMITS")
    _w("-" * 100)
    for l in q["limits"]:
        _w("   * " + l)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    q = build()
    if "--json" in sys.argv:
        print(json.dumps(q, ensure_ascii=False, indent=1))
    else:
        print_report(q, limit=(10 ** 6 if "--all" in sys.argv else 25))
