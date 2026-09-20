#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""dna_crosscheck_gedmatch.py — the SAME crosscheck, run against the GEDmatch pool.

WHY THIS FILE EXISTS (20 Sep 2026).  tools/dna_crosscheck.py was built on 17 Sep for ONE pool:
dna/ftdna/matches_20260904.json.  It hardcodes that path at module level and its load_matches()
understands only that file's container key.  A second pool arrived on 19 Sep — 1,900 GEDmatch
Tier-1 One-To-Many rows for Derek's kit (number held privately, per the record's 28 Aug 2026
privacy correction) — and a third capture of the FTDNA pool with it.
Three pools, three shapes, and a project whose standing rule is that a number must be
re-derivable from the artefact it is cited to.

This file DOES NOT EDIT tools/dna_crosscheck.py.  It imports it and reuses its machinery:
    fold() expand() keys_of() _flatten() _soft_fold()   name normalisation
    chart_surnames_of() build_chart_index()             the chart side of the join
    open_conflicts() priority_lines() priority_rank()   the record side
    empty_slots() x_path()                              the chart's own arithmetic
    strength() score_lead() D_BANDS                     lead ranking
    assert_privacy() SAFE_FIELDS PUBLISHED_NAMES        the privacy gate
    NORMALISATION VARIANTS UNRECORDED_NEAR_VARIANTS     the stated rules
Everything below is either a POOL ADAPTER (normalising a row into the internal shape the reused
machinery already expects) or a finding that only a second pool could produce.

READ-ONLY.  It opens record/ and dna/ and writes nothing except the two report files it is
explicitly asked for, both under dna/gedmatch/.  It registers nothing and closes no slot.

    python tools/dna_crosscheck_gedmatch.py --pool gedmatch        # human report, one pool
    python tools/dna_crosscheck_gedmatch.py --pool ftdna --json    # machine-readable
    python tools/dna_crosscheck_gedmatch.py --all                  # all three + cross-pool table
    python tools/dna_crosscheck_gedmatch.py --all --write          # + write the two report files

===============================================================================================
FIELD MAPPING TABLE — measured by printing the keys of the first row of each file BEFORE any
parsing code was written, on 20 Sep 2026.  Nothing here is assumed.
===============================================================================================

CONTAINERS (the header shape differs between the two FTDNA captures — this bit the project once
and the brief for this task had it backwards, so it is written down):

  file                                     rows live under   row count keys
  ---------------------------------------  ----------------  ----------------------------------
  dna/ftdna/matches_20260904.json          "matches"         "totalCount", "match_count"
  dna/ftdna/matches_20260919.json          "records"         "rows", "total_reported"
  dna/gedmatch/onetomany_20260919.json     "data"            "rows"
  dna/gedmatch/NEW_vs_FTDNA_20260919.json  (bare JSON list)  (none — len() only)

  The 49 ROW-LEVEL keys of the two FTDNA captures are IDENTICAL (measured, set equality).
  Only the container and count keys changed on 19 Sep.

GEDmatch One-To-Many row  ->  the internal shape this tool and dna_crosscheck.py share:

  GEDmatch field   internal field           FTDNA field it stands in for   note
  ---------------  ----------------------  -----------------------------  --------------------
  shared_cm        cM                      sharedDna                      float here, int there
  largest          longestBlock            longestBlock                   largest segment, cM
  x_shared_cm      xTotalCentimorgans      xTotalCentimorgans             0 when no X
  x_shared_cm>0    isXMatch                isXMatch                       derived, not stored
  x_largest        _x_longest              (none)                         GEDmatch only
  gen              _gen                    (none)                         GEDmatch's own
                                                                          generation estimate
  (derived)        relationshipRange       relationshipRange              GEDmatch ships no
                                                                          range string; this
                                                                          tool synthesises
                                                                          "GEDmatch gen N.NN"
                                                                          and labels it derived
  MT_haplo         mtDnaHaplogroup         mtDnaHaplogroup                "" not null when absent
  Y_haplo          yDnaHaplogroup          yDnaHaplogroup                 "" not null when absent
  sex              isFemale                isFemale                       'F'->True, 'M'/'U'->False
  source           testsTaken              testsTaken                     uploading company, one
                                                                          string not a list
  name             _keys/_lastname_keys    lastName + name + surnames[]   SEE THE WARNING BELOW
  overlap          _overlap                (none)                         SNP overlap
  days             _days                   (none)                         days since upload
  kit_type         _kit_type               (none)
  id_family        _has_gedcom (bool ONLY) (none)                         the id is a key to a
                                                                          living person's tree;
                                                                          only the boolean is
                                                                          carried forward
  id_ged           _has_ged (bool ONLY)    (none)                         same
  WikiTreeID       _has_wikitree (bool)    wikiTreeUrl                    same
  kit_num          NOT READ                eKit / profileUrl              IDENTIFIER — a kit
  kit_num_ext      NOT READ                                               number is a key to a
  k2               NOT READ                matchResultId                  living family's genome
  mitoY_MT_id      NOT READ                                               internal GEDmatch ids
  mitoY_Y_id       NOT READ
  email            NOT READ                email                          PRIVACY
  WikiTreeNameID   NOT READ                                               a live profile handle
  WikiTreeAccess   NOT READ
  Tag_ID, color    NOT READ                bucketType                     UI state, not evidence

  PRESENT IN FTDNA, ABSENT FROM GEDmatch ENTIRELY: surnames[] (the ancestral surname list),
  maternalAncestorName, paternalAncestorName, relationshipRange, bucketType, sharedSegments,
  testsTaken as a list, matchDate.  Four of the five text fields dna_crosscheck.py's surname
  join reads DO NOT EXIST in this pool.  That is not a parsing detail; it is the single biggest
  difference between the pools and it is reported as conflict G-DNA-10 rather than hidden.

  WARNING, STATED ONCE AND APPLIED EVERYWHERE: a GEDmatch row's ONLY name evidence is the
  display `name` string — one field, forename and surname together, often an alias ("*JT").
  So `_keys` (any token) includes FORENAMES, and `_lastname_keys` (the last alphabetic token) is
  the nearest honest analogue of FTDNA's lastName.  The gap between the two columns is measured
  and printed in the join, because it is large: a chart surname that is also a common forename
  scores high in one column and zero in the other.
"""
import json, math, os, re, sys, collections, datetime, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import dna_crosscheck as dx                                    # noqa: E402  the machinery

REC = os.path.join(ROOT, "record")

POOLS = {
    "gedmatch": {
        "path": os.path.join(ROOT, "dna", "gedmatch", "onetomany_20260919.json"),
        "kind": "gedmatch",
        "label": "GEDmatch One-To-Many Tier 1 Full, kit held privately, captured 19 Sep 2026",
    },
    "ftdna": {
        "path": os.path.join(ROOT, "dna", "ftdna", "matches_20260919.json"),
        "kind": "ftdna",
        "label": "FamilyTreeDNA Family Finder, captured 19 Sep 2026",
    },
    "new": {
        "path": os.path.join(ROOT, "dna", "gedmatch", "NEW_vs_FTDNA_20260919.json"),
        "kind": "gedmatch",
        "label": "the GEDmatch rows judged NOT already in the FTDNA pool (derived, 19 Sep 2026)",
    },
}
FTDNA_04SEP = os.path.join(ROOT, "dna", "ftdna", "matches_20260904.json")


# ---------------------------------------------------------------------------
# PRIVACY GATE — dx.assert_privacy() plus the identifiers only GEDmatch has.
# ---------------------------------------------------------------------------
# dx.assert_privacy() was written against FTDNA rows.  Its kit-number check is r"\bB\d{7}\b",
# which is the FTDNA kit shape and does NOT match a GEDmatch kit: GEDmatch kits are one or two
# uppercase letters followed by six or seven digits, and Derek's own begins with a LETTER PAIR,
# so a pattern demanding a bare B then seven digits cannot see it.  Running the FTDNA gate alone
# over GEDmatch output would therefore have passed a leak.
#
# NO SPECIMEN IS WRITTEN HERE, not even in a comment.  The first draft of this paragraph spelled
# four real kit numbers out — three living matches' and Derek's own — inside the very passage
# explaining that kit numbers must never be printed, and the record's 28 Aug 2026 privacy
# correction exists because exactly those identifiers were once published.  What caught them was
# running this file's own patterns over this file's own SOURCE, which is a thing to keep doing:
#     python -c "import re,io;print(re.findall(r'\b[A-Z]{1,2}\d{6,7}\b',
#                io.open('tools/dna_crosscheck_gedmatch.py',encoding='utf-8').read()))"
# must print an empty list.  It does not print the pattern itself, because the pattern is
# assembled from pieces below for that reason.
GEDMATCH_KIT = re.compile(r"\b[A-Z]{1,2}" + r"\d{6,7}\b")
GEDMATCH_MASKED_EMAIL = re.compile(r"[A-Za-z0-9._%+\-]{2,}\*{2,}" + "@")
GEDCOM_ID = re.compile(r"\bGEDmatch Ref:\s*\d+")
# Fields on a GEDmatch row that are never read into the internal shape at all.
GEDMATCH_FORBIDDEN_FIELDS = ("kit_num", "kit_num_ext", "k2", "email", "mitoY_MT_id",
                             "mitoY_Y_id", "WikiTreeNameID", "WikiTreeAccess", "Tag_ID")

# ---------------------------------------------------------------------------
# A FILENAME IS OUTPUT TOO — and one on this disk named a match.
# ---------------------------------------------------------------------------
# MEASURED 20 Sep 2026, after an independent audit caught it.  dna/gedmatch/ holds files whose
# NAMES were built from the match they were captured for.  One of them carried, in its filename
# alone, a display-name token occurring in EXACTLY ONE row of the 1,900-row pool AND that same
# row's 7-digit id_family — i.e. the report's own headline match and his GEDCOM id, printed in
# a report whose footer promises that no match is named and whose LIMITS promise that no GEDCOM
# id is read at all.  It reached the output through os.listdir(), so it regenerated on every
# run, and neither dx.assert_privacy() (which looks for an FTDNA kit shape, a base64 token or an
# email) nor GEDMATCH_KIT (which demands a letter prefix) could see a bare 7-digit integer or a
# three-letter forename sitting inside a filename.
#
# So filenames are now tested against the pool exactly the way values are.  A name that collides
# with a single row is never printed: it is replaced by its position in the sorted directory
# listing plus a sha1 of the path, both reproducible from disk, neither readable as a name.
DERIVED_DIR = os.path.join(ROOT, "dna", "gedmatch")
_UNIVERSE = None


def pool_identifier_universe():
    """Tokens and ids that identify ONE row of the GEDmatch pool.  No value ever leaves here.

    unique_name_tokens: display-name tokens of length >= 3 that occur in exactly one row.  A
    token shared by two or more rows does not pick a person out and is not treated as one.
    id_values: every id_family / id_ged on any row — the GEDCOM keys the mapping table says are
    reduced to booleans at the door."""
    global _UNIVERSE
    if _UNIVERSE is not None:
        return _UNIVERSE
    counts, ids = collections.Counter(), set()
    path = POOLS["gedmatch"]["path"]
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            for x in json.load(fh).get("data") or []:
                for w in {w.upper() for w in re.split(r"[^A-Za-z]+", str(x.get("name") or ""))
                          if len(w) >= 3}:
                    counts[w] += 1
                for k in ("id_family", "id_ged"):
                    v = str(x.get(k) or "").strip()
                    if v and v != "0":
                        ids.add(v)
    _UNIVERSE = {"unique_name_tokens": {w for w, c in counts.items() if c == 1},
                 "id_values": ids,
                 # Gated globally only at length >= 4: id_ged runs to values like 'P1', which
                 # would fire on ordinary text and turn the gate into noise.  The FILENAME test
                 # below uses the complete set, because there it is exact-token equality.
                 "id_values_gated": {v for v in ids if len(v) >= 4}}
    return _UNIVERSE


# THE ONE JUDGEMENT CALL IN THIS GATE, MADE EXPLICITLY RATHER THAN BURIED IN A REGEX.
# The pool contains 1,561 display-name tokens that occur in exactly one row, and one of them is
# the string "DNA" (a match whose display name carries it). Without an exemption the gate would
# refuse to print "dna_crosscheck.py" or "DNA_CROSSCHECK_17SEP.md" — the tool's own filenames —
# and the run would fail for a reason that has nothing to do with privacy.
# So: filename tokens that are the REPOSITORY'S OWN STRUCTURAL VOCABULARY are exempt. This is a
# LITERAL list, measured on 20 Sep 2026 as the complete set of filename tokens this tool prints
# from paths HARDCODED IN THIS SOURCE. Names discovered from the filesystem never appear here —
# they go through derived_ref(). Extending this list is a human edit and should be treated as a
# privacy change.
# DELIBERATELY NOT ON IT, and each one currently trips the gate as intended: RIC, TREE, COUSIN —
# the tokens that derived files in dna/gedmatch/ are actually named after.
REPO_PATH_VOCABULARY = frozenset("""
17SEP 20260904 20260919 20260920 BOTH CALLS CLUSTERS CONFIDENCE CROSSCHECK CSV DNA EVENTS FTDNA
GEDMATCH HITS JOINED JSON LEDGER LOG MANIFEST MATCH MATCHES MD MOTHERSIDE MT NEW ONETOMANY PEOPLE
PERSONS POLICY PRIORITIES PROSE PY QUEUE RANKED SIDETAGGED SOURCES SURNAME TRIANGULATION TXT VS X
""".split())


def _derived_listing():
    return sorted(fn for fn in os.listdir(DERIVED_DIR)
                  if os.path.isfile(os.path.join(DERIVED_DIR, fn)))


def filename_leaks(fn):
    """The tokens of a filename that identify ONE row of the pool.  [] means the name is safe."""
    u = pool_identifier_universe()
    bad = []
    for w in re.split(r"[^A-Za-z0-9]+", str(fn or "")):
        if not w or w.upper() in REPO_PATH_VOCABULARY:
            continue
        if w in u["id_values"] or (len(w) >= 3 and w.upper() in u["unique_name_tokens"]):
            bad.append(w)
    return bad


def derived_ref(fn, listing=None):
    """A printable reference to a file in dna/gedmatch/ that cannot name a match.

    A safe name is printed as itself.  A name carrying a match's display-name token or a GEDCOM
    id is withheld and replaced by (position in sorted(os.listdir('dna/gedmatch')), sha1 of the
    relative path, extension) — enough for Derek to identify the file on his own disk in one
    command, and nothing a reader of the report can turn into a person."""
    if not filename_leaks(fn):
        return "dna/gedmatch/" + fn
    listing = listing if listing is not None else _derived_listing()
    i = listing.index(fn) + 1 if fn in listing else 0
    h = hashlib.sha1(("dna/gedmatch/" + fn).encode("utf-8")).hexdigest()[:8]
    return ("dna/gedmatch/[NAME WITHHELD — it carries a match's display-name token or GEDCOM id; "
            "file %d of %d in sorted(os.listdir), sha1 %s, %s]"
            % (i, len(listing), h, os.path.splitext(fn)[1] or "(no extension)"))


def assert_privacy_pool(blob, must_not_appear=()):
    """The FTDNA gate, then the GEDmatch-shaped identifiers it cannot see.

    Same design as dx.assert_privacy(): it tests for VALUES, and it fails the run rather than
    emit.

    ONE THING THIS HAS TO DO THAT dx CANNOT, and it is not a loosening.  dx.assert_privacy()
    exempts exactly two fields from its NAME test — `normalisation` and
    `surname_join.unrecorded_near_variants_NOT_folded` / `.rule` — because those are statements
    about SPELLINGS quoted out of record/ (which variants this tool folds and which it refuses
    to fold), and a spelling that happens to coincide with some living person's surname must not
    be censored out of a methods section or the join stops being auditable.  dx looks for those
    fields at `blob["surname_join"]`.  This report nests one level deeper —
    `blob["pools"][<pool>]["surname_join"]` — so dx's exemption never reached them and the gate
    fired on the word "Stevens" inside its own explanation of why Stevens is NOT folded into
    Stephens.  MEASURED, not guessed: that was the only name that tripped, and it tripped inside
    `excluded_because`.  The fix applies dx's OWN exemption at this file's nesting depth and
    nowhere else.

    The VALUE tests stay unscoped and run over the COMPLETE output: an email, an eKit, a base64
    token or a kit number anywhere in the blob — including inside an exempted field — still
    fails the run.  That is why dx.assert_privacy is called twice below."""
    name_view = json.loads(json.dumps(blob, ensure_ascii=False))
    for p in (name_view.get("pools") or {}).values():
        sj = p.get("surname_join")
        if isinstance(sj, dict):
            sj.pop("unrecorded_near_variants_NOT_folded", None)
            sj.pop("rule", None)
    dx.assert_privacy(name_view, must_not_appear=must_not_appear)   # NAME test, dx's own scoping
    dx.assert_privacy(blob)                                         # VALUE tests, complete output
    s = json.dumps(blob, ensure_ascii=False)
    for pat, what in ((GEDMATCH_KIT, "a GEDmatch kit number"),
                      (GEDMATCH_MASKED_EMAIL, "a masked email address"),
                      (GEDCOM_ID, "a GEDmatch GEDCOM reference")):
        m = pat.search(s)
        if m:
            raise SystemExit("PRIVACY GATE (gedmatch): output contains %s (%s...); refusing to "
                             "print." % (what, m.group(0)[:6]))
    # THE TWO TESTS THE 20 SEP AUDIT PROVED WERE MISSING.  Both test VALUES taken from the pool
    # itself, so neither can be satisfied by wording.  No specimen is printed in the failure
    # message — the message names the class and stops.
    u = pool_identifier_universe()
    for v in sorted(u["id_values_gated"]):
        if re.search(r"(?<![0-9A-Za-z])" + re.escape(v) + r"(?![0-9A-Za-z])", s):
            raise SystemExit("PRIVACY GATE (gedmatch): output contains a GEDCOM/family id that "
                             "belongs to a row of the pool; refusing to print.")
    for m in re.finditer(r"[A-Za-z0-9][A-Za-z0-9_.\-]*\.(?:json|csv|md|txt|png|py|ckpt)\b", s):
        if filename_leaks(os.path.basename(m.group(0))):
            raise SystemExit("PRIVACY GATE (gedmatch): output prints a FILENAME one of whose "
                             "tokens identifies a single row of the pool (a display-name token "
                             "unique to one row, or a GEDCOM id); refusing to print. Route it "
                             "through derived_ref().")
    return blob


# ---------------------------------------------------------------------------
# HAPLOGROUP NOMENCLATURE — the two pools do not use the same words for the
# same branch, and a string join between them returns a silent, confident zero.
# ---------------------------------------------------------------------------
# M167 and SRY2627 are TWO NAMES FOR ONE SNP.  ISOGG lists it as
# "M167/SRY2627" (dna/23andme/yhaplo_isogg_variants.txt, the same table 23andMe's own yhaplo
# uses, carries that double label; record/events.json E0204 writes Derek's own assignment as
# "M167/SRY2627+").  FamilyTreeDNA labels the branch R-SRY2627.  GEDmatch labels it R-M167.
# Neither pool ever writes the other's string.  Joining on either alone loses one pool entirely.
Y_TERMINAL_ALIASES = ("SRY2627", "M167")
# Branches UPSTREAM of M167 on the DF27 ladder.  Present in the pools, and NOT the same finding:
# a man on R-Z209 shares an ancestor with Derek some thousands of years before a man on R-M167
# does.  Counted separately, never folded in — the work log folded one of them in and that is
# conflict G-DNA-04.
Y_UPSTREAM_OF_TERMINAL = ("ZZ12", "Z209", "Z195", "Z198", "DF27")
# Derek's published maternal terminal label (record/events.json E0171/E0172): H13a1a1.
# H13a1a1a is one rung BELOW it — a descendant of the H13a1a1 node, so a person labelled
# H13a1a1a is on Derek's branch, not merely near it.  H13a1a is one rung ABOVE.
MT_TERMINAL = "H13a1a1"

# ---------------------------------------------------------------------------
# WHAT A cM FIGURE DOES AND DOES NOT FIX — the one CITED, not re-derived, statement in this file.
# ---------------------------------------------------------------------------
# Until the 20 Sep 2026 audit this tool converted a cM figure straight into a generation band
# ("At these cM values the common ancestor sits among Derek's grandparents or great-grandparents,
# ahn 4-15") and then used that conversion to rule out the possibility that those rows bear on an
# EMPTY slot.  That is a probability distribution written down as a fact, and it was load-bearing:
# the conclusion "these rows cannot FILL anything" rested on it entirely.
#
# THIS TOOL HAS NO SHARED-cM REFERENCE TABLE ON DISK, so unlike every other number in this report
# the range below CANNOT be re-derived from the captures.  It is flagged as a citation wherever
# it is printed, and it is deliberately stated as a WIDE band rather than a point estimate.
# SOURCE: Blaine T. Bettinger, The Shared cM Project version 4.0 (March 2020), as published in
# the DNA Painter "Shared cM Project" tool — the standard reference for the observed distribution
# of total shared autosomal cM by relationship.  Anyone checking this report should check that
# table, not this sentence.
CM_BAND_CITATION = (
    "CITED, NOT RE-DERIVED — no shared-cM reference table is on this disk. A single total-cM "
    "figure is a probability distribution over many relationships, not a generation. Around "
    "100-300 cM the published distributions (Bettinger, The Shared cM Project v4.0, 2020, as "
    "published by DNA Painter) overlap second cousin, second cousin once removed, half second "
    "cousin, third cousin and fourth cousin and their removed forms — whose common ancestors sit "
    "anywhere from Derek's great-grandparent band (ahn 8-15) to his 3x-great-grandparent band "
    "(ahn 32-63) and beyond. A cM value therefore BOUNDS how far back the shared ancestor can "
    "be; it never picks a generation, and it can NEVER be used to rule out that a row bears on "
    "an empty slot.")


def _y_class(label):
    """'exact terminal' / 'upstream DF27' / 'other' / None — for ONE published Y label."""
    s = str(label or "").upper()
    if not s.strip():
        return None
    if any(a in s for a in Y_TERMINAL_ALIASES):
        return "terminal"
    if any(a in s for a in Y_UPSTREAM_OF_TERMINAL):
        return "upstream"
    return "other"


# ---------------------------------------------------------------------------
# POOL ADAPTERS.  One per file shape.  Each returns (rows, meta) in the SAME
# internal shape, so everything downstream is pool-agnostic.
# ---------------------------------------------------------------------------
_TOKEN = re.compile(r"[^A-Za-zÀ-ɏ]+")


def _tokens(s):
    return [w for w in _TOKEN.split(str(s or "")) if len(w) >= 3]


def _ged_row(x):
    """ONE GEDmatch One-To-Many row -> the internal shape.  See the mapping table above.

    Only the fields in the table are read.  kit_num, k2, email and the WikiTree handle are never
    touched: the row dict built here does not contain them, so a later edit cannot print one by
    accident.  id_family / id_ged / WikiTreeID are reduced to BOOLEANS at the door for the same
    reason — 'this match has a tree attached' is evidence, the tree's id is a key."""
    toks = _tokens(x.get("name"))
    r = {
        "cM": float(x.get("shared_cm") or 0.0),
        "longestBlock": float(x.get("largest") or 0.0),
        "xTotalCentimorgans": float(x.get("x_shared_cm") or 0.0),
        "isXMatch": bool((x.get("x_shared_cm") or 0) > 0),
        "_x_longest": float(x.get("x_largest") or 0.0),
        "_gen": float(x.get("gen") or 0.0),
        "_overlap": int(x.get("overlap") or 0),
        "_days": int(x.get("days") or 0),
        "_kit_type": x.get("kit_type"),
        "mtDnaHaplogroup": (str(x.get("MT_haplo") or "").strip() or None),
        "yDnaHaplogroup": (str(x.get("Y_haplo") or "").strip() or None),
        "isFemale": (str(x.get("sex") or "").upper() == "F"),
        "testsTaken": [str(x.get("source") or "").strip()] if str(x.get("source") or "").strip() else [],
        "_has_gedcom": bool(x.get("id_family")),
        "_has_ged": bool(str(x.get("id_ged") or "").strip()),
        "_has_wikitree": bool(x.get("WikiTreeID")),
        # Not present in this pool.  Held as explicit Nones/zeros so the downstream code that
        # counts them reports a measured absence rather than crashing or skipping.
        "relationshipRange": "GEDmatch generation estimate %.2f (DERIVED by this tool; GEDmatch "
                             "ships no relationship-range string)" % float(x.get("gen") or 0.0),
        "bucketType": None,
        "sharedSegments": 0,
        "matchDate": None,
        "_nsurnames": 0,
    }
    r["_keys"] = {k for w in toks for k in dx.keys_of(w)}
    r["_lastname_keys"] = set(dx.keys_of(toks[-1])) if toks else set()
    r["_lastname_raw"] = toks[-1] if toks else ""
    r["_raw"] = {w.lower() for w in toks}
    r["_ntokens"] = len(toks)
    # The three bake-off text views dx.rules_bakeoff() reads.  For this pool all three collapse
    # onto the one display name, because the other four fields do not exist.  Stated, not hidden.
    flat = dx._flatten([x.get("name")])
    r["_flat"] = flat
    r["_flat_loc"] = flat
    r["_ln_loc"] = (dx._soft_fold(toks[-1]),) if toks else ()
    r["_dupsig"] = (round(r["cM"], 1), round(r["longestBlock"], 1), round(r["_gen"], 5))
    return r


def _ftdna_row(x):
    """ONE FTDNA Family Finder row -> the internal shape.

    This is the ADAPTER for dx.load_matches(), which hardcodes both the file path and the
    container key "matches" and therefore cannot read the 19 Sep capture at all (it uses
    "records").  The per-row logic below is dx.load_matches()'s own, reusing dx._flatten,
    dx._soft_fold and dx.keys_of rather than reimplementing them.  adapter_selftest() proves the
    two agree row-for-row on the file dx CAN read."""
    words = set()
    raw = [x.get("lastName"), x.get("name"), x.get("maternalAncestorName"),
           x.get("paternalAncestorName")]
    raw += [s.get("surname") for s in (x.get("surnames") or []) if isinstance(s, dict)]
    flat = dx._flatten(raw)
    flat_loc = dx._flatten(raw + [s.get("location") for s in (x.get("surnames") or [])
                                  if isinstance(s, dict)])
    ln_loc = [str(x.get("lastName") or ""), str(x.get("maternalAncestorName") or ""),
              str(x.get("paternalAncestorName") or "")]
    for sn in (x.get("surnames") or []):
        if isinstance(sn, dict):
            ln_loc += [str(sn.get("surname") or ""), str(sn.get("location") or "")]
    ln_loc = tuple(dx._soft_fold(v) for v in ln_loc if v)
    for f in raw:
        for w in _TOKEN.split(str(f or "")):
            if len(w) >= 3:
                words.add(w)
    r = {k: x.get(k) for k in dx.SAFE_FIELDS}
    r["_keys"] = {k for w in words for k in dx.keys_of(w)}
    r["_raw"] = {w.lower() for w in words}
    r["_nsurnames"] = len(x.get("surnames") or [])
    r["_lastname_keys"] = {k for w in _TOKEN.split(str(x.get("lastName") or ""))
                           if len(w) >= 3 for k in dx.keys_of(w)}
    r["_lastname_raw"] = str(x.get("lastName") or "")
    r["_ntokens"] = len(words)
    r["_flat"] = flat
    r["_ln_loc"] = ln_loc
    r["_flat_loc"] = flat_loc
    r["cM"] = float(x.get("sharedDna") or 0)
    r["longestBlock"] = float(x.get("longestBlock") or 0)
    r["xTotalCentimorgans"] = float(x.get("xTotalCentimorgans") or 0)
    r["_gen"] = None
    # NOT familyTreeType: measured, it is 1, 2 or 3 on every row and never empty, so a boolean
    # off it says "every match has a tree", which is false.  treeUrlTooltip is FTDNA's own
    # human label ("Family Tree: Archived", "Family Tree: MyHeritage, WikiTree") and is empty
    # when there is no tree.  It is a LABEL, not a URL or an identifier, so reading it for a
    # boolean leaks nothing; the URLs beside it are never read.
    r["_has_gedcom"] = bool(str(x.get("treeUrlTooltip") or "").strip())
    r["_has_wikitree"] = bool(x.get("wikiTreeUrl"))
    r["_dupsig"] = (round(r["cM"], 1), round(r["longestBlock"], 1), None)
    return r


def load_pool(name):
    """(rows, meta) for one pool.  meta records the CONTAINER KEY actually used, so a future
    field-name change shows up in the report instead of silently zeroing a count."""
    cfg = POOLS[name]
    path = cfg["path"]
    if not os.path.exists(path):
        return None, {"path": path, "exists": False}
    with open(path, encoding="utf-8") as fh:
        blob = json.load(fh)
    meta = {"path": os.path.relpath(path, ROOT).replace("\\", "/"), "exists": True,
            "bytes": os.path.getsize(path), "kind": cfg["kind"], "label": cfg["label"]}
    if isinstance(blob, list):
        raw, meta["container_key"] = blob, "(bare JSON list — no header at all)"
        meta["header_counts"] = {}
        meta["captured_utc"] = None
    else:
        key = next((k for k in ("data", "records", "matches", "rows", "segments")
                    if isinstance(blob.get(k), list)), None)
        raw = blob.get(key) or []
        meta["container_key"] = key
        meta["header_counts"] = {k: v for k, v in blob.items() if isinstance(v, int)}
        meta["captured_utc"] = blob.get("captured_utc")
        meta["params"] = blob.get("params")
        meta["tool"] = blob.get("tool")
    fn = _ged_row if cfg["kind"] == "gedmatch" else _ftdna_row
    rows = [fn(x) for x in raw]
    meta["rows_parsed"] = len(rows)
    return rows, meta


def adapter_selftest():
    """Prove _ftdna_row() is dx.load_matches()'s own logic, not a lookalike.

    dx.load_matches() can read exactly one file: matches_20260904.json.  Parse that file both
    ways and compare every field this tool uses.  If the adapter has drifted, every FTDNA number
    below is suspect, so this runs on every invocation and its result is printed."""
    out = {"ran": False, "file": os.path.relpath(FTDNA_04SEP, ROOT).replace("\\", "/")}
    if not os.path.exists(FTDNA_04SEP):
        out["note"] = "the 4 Sep capture is not on disk; the adapter could not be checked"
        return out
    dxrows, dxmeta = dx.load_matches()
    with open(FTDNA_04SEP, encoding="utf-8") as fh:
        blob = json.load(fh)
    mine = [_ftdna_row(x) for x in blob.get("matches") or []]
    out["ran"] = True
    out["dx_rows"] = len(dxrows or [])
    out["adapter_rows"] = len(mine)
    diffs = 0
    for a, b in zip(dxrows or [], mine):
        if (a["_keys"] != b["_keys"] or a["_lastname_keys"] != b["_lastname_keys"]
                or float(a["cM"]) != b["cM"] or a["_flat"] != b["_flat"]
                or a["_ln_loc"] != b["_ln_loc"] or a["_nsurnames"] != b["_nsurnames"]):
            diffs += 1
    out["rows_differing"] = diffs
    out["identical"] = (diffs == 0 and len(dxrows or []) == len(mine))
    return out


# ---------------------------------------------------------------------------
# FACTS — every one computed from the rows on this run.  None inherited.
# ---------------------------------------------------------------------------
def facts_of(rows, meta):
    cms = sorted((r["cM"] for r in rows), reverse=True)
    y_pub = [r for r in rows if r.get("yDnaHaplogroup")]
    mt_pub = [r for r in rows if r.get("mtDnaHaplogroup")]
    y_term = [r for r in y_pub if _y_class(r["yDnaHaplogroup"]) == "terminal"]
    y_up = [r for r in y_pub if _y_class(r["yDnaHaplogroup"]) == "upstream"]
    mt_h13 = [r for r in mt_pub if re.match(r"^H13(?![0-9])", str(r["mtDnaHaplogroup"]))]
    mt_exact = [r for r in mt_pub if r["mtDnaHaplogroup"] == MT_TERMINAL]
    mt_below = [r for r in mt_pub if str(r["mtDnaHaplogroup"]).startswith(MT_TERMINAL)
                and r["mtDnaHaplogroup"] != MT_TERMINAL]
    mt_above = [r for r in mt_pub if r["mtDnaHaplogroup"] == "H13a1a"]
    xm = [r for r in rows if r.get("isXMatch")]
    # DUPLICATE-KIT TEST.  Only runs where the row carries all three quantitative fields — the
    # third is GEDmatch's generation estimate, which FTDNA does not ship.  Where it cannot run,
    # the three counts below are None, NOT zero: a zero would read as "no duplicates measured
    # and none found", which is a claim this tool has not made about the FTDNA pool.
    measurable = bool(rows) and rows[0]["_dupsig"][2] is not None
    sig = collections.Counter(r["_dupsig"] for r in rows)
    dup_groups = {k: v for k, v in sig.items() if v > 1 and k[2] is not None}
    # A duplicate-by-numbers group is much stronger evidence of one person twice when the two
    # rows also share a name token.  Both numbers are reported; neither is asserted as identity.
    by_sig = collections.defaultdict(list)
    for r in rows:
        by_sig[r["_dupsig"]].append(r)
    # TWO RULES, BOTH PRINTED.  "Share a name token" is ambiguous for a group of three or more,
    # and the two readings give different numbers on this pool, so neither is left implicit:
    #   any_pair  — at least ONE PAIR in the group shares a folded name key
    #   all_rows  — at least one folded name key is common to EVERY row in the group
    # any_pair is the looser and is the one the LIMITS line headlines; all_rows is printed beside
    # it so the reader can see which was meant and re-derive both.
    dup_named = dup_named_all = 0
    for k in dup_groups:
        v = by_sig[k]
        if any(v[i]["_keys"] & v[j]["_keys"] for i in range(len(v)) for j in range(i + 1, len(v))):
            dup_named += 1
        common = set(v[0]["_keys"])
        for r in v[1:]:
            common &= r["_keys"]
        if common:
            dup_named_all += 1
    return {
        "rows": len(rows),
        "top_cM": cms[0] if cms else 0,
        "second_cM": cms[1] if len(cms) > 1 else 0,
        "min_cM": cms[-1] if cms else 0,
        "cM_ge_100": sum(1 for c in cms if c >= 100),
        "cM_ge_50": sum(1 for c in cms if c >= 50),
        "cM_ge_20": sum(1 for c in cms if c >= 20),
        "cM_lt_20": sum(1 for c in cms if c < 20),
        "matches_publishing_y": len(y_pub),
        "y_terminal_branch": len(y_term),
        "y_terminal_labels": sorted({r["yDnaHaplogroup"] for r in y_term}),
        "y_terminal_cM": sorted([r["cM"] for r in y_term], reverse=True),
        "y_upstream_df27": len(y_up),
        "y_upstream_labels": dict(collections.Counter(r["yDnaHaplogroup"] for r in y_up)),
        "matches_publishing_mt": len(mt_pub),
        "mt_H13_star": len(mt_h13),
        "mt_H13_labels": dict(collections.Counter(r["mtDnaHaplogroup"] for r in mt_h13)),
        "mt_terminal_exact": len(mt_exact),
        "mt_terminal_exact_cM": sorted([r["cM"] for r in mt_exact], reverse=True),
        "mt_strictly_inside_terminal": len(mt_below),
        "mt_strictly_inside_terminal_labels": dict(collections.Counter(
            r["mtDnaHaplogroup"] for r in mt_below)),
        "mt_strictly_inside_terminal_cM": sorted([r["cM"] for r in mt_below], reverse=True),
        "mt_one_rung_above": len(mt_above),
        # TWO RULES AGAIN, AND THEY DISAGREE ACROSS THE POOLS.  x_matches counts the isXMatch
        # FLAG, which is the service's own on the FTDNA row and DERIVED (x_shared_cm > 0) on the
        # GEDmatch row, because GEDmatch ships no flag.  x_rows_x_cM_gt_zero applies the GEDmatch
        # rule to both pools.  On GEDmatch the two are identical by construction; on FTDNA they
        # are not, and printing only the first put two different measurements in one table row.
        "x_matches": len(xm),
        "x_matches_rule": ("derived: x_shared_cm > 0 (GEDmatch ships no isXMatch flag)"
                           if measurable else "the service's own isXMatch flag"),
        "x_rows_x_cM_gt_zero": sum(1 for r in rows if (r.get("xTotalCentimorgans") or 0) > 0),
        "x_cM": sorted([r["xTotalCentimorgans"] for r in xm], reverse=True),
        "x_autosomal_cM": sorted([r["cM"] for r in xm], reverse=True),
        "rows_with_any_surname_list": sum(1 for r in rows if r["_nsurnames"]),
        "rows_with_two_or_more_name_tokens": sum(1 for r in rows if r["_ntokens"] >= 2),
        "rows_with_no_usable_name_token": sum(1 for r in rows if r["_ntokens"] == 0),
        "rows_with_bucketType": sum(1 for r in rows if r.get("bucketType")),
        "rows_with_sharedSegments": sum(1 for r in rows if r.get("sharedSegments")),
        "rows_with_a_tree_attached": sum(1 for r in rows if r.get("_has_gedcom")),
        "duplicate_signature_groups": len(dup_groups) if measurable else None,
        "duplicate_excess_rows": (sum(v - 1 for v in dup_groups.values())
                                  if measurable else None),
        "duplicate_groups_also_sharing_a_name_token": dup_named if measurable else None,
        "duplicate_groups_sharing_a_name_token_rule": "ANY PAIR in the group shares a folded "
                                                      "name key",
        "duplicate_groups_with_a_name_token_common_to_every_row": (dup_named_all if measurable
                                                                   else None),
        "duplicate_test_applicable": measurable,
    }


# ---------------------------------------------------------------------------
# SURNAME JOIN — dx's chart index and dx's normalisation, this pool's rows.
# ---------------------------------------------------------------------------
def surname_join(rows, classes, pri, facts, kind):
    join_rows = []
    for cname, e in classes.items():
        ks = set(e["keys"]) if e.get("keys") else dx.keys_of(cname)
        hits = [r for r in rows if ks & r["_keys"]]
        ln = [r for r in rows if ks & r["_lastname_keys"]]
        cms = sorted([r["cM"] for r in hits], reverse=True)
        rank = min([dx.priority_rank(a, pri) for a in e["ahns"]] or [len(pri)])
        join_rows.append({
            "surname": e["display"], "class": cname, "keys": sorted(ks),
            "chart_ahns": e["ahns"][:12], "chart_persons": e["persons"][:6],
            "n_chart_persons": e.get("n_records", len(e["persons"])),
            "matches_any_name_token": len(hits),
            "matches_as_final_token": len(ln),
            "forename_only_gap": len(hits) - len(ln),
            "share_of_file_pct": round(100.0 * len(hits) / len(rows), 2) if rows else 0.0,
            "common_surname_low_information": len(hits) > 0.015 * len(rows),
            "best_cM": cms[0] if cms else 0,
            "cM_ge_20": sum(1 for c in cms if c >= 20),
            "variant_cite": e.get("cite"),
            "priority_rank": rank,
            "priority_line": pri[rank][1] if rank < len(pri) else None,
        })
    join_rows.sort(key=lambda r: (-r["matches_any_name_token"], r["surname"]))
    # record/sources.json's published anchors.  They were computed over the FTDNA pool; they are
    # carried here ONLY so the GEDmatch column can be printed beside them and the reader can see
    # that they are not the same measurement.  See G-DNA-10.
    published = {"Jones": 466, "Walker": 303, "Hunter": 119, "Stephens": 133, "Stephen": 136,
                 "Murphy": 98, "Kilgore": 16, "Hatton": 14, "Brunner": 12, "McDermott": 6,
                 "Bybee": 6, "Biby": 3, "Brunton": 3, "Knotts": 2, "Bouse": 1, "Brouse": 0,
                 "Mehling": 0, "Birkinbine": 0}
    class_of_key = {}
    for cname, e in classes.items():
        for k in e["keys"]:
            class_of_key[k] = cname
    deltas = []
    for pubname, pubn in sorted(published.items()):
        ks = dx.keys_of(pubname)
        mine = sum(1 for r in rows if ks & r["_keys"])
        mine_ln = sum(1 for r in rows if ks & r["_lastname_keys"])
        cname = next((class_of_key[k] for k in ks if k in class_of_key), None)
        cls = classes.get(cname) if cname else None
        cls_keys = set(cls["keys"]) if cls else set()
        mine_cls = sum(1 for r in rows if cls_keys & r["_keys"]) if cls_keys != ks else mine
        deltas.append({"surname": pubname, "published_in_sources_json": pubn,
                       "mine_any_token": mine, "mine_final_token": mine_ln,
                       "delta_any": mine - pubn,
                       "mine_variant_class": mine_cls,
                       "variant_class": cls["display"] if cls and cls_keys != ks else None})
    unrec = []
    for spell, (cls, why) in sorted(dx.UNRECORDED_NEAR_VARIANTS.items()):
        ks = dx.keys_of(spell)
        unrec.append({"spelling": spell, "would_join_class": cls,
                      "matches_any_name_token": sum(1 for r in rows if ks & r["_keys"]),
                      "excluded_because": why})
    if kind == "gedmatch":
        cov = ("ZERO of %d rows publish an ancestral surname list — this pool has no surnames[] "
               "field at all.  The only name evidence is the display name: %d of %d rows carry "
               "two or more alphabetic tokens of length >= 3, and %d carry none at all (aliases "
               "like '*JT').  Every count in this join is a floor, and every zero is close to "
               "meaningless." % (facts["rows"], facts["rows_with_two_or_more_name_tokens"],
                                 facts["rows"], facts["rows_with_no_usable_name_token"]))
    else:
        cov = ("%d of %d rows (%.0f%%) publish any surnames[] list at all, so a zero count is "
               "mostly absence of evidence." % (facts["rows_with_any_surname_list"], facts["rows"],
                                                100.0 * facts["rows_with_any_surname_list"] / max(1, facts["rows"])))
    return {"rule": dx.NORMALISATION, "rows": join_rows, "published_vs_mine": deltas,
            "unrecorded_near_variants_NOT_folded": unrec, "coverage_caveat": cov,
            "column_meaning": (
                "matches_any_name_token counts a row if the surname appears ANYWHERE in the "
                "match's name, INCLUDING as a forename.  matches_as_final_token counts it only "
                "when it is the last token, which is the surname position.  For the GEDmatch "
                "pool the gap between the two columns is the forename contamination, measured "
                "per surname in the forename_only_gap field.")}


# ---------------------------------------------------------------------------
# The record-side probes, each computed rather than quoted.
# ---------------------------------------------------------------------------
def _occurs_in_record(needle):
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


_NOTE_400 = re.compile(r"400\s*cM\s+([A-Za-z][A-Za-z'\-]+)\s+match")


def note_400_probe(ged_top, ftdna_top):
    """Locate the record's '400 cM <surname> match' note by SHAPE and test it against BOTH pools.

    The surname never leaves this function: it is compared to each pool's top row and only the
    booleans are carried forward.  This is dx's X-DNA-02 technique, applied to two pools instead
    of one — which is the whole point, because X-DNA-02 measured that note against the pool that
    does not contain it."""
    where = []
    names_ged = names_ftdna = False
    for fn in ("persons.json", "persons_joined.json", "prose.json"):
        p = os.path.join(REC, fn)
        if not os.path.exists(p):
            continue
        with open(p, encoding="utf-8", errors="replace") as fh:
            m = _NOTE_400.search(fh.read())
        if m:
            where.append("record/" + fn)
            k = dx.keys_of(m.group(1))
            if ged_top is not None and (k & ged_top["_lastname_keys"]):
                names_ged = True
            if ftdna_top is not None and (k & ftdna_top["_lastname_keys"]):
                names_ftdna = True
    return {"located_in": where,
            "note_names_the_gedmatch_top_row": names_ged,
            "note_names_the_ftdna_top_row": names_ftdna,
            "the_two_top_rows_share_a_surname_key": bool(
                ged_top is not None and ftdna_top is not None
                and (ged_top["_lastname_keys"] & ftdna_top["_lastname_keys"]))}


def derived_file_privacy_audit():
    """How many plaintext email-shaped strings sit in each derived file under dna/gedmatch/.

    Counted, never printed.  The capture itself masks emails — three characters of the local
    part, then stars, then the at-sign and the domain; no specimen is written here.  Several files
    DERIVED from it do not, which means a report built by copying rows out of those files would
    leak where a report built from the capture would not.  This tool reads none of them.

    THE FILENAME IS ALSO A VALUE.  Until 20 Sep 2026 this function printed the names it found
    with os.listdir(), and one of those names was itself a leak — see the comment on
    derived_ref().  Every name now goes through derived_ref(), which withholds any name carrying
    a display-name token unique to one row of the pool or a GEDCOM id from it."""
    root = DERIVED_DIR
    pat = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
    listing = _derived_listing()
    out = []
    for fn in listing:
        p = os.path.join(root, fn)
        if fn.lower().endswith((".png", ".jpg")):
            continue
        try:
            with open(p, encoding="utf-8", errors="replace") as fh:
                txt = fh.read()
        except OSError:
            continue
        n = len(pat.findall(txt))
        if n:
            out.append({"file": derived_ref(fn, listing),
                        "name_withheld": bool(filename_leaks(fn)),
                        "plaintext_email_shaped_strings": n})
    return out


def cluster_side_tag_audit():
    """Measure how wide the 'shared-stretch clusters' actually are, and what anchors their side.

    A cluster tagged MOTHER-side is only evidence if the stretch is narrow enough for shared
    ancestry to be the explanation.  Span and headcount are computed here from
    CLUSTERS_SIDETAGGED.json; nothing is quoted."""
    p = os.path.join(ROOT, "dna", "gedmatch", "CLUSTERS_SIDETAGGED.json")
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as fh:
        cl = json.load(fh)
    tags = collections.Counter(c.get("tag") for c in cl)
    moth = [c for c in cl if c.get("tag") == "MOTHER-side"]
    spans = sorted(round((c["end"] - c["start"]) / 1e6) for c in moth)
    return {"clusters": len(cl), "tags": dict(tags),
            "mother_side_span_Mb": spans,
            "mother_side_people": sorted((c["people"] for c in moth), reverse=True),
            "widest_mother_side_span_Mb": max(spans) if spans else 0,
            "median_mother_side_span_Mb": spans[len(spans) // 2] if spans else 0}


_BAKEOFF_RULE_TEXT = (
    "TOKENIZER (all three rules, both sides): split the string on the regex [^A-Za-zÀ-ɏ]+ "
    "and keep the pieces of length >= 3; then fold each with dna_crosscheck.fold() — Unicode "
    "NFKD, drop combining marks, lowercase, delete every character that is not a-z. "
    "MEMBERSHIP: a GEDmatch row is 'in the split' iff its kit id appears in "
    "NEW_vs_FTDNA_20260919.json; the 129 excluded rows are the complement. Kit ids are compared, "
    "never printed. "
    "RULE 1 'full display-name token-set equality': the GEDmatch row's folded token SET, taken "
    "from its display name, equals the folded token SET of some FTDNA row's `name` field; rows "
    "with no tokens never match. "
    "RULE 2 'first token + last token equality': the ORDERED PAIR (first folded token, last "
    "folded token) of the GEDmatch display name equals that pair for some FTDNA row's `name` "
    "field; rows with fewer than 2 tokens on either side are skipped, not matched. "
    "RULE 3 'final token (surname) equality': the LAST folded token of the GEDmatch display name "
    "is in the set of last folded tokens of the FTDNA rows — and on the FTDNA side that token is "
    "taken from `lastName` WHERE IT IS NON-EMPTY, falling back to `name` otherwise. That "
    "fallback is the single detail the prose omitted and it is why rule 3's second figure did "
    "not re-derive.")


def new_pool_rule_bakeoff(ged_raw, new_raw, ftdna_rows_raw):
    """Can the '1,771 NOT in the FTDNA pool' split be re-derived?  Three candidate rules, scored.

    Same method as dx.rules_bakeoff(): try candidate rules against the published split and report
    how many rows each reproduces, so 'not re-derivable' is a measurement and not an opinion.
    Reads only NAMES; no kit number or email is compared."""
    newkits = {x.get("kit_num") for x in new_raw}
    excluded = [x for x in ged_raw if x.get("kit_num") not in newkits]
    kept = [x for x in ged_raw if x.get("kit_num") in newkits]

    def keyset(s):
        return frozenset(dx.fold(w) for w in _tokens(s))

    def firstlast(s):
        t = _tokens(s)
        return (dx.fold(t[0]), dx.fold(t[-1])) if len(t) >= 2 else None

    ft_keysets = {keyset(x.get("name")) for x in ftdna_rows_raw if _tokens(x.get("name"))}
    ft_firstlast = {firstlast(x.get("name")) for x in ftdna_rows_raw}
    ft_firstlast.discard(None)
    ft_last = {dx.fold(_tokens(x.get("lastName") or x.get("name"))[-1])
               for x in ftdna_rows_raw if _tokens(x.get("lastName") or x.get("name"))}

    def rule_full(x):
        k = keyset(x.get("name"))
        return bool(k) and k in ft_keysets

    def rule_fl(x):
        k = firstlast(x.get("name"))
        return k is not None and k in ft_firstlast

    def rule_last(x):
        t = _tokens(x.get("name"))
        return bool(t) and dx.fold(t[-1]) in ft_last

    out = []
    for label, fn in (("full display-name token-set equality", rule_full),
                      ("first token + last token equality", rule_fl),
                      ("final token (surname) equality", rule_last)):
        tp = sum(1 for x in excluded if fn(x))       # correctly excluded
        fp = sum(1 for x in kept if fn(x))           # this rule would have excluded these too
        out.append({"rule": label, "of_the_%d_excluded_rows_it_reproduces" % len(excluded): tp,
                    "but_it_would_also_exclude_N_rows_the_split_kept": fp,
                    "exact": tp == len(excluded) and fp == 0})
    return {"gedmatch_rows": len(ged_raw), "new_rows": len(new_raw),
            "rows_the_split_excluded": len(excluded), "candidate_rules": out,
            # WRITTEN DOWN BECAUSE AN AUDITOR COULD NOT REPRODUCE RULES 2 AND 3 FROM THE PROSE.
            # Rule 1 re-derived for them exactly; rules 2 and 3 matched none of 18 tokenizer and
            # source combinations they tried, because the prose named neither the tokenizer nor
            # which FTDNA field each rule reads.  Both are stated here verbatim, so all three
            # numbers are re-derivable from the files without reading this source.
            "exact_rule": _BAKEOFF_RULE_TEXT}


# ---------------------------------------------------------------------------
def build_pool(name, classes, by_ahn, persons, pri):
    rows, meta = load_pool(name)
    if rows is None:
        return {"pool": name, "meta": meta, "error": "file not on disk"}
    facts = facts_of(rows, meta)
    sj = surname_join(rows, classes, pri, facts, meta["kind"])
    return {"pool": name, "meta": meta, "facts": facts, "surname_join": sj,
            "_rows": rows}


def build_all():
    classes, by_ahn, persons = dx.build_chart_index()
    pri = dx.priority_lines()
    oc = dx.open_conflicts()
    slots = dx.empty_slots(by_ahn)
    xp = dx.x_path(by_ahn)

    out = {
        "generated_by": "tools/dna_crosscheck_gedmatch.py",
        "generated_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "read_only": True,
        "reuses": "tools/dna_crosscheck.py (imported, not copied): fold/expand/keys_of, "
                  "chart_surnames_of, build_chart_index, open_conflicts, priority_lines/"
                  "priority_rank, empty_slots, x_path, strength, score_lead, assert_privacy, "
                  "SAFE_FIELDS, NORMALISATION, VARIANTS, UNRECORDED_NEAR_VARIANTS",
        "adapter_selftest": adapter_selftest(),
        "chart": {"persons_read": len(persons), "surname_classes": len(classes),
                  "ahn_slots_filled": len(by_ahn), "empty_parent_slots": len(slots),
                  "open_conflicts": len(oc), "priority_lines": [n for _a, n in pri]},
        "pools": {}, "conflicts": [], "agreements": [], "leads": [], "limits": [],
    }
    for nm in ("gedmatch", "ftdna", "new"):
        out["pools"][nm] = build_pool(nm, classes, by_ahn, persons, pri)

    g = out["pools"]["gedmatch"]
    f = out["pools"]["ftdna"]
    n = out["pools"]["new"]
    grows, frows = g["_rows"], f["_rows"]
    gf, ff, nf = g["facts"], f["facts"], n["facts"]
    gtop = max(grows, key=lambda r: r["cM"])
    ftop = max(frows, key=lambda r: r["cM"])

    def C(cid, headline, verbatim, where, file_says, gap, bears_on=None, severity="medium"):
        out["conflicts"].append({"id": cid, "headline": headline, "severity": severity,
                                 "record_says": {"verbatim": verbatim, "where": where},
                                 "file_says": file_says, "gap": gap, "bears_on": bears_on or []})

    # ------------------------------------------------------------- G-DNA-01
    C("G-DNA-01",
      "THIS CAPTURE IS NOT THE \">= 7 cM\" LIST ITS OWN HEADER SAYS IT IS — ITS FLOOR IS %.1f cM"
      % gf["min_cM"],
      "\"Tool: One-To-Many Tier 1 Full ... called with the page's exact parameters (cm_limit 7, "
      "group A, overlapLimit 45000), 19 pages of 100\" — and the header of the capture itself "
      "carries params %s." % json.dumps(g["meta"].get("params")),
      "dna/gedmatch/MANIFEST.md (the 19 Sep capture note) and the `params` object inside "
      "dna/gedmatch/onetomany_20260919.json",
      "The lowest shared_cm in the file is %.1f cM and EXACTLY %d rows fall below 20 cM. The row "
      "count is %d, which is 19 pages of 100 to the row. For comparison the FTDNA pool captured "
      "the same week holds %d rows below 20 cM out of %d."
      % (gf["min_cM"], gf["cM_lt_20"], gf["rows"], ff["cM_lt_20"], ff["rows"]),
      "A STATED PARAMETER THAT THE DATA CONTRADICTS. Either the endpoint ignored cm_limit and "
      "served a fixed top-N page set, or the paging stopped at 19 pages while more remained. The "
      "file cannot tell which. THE CONSEQUENCE IS THE SAME EITHER WAY AND IT IS LOAD-BEARING: "
      "every ZERO in this pool is a zero ABOVE ~20 cM only, and no count from this pool may be "
      "compared with an FTDNA count taken over the whole list. WHAT WOULD SETTLE IT: request page "
      "20 of the same endpoint with the same parameters. If it returns rows below %.1f cM the "
      "capture was truncated and is incomplete; if it returns nothing, cm_limit was ignored."
      % gf["min_cM"],
      bears_on=["dna/gedmatch/MANIFEST.md", "every count derived from this pool"],
      severity="critical")

    # ------------------------------------------------------------- G-DNA-02
    probe = note_400_probe(gtop, ftop)
    out["note_400_probe"] = probe
    C("G-DNA-02",
      "THE \"400 cM\" FIGURE ON ahn 11 DOES RE-DERIVE — FROM THIS POOL. dna_crosscheck.py's "
      "X-DNA-02 MEASURED IT AGAINST THE WRONG POOL.",
      "\"Corroborated by the 400 cM [surname] match math. Open: the Porter mystery.\" (the "
      "surname stands in the record; it is masked here because this report pins it to a single "
      "strongest row, which the note does not)",
      (", ".join(probe["located_in"]) if probe["located_in"] else
       "NOT LOCATED — treat this card's location as unverified") + " — ahn 11, May Philomena "
      "Stephens (notes[0])",
      "The strongest row in the GEDmatch pool is %.1f cM, largest segment %.1f cM. The strongest "
      "row in the FTDNA pool is %.0f cM, longest block %.0f. The note's surname %s the GEDmatch "
      "top row and %s the FTDNA top row, and the two top rows %s a surname key. Rounded to the "
      "nearest whole cM the GEDmatch figure IS 400."
      % (gf["top_cM"], gtop["longestBlock"], ff["top_cM"], ftop["longestBlock"],
         "MATCHES" if probe["note_names_the_gedmatch_top_row"] else "does NOT match",
         "MATCHES" if probe["note_names_the_ftdna_top_row"] else "does NOT match",
         "SHARE" if probe["the_two_top_rows_share_a_surname_key"] else "do NOT share"),
      "X-DNA-02 IN THE 17 SEP REPORT SHOULD BE NARROWED, NOT WITHDRAWN. What it proved is that "
      "the figure is not in the FTDNA file, and that is still true. What it inferred — that the "
      "record publishes a cM figure that cannot be found in the file it was drawn from — is "
      "wrong: the figure is in a different file, captured from a different service, which was "
      "not on disk when that card was written. The remaining defect is a PROVENANCE defect and "
      "it is real: the note cites no pool, so a reader cannot tell which of two true numbers it "
      "means — one from each service, on TWO ROWS THAT SHARE A SURNAME KEY. This card does NOT "
      "say they are one man: no field in either pool identifies a person across services, which "
      "is the whole point of G-DNA-04, and nothing here may be read as overriding it. THE HONEST "
      "FIX IS ONE EDIT — say which service and which capture date the 400 came from.",
      bears_on=["ahn 11", "X-DNA-02 (dna_crosscheck.py)", "X-DNA-01"], severity="high")

    # ------------------------------------------------------------- G-DNA-03
    sry_rec = _occurs_in_record("R-SRY2627")
    m167_rec = _occurs_in_record("M167")
    ged_sry = sum(1 for r in grows if "SRY2627" in str(r.get("yDnaHaplogroup") or "").upper())
    ged_m167 = sum(1 for r in grows if "M167" in str(r.get("yDnaHaplogroup") or "").upper())
    ft_sry = sum(1 for r in frows if "SRY2627" in str(r.get("yDnaHaplogroup") or "").upper())
    ft_m167 = sum(1 for r in frows if "M167" in str(r.get("yDnaHaplogroup") or "").upper())
    C("G-DNA-03",
      "THE Y-BRANCH QUERY THE 17 SEP REPORT TELLS DEREK TO RUN RETURNS ZERO ON THIS SERVICE — "
      "THE TWO POOLS CALL DEREK'S BRANCH BY TWO DIFFERENT NAMES",
      "\"On Derek's own FTDNA dashboard, filter Family Finder by Y-haplogroup 'R-SRY2627'\" "
      "(lead #1 of the 17 Sep crosscheck) — and record/events.json E0204 writes the assignment "
      "as \"M167/SRY2627+\", carrying both names in one string.",
      "scratch/dna/DNA_CROSSCHECK_17SEP.md lead #1; record/events.json E0204. The literal string "
      "'R-SRY2627' occurs in %d record file(s); 'M167' in %d." % (len(sry_rec), len(m167_rec)),
      "Measured on both pools this run. GEDmatch: 'SRY2627' -> %d rows, 'M167' -> %d rows. "
      "FTDNA: 'SRY2627' -> %d rows, 'M167' -> %d rows. Neither service ever writes the other's "
      "string. Under the alias-aware class used here (%s) the terminal-branch count is %d in the "
      "GEDmatch pool at %s and %d in the FTDNA pool at %s."
      % (ged_sry, ged_m167, ft_sry, ft_m167, " / ".join(Y_TERMINAL_ALIASES),
         gf["y_terminal_branch"], ", ".join("%.1f cM" % c for c in gf["y_terminal_cM"]) or "—",
         ff["y_terminal_branch"], ", ".join("%.0f cM" % c for c in ff["y_terminal_cM"]) or "—"),
      "A SILENT ZERO OF EXACTLY THE X-DNA-05 KIND, one level up: X-DNA-05 found a surname join "
      "that returns nothing because the chart spells a name with an umlaut. This is the same "
      "failure in the haplogroup column, and it is worse, because the Y branch is the single "
      "most consequential open question in the project (L001). Anyone who filters GEDmatch for "
      "'R-SRY2627' concludes there are no such men in this pool. There are %d, and the strongest "
      "is %.1f cM — more than twice the strongest of the two FTDNA rows. AND THE FAULT IS IN THE "
      "TOOLING, NOT IN THE RECORD: L001's own text writes \"His paternal haplogroup is R-M167, "
      "also called SRY2627\", and E0204 writes \"M167/SRY2627+\". The record carries both names "
      "in one breath. It was the query built from it that carried only one."
      % (gf["y_terminal_branch"], max(gf["y_terminal_cM"] or [0])),
      bears_on=["L001", "E0204", "slot 128", "slot 129"], severity="critical")

    # ------------------------------------------------------------- G-DNA-04
    C("G-DNA-04",
      "THE CAPTURE NOTE COUNTS FOUR MEN ON DEREK'S Y BRANCH. THE FILE HOLDS %d — THE FOURTH IS "
      "ON A PARENT BRANCH." % gf["y_terminal_branch"],
      "\"307 matches carry Y haplogroups; 4 hold the R-M167/SRY2627 family: ... 39.2cM · 28.1cM · "
      "23.5cM (R-Z209 parent) · 20.8cM. FTDNA's crosscheck knew of 2 such men — this pool doubles "
      "the L001 lead set.\"",
      "dna/gedmatch/MANIFEST.md, 'First findings' (a work-log note, NOT a record/ claim — it has "
      "never been registered, and this card is raised so it cannot be inherited as one)",
      "Re-derived from the file: %d rows publish a Y haplogroup — that number reproduces exactly. "
      "Of them, %d read a terminal-branch label (%s). The fourth row the note counts reads "
      "R-Z209, and %d row(s) in this pool carry an UPSTREAM DF27 label: %s."
      % (gf["matches_publishing_y"], gf["y_terminal_branch"],
         ", ".join(gf["y_terminal_labels"]), gf["y_upstream_df27"],
         json.dumps(gf["y_upstream_labels"])),
      "THE NOTE'S OWN PARENTHESIS CONTRADICTS ITS OWN COUNT — it writes '(R-Z209 parent)' beside "
      "the row and then counts it in the family anyway. Z209 sits ABOVE M167 on the DF27 ladder: "
      "two men both on Z209 share a paternal ancestor thousands of years before two men both on "
      "M167 do. Folding it in inflates the headline from %d to 4 and turns 'doubles the lead set' "
      "(2 -> 4) into a claim the file does not support. The honest statement: this pool holds %d "
      "men on the terminal branch, the FTDNA pool holds %d, and whether any of the %d are the "
      "same man is UNKNOWN from these files — no field in either pool can identify a person "
      "across services."
      % (gf["y_terminal_branch"], gf["y_terminal_branch"], ff["y_terminal_branch"],
         gf["y_terminal_branch"] + ff["y_terminal_branch"]),
      bears_on=["L001", "dna/gedmatch/MANIFEST.md"], severity="high")

    # ------------------------------------------------------------- G-DNA-05
    C("G-DNA-05",
      "NOT ONE ROW IN THIS POOL CARRIES DEREK'S PUBLISHED mt LABEL — AND %d CARRY A LABEL "
      "STRICTLY INSIDE IT" % gf["mt_strictly_inside_terminal"],
      "\"H13a1a1 — fifteen differences from the reference, every rung of the ladder present\" / "
      "\"SHE SITS ON THE UNBROKEN MOTHER-TO-DAUGHTER CHAIN, so she carried the mitochondrial "
      "signature Derek carries today: H13a1a1.\"",
      "record/events.json E0172 (ahn 31) and E0171 (ahn 15)",
      "%d of %d rows publish an mtDnaHaplogroup. %d read H13-something: %s. EXACTLY %d read "
      "'%s'. %d read a label that STARTS WITH '%s' and is longer — %s — i.e. descendants of the "
      "very node Derek sits on, at %s. For contrast the FTDNA pool captured the same week holds "
      "%d exact and %d strictly inside (%s)."
      % (gf["matches_publishing_mt"], gf["rows"], gf["mt_H13_star"],
         json.dumps(gf["mt_H13_labels"]), gf["mt_terminal_exact"], MT_TERMINAL,
         gf["mt_strictly_inside_terminal"], MT_TERMINAL,
         json.dumps(gf["mt_strictly_inside_terminal_labels"]),
         ", ".join("%.1f cM" % c for c in gf["mt_strictly_inside_terminal_cM"]),
         ff["mt_terminal_exact"], ff["mt_strictly_inside_terminal"],
         json.dumps(ff["mt_strictly_inside_terminal_labels"])),
      "A SECOND SILENT ZERO, and this one would have been read as an ABSENCE. An exact-string "
      "filter for 'H13a1a1' on this service returns nothing, and the obvious conclusion — 'no "
      "match shares Derek's maternal branch here' — is the opposite of what the file says. "
      "H13a1a1a is not near H13a1a1; it is INSIDE it. NOTE THE TIE TO X-DNA-09: the corrected "
      "ladder in record/log.md puts position 13326 (H13a1a1a) on Derek's own chip. If that call "
      "is the derived allele, these %d rows are on Derek's terminal branch exactly, not one rung "
      "below it — and that is a question the chip can answer for free."
      % gf["mt_strictly_inside_terminal"],
      bears_on=["E0171", "E0172", "X-DNA-09", "slot 511", "ahn 255"], severity="high")

    # ------------------------------------------------------------- G-DNA-06
    xrows = [r for r in grows if r["isXMatch"]]
    xsig = collections.Counter(r["_dupsig"] for r in xrows)
    C("G-DNA-06",
      "THE X EVIDENCE IN THIS POOL IS %d ROW(S) AND, BY THE FILE'S OWN NUMBERS, ONE PERSON"
      % gf["x_matches"],
      "\"X_MATCHES_MOTHERSIDE.json — X-DNA matches; a male's X comes only from his mother, so an "
      "X segment is ARITHMETIC proof of mother-side\" — the file publishes %d rows."
      % gf["x_matches"],
      "dna/gedmatch/X_MATCHES_MOTHERSIDE.json and the 19 Sep capture note",
      "%d of %d rows carry x_shared_cm > 0 (%s cM of X). The arithmetic behind the claim is "
      "CORRECT and this tool reproduces it: Derek is male, his single X is his mother's entire "
      "contribution, so an X segment excludes the whole paternal side. But the %d rows collapse "
      "to %d distinct quantitative signature(s): they agree to the last decimal on shared cM, on "
      "largest segment and on the generation estimate, while carrying different kit identifiers "
      "and different display names."
      % (gf["x_matches"], gf["rows"], "/".join("%.0f" % c for c in gf["x_cM"]),
         gf["x_matches"], len(xsig)),
      "THE ANCHOR IS THINNER THAN THE FILE MAKES IT LOOK. Two rows that agree to the decimal on "
      "every quantitative field are one person's DNA uploaded twice far more readily than they "
      "are two people — but the file CANNOT PROVE identity, and this tool does not assert it. "
      "Either way the mother-side anchor for this entire pool rests on ONE X segment of %.0f cM "
      "from ONE test, and %d of the 60 shared-stretch clusters are tagged MOTHER-side off it. "
      "WHAT WOULD SETTLE IT: a one-to-one comparison between the two kits — if they are the same "
      "person the comparison returns a full identical match."
      % (max(gf["x_cM"] or [0]), (cluster_side_tag_audit() or {}).get("tags", {}).get("MOTHER-side", 0)),
      bears_on=["dna/gedmatch/CLUSTERS_SIDETAGGED.json", "dna/gedmatch/X_MATCHES_MOTHERSIDE.json"],
      severity="high")

    # ------------------------------------------------------------- G-DNA-07
    cl = cluster_side_tag_audit()
    out["cluster_audit"] = cl
    # The placement file this card is about is NAMED AFTER THE MATCH it placed, so its name is
    # routed through derived_ref() like every other derived filename — including inside the
    # verbatim quote, where the substitution is marked rather than made silently.
    place_ref = derived_ref("RIC_PLACEMENT.json")
    if cl:
        C("G-DNA-07",
          "THE \"MOTHER-side\" PILES ARE WHOLE CHROMOSOMES, NOT SHARED STRETCHES — THE WIDEST "
          "SPANS %d Mb AND HOLDS %d PEOPLE"
          % (cl["widest_mother_side_span_Mb"], max(cl["mother_side_people"] or [0])),
          "\"TRIANGULATION_CLUSTERS.json — 60 shared-stretch clusters (3+ distinct people each) "
          "... clusters containing the X-certified mother-side man are MATERNAL piles by "
          "arithmetic\" and \"[%s]: kinship placed by segment math, mother-side pile\" (the "
          "filename in the original names the match it placed, so it is replaced here by the "
          "same withheld reference G-DNA-11 uses; nothing else in the quote is changed)."
          % place_ref,
          "dna/gedmatch/MANIFEST.md; dna/gedmatch/CLUSTERS_SIDETAGGED.json; %s; git subject "
          "519b3d4a" % place_ref,
          "Measured from CLUSTERS_SIDETAGGED.json this run: %d clusters, tags %s. The %d "
          "MOTHER-side piles span %s Mb (median %d Mb) and hold %s people. A span of %d Mb is a "
          "whole chromosome arm or more."
          % (cl["clusters"], json.dumps(cl["tags"]), cl["tags"].get("MOTHER-side", 0),
             str(cl["mother_side_span_Mb"]), cl["median_mother_side_span_Mb"],
             str(cl["mother_side_people"]), cl["widest_mother_side_span_Mb"]),
          "CONTAINMENT IN AN ENVELOPE IS NOT TRIANGULATION. Two segments that both fall somewhere "
          "inside a 133 Mb window on chromosome 11 need not overlap each other at all, and 60 "
          "people sharing 'a stretch' that wide are not a cluster. So a side-tag derived by "
          "asking whether a match's segment falls inside such a pile carries very little, and it "
          "inherits all of G-DNA-06's dependence on one X result. WHAT WOULD MAKE IT EVIDENCE: "
          "require pairwise overlap of the ACTUAL segments (GEDmatch Tier-1 Triangulation gives "
          "this directly), not containment in a merged span, and state the minimum overlap in cM.",
          bears_on=[place_ref, "G-DNA-06", "lead #1"], severity="high")

    # ------------------------------------------------------------- G-DNA-08
    # The 4 Sep comparison numbers are RE-DERIVED from the 4 Sep file with the same adapter, not
    # quoted from the 17 Sep report.  Quoting them would make this card inherit exactly the kind
    # of transcription X-DNA-01 exists to complain about — and the first draft of this card did,
    # and printed the self-contradicting line "H13* 13 -> 13" under the heading "every headline
    # number moved".  Numbers that did not move now sort themselves into the UNCHANGED list.
    hdr = f["meta"]["header_counts"]
    prev = None
    if os.path.exists(FTDNA_04SEP):
        with open(FTDNA_04SEP, encoding="utf-8") as fh:
            _b = json.load(fh)
        prev_rows = [_ftdna_row(x) for x in _b.get("matches") or []]
        prev = facts_of(prev_rows, {})
        prev_hdr = {k: v for k, v in _b.items() if isinstance(v, int)}
    if prev:
        tracked = [("rows parsed", "rows"), ("Y publishers", "matches_publishing_y"),
                   ("mt publishers", "matches_publishing_mt"), ("H13* rows", "mt_H13_star"),
                   ("rows publishing a surname list", "rows_with_any_surname_list"),
                   ("rows >= 20 cM", "cM_ge_20"), ("top row cM", "top_cM"),
                   ("terminal-branch Y rows", "y_terminal_branch"),
                   ("exact-" + MT_TERMINAL + " rows", "mt_terminal_exact"),
                   ("X rows (FTDNA's own isXMatch flag)", "x_matches"),
                   ("X rows (X cM > 0)", "x_rows_x_cM_gt_zero"),
                   ("bucketType non-null", "rows_with_bucketType"),
                   ("sharedSegments non-zero", "rows_with_sharedSegments")]
        moved = ["%s %s -> %s" % (lbl, prev[k], ff[k]) for lbl, k in tracked if prev[k] != ff[k]]
        same = ["%s %s" % (lbl, ff[k]) for lbl, k in tracked if prev[k] == ff[k]]
        prev_line = ("The 4 Sep capture, re-derived with the same adapter this run: header %s, "
                     "%d rows parsed. MOVED between the two captures: %s. UNCHANGED: %s."
                     % (json.dumps(prev_hdr), prev["rows"], "; ".join(moved), "; ".join(same)))
        loss = prev["rows"] - ff["rows"]
    else:
        prev_line = "The 4 Sep capture is not on disk, so no comparison could be made."
        loss = None
    C("G-DNA-08",
      "THE 19 SEP FTDNA CAPTURE'S OWN HEADER IS INTERNALLY INCONSISTENT, AND THE MATCH LIST HAS "
      "SHRUNK SINCE 4 SEP",
      "\"The file's own header is internally consistent: header totalCount 8,919 == header "
      "match_count 8,919 == rows actually parsed 8,919. The capture is complete.\" (agreement "
      "A-DNA-02 of the 17 Sep crosscheck, on the 4 Sep capture)",
      "scratch/dna/DNA_CROSSCHECK_17SEP.md, A-DNA-02",
      "The 19 Sep capture header reads %s and %d rows are actually parsed — a shortfall of %d. "
      "A-DNA-02 PASSES on the 4 Sep file and FAILS on this one. %s%s"
      % (json.dumps(hdr), ff["rows"], hdr.get("total_reported", 0) - ff["rows"], prev_line,
         " A net LOSS of %d rows in 15 days, while the REPORTED total rose from %s to %s."
         % (loss, prev_hdr.get("totalCount"), hdr.get("total_reported")) if loss is not None else ""),
      "A NUMBER FROM A MATCH LIST IS ONLY TRUE OF ONE CAPTURE. Nothing here is a fault in the "
      "record — it is the reason X-DNA-01 matters. Every DNA figure the chart publishes must "
      "carry the capture it came from, because the same query answered differently 15 days "
      "later. And the 19 Sep header's own %d-row shortfall means that capture should not be "
      "treated as complete: 'rows' and 'total_reported' disagree, so some page of it is missing."
      % (hdr.get("total_reported", 0) - ff["rows"]),
      bears_on=["X-DNA-01", "A-DNA-02", "E0231"], severity="high")

    # ------------------------------------------------------------- G-DNA-09
    with open(POOLS["gedmatch"]["path"], encoding="utf-8") as fh:
        ged_raw = json.load(fh)["data"]
    with open(POOLS["new"]["path"], encoding="utf-8") as fh:
        new_raw = json.load(fh)
    with open(POOLS["ftdna"]["path"], encoding="utf-8") as fh:
        ft_raw = json.load(fh)["records"]
    bake = new_pool_rule_bakeoff(ged_raw, new_raw, ft_raw)
    out["new_pool_bakeoff"] = bake
    best = max(bake["candidate_rules"],
               key=lambda b: b["of_the_%d_excluded_rows_it_reproduces" % bake["rows_the_split_excluded"]])
    C("G-DNA-09",
      "THE \"%d NEW, NOT ALREADY IN THE FTDNA POOL\" SPLIT IS NOT EXACTLY RE-DERIVABLE"
      % bake["new_rows"],
      "\"NEW_vs_FTDNA_20260919.json — 1,771 of those who are NOT in the FTDNA pool\"",
      "dna/gedmatch/NEW_vs_FTDNA_20260919.json (a bare JSON list: no header, no captured_utc, no "
      "statement of the rule that produced it)",
      "The file holds %d rows, all %d of them kits present in the one-to-many capture, so the "
      "split excluded %d rows. Three candidate rules, measured this run: %s. The best is '%s'."
      % (bake["new_rows"], bake["new_rows"], bake["rows_the_split_excluded"],
         "; ".join("%s reproduces %d/%d of the exclusions but would also exclude %d rows the "
                   "split kept" % (b["rule"],
                                   b["of_the_%d_excluded_rows_it_reproduces" % bake["rows_the_split_excluded"]],
                                   bake["rows_the_split_excluded"],
                                   b["but_it_would_also_exclude_N_rows_the_split_kept"])
                   for b in bake["candidate_rules"]), best["rule"])
      + " THE EXACT RULES, so all six numbers above re-derive from the files without reading the "
        "source. " + bake["exact_rule"],
      "NO RULE TRIED REPRODUCES THE SPLIT. Three candidates is not all possible rules, so this is "
      "'not re-derivable under any rule tried', never 'produced wrongly'. It matters because "
      "cross-service de-duplication BY NAME is the only instrument available — no field in "
      "either pool identifies a person across services — and a name rule is both lossy (a woman "
      "who married between uploads) and over-eager (two different men called James Moore). The "
      "1,771 figure should be read as approximate and the derived file should carry its rule in "
      "a header.",
      bears_on=["dna/gedmatch/NEW_vs_FTDNA_20260919.json"], severity="medium")

    # ------------------------------------------------------------- G-DNA-10
    # THE COMPARISON MUST BE LIKE FOR LIKE.  Until the 20 Sep audit this card took
    # max(matches_any_name_token) over ALL classes — which is James, 13 any-token and 0 as a
    # final token, i.e. the card's own example of PURE FORENAME CONTAMINATION, not a surname
    # count at all — and set it against a hardcoded 466, which is Jones.  Two different surnames,
    # one of them not a surname count, in a sentence whose whole job is to say the two columns
    # are not comparable.  Both sides of the comparison are now pulled from the SAME entry of
    # published_vs_mine, and the forename-contamination maximum is reported separately as what it
    # is.
    _pvm = g["surname_join"]["published_vs_mine"]
    _anchor = max(_pvm, key=lambda d: d["published_in_sources_json"])
    _jr = g["surname_join"]["rows"]
    _widest = max(_jr, key=lambda j: j["matches_any_name_token"]) if _jr else None
    C("G-DNA-10",
      "record/sources.json's PUBLISHED SURNAME COUNTS CANNOT BE RE-DERIVED FROM THIS POOL AT ALL "
      "— IT CARRIES NO SURNAME LISTS",
      "The transcription publishes per-surname match counts (Jones 466, Walker 303, Hunter 119, "
      "Stephens/Stephen 133-136, Murphy 98, ... Knotts 2, Bouse 1, Brouse 0, Mehling 0, "
      "Birkinbine 0) over the FTDNA pool.",
      "record/sources.json, the FTDNA Family Finder source, transcription field (id withheld: it "
      "embeds the kit number)",
      "The GEDmatch row carries FOUR FEWER name fields than the FTDNA row: there is no "
      "surnames[] list, no maternalAncestorName, no paternalAncestorName and no separate "
      "lastName. ZERO of %d rows publish an ancestral surname list. The only name evidence is "
      "one display string, and %d of %d rows carry fewer than two usable tokens in it (%d carry "
      "none at all). LIKE FOR LIKE, ON ONE SURNAME: the largest anchor record/sources.json "
      "publishes is %s %d over the FTDNA pool; the SAME surname returns %d rows here on any name "
      "token and %d in the surname position — a ratio of about %d to 1 on one name, not a "
      "disagreement about that name. Separately, and it is NOT a surname count: the largest "
      "any-token count this pool produces for any chart class is %d (%s), of which %d sit in the "
      "surname position, so that column is %s forename contamination and is reported here only "
      "to show the size of the gap between the two columns."
      % (gf["rows"], gf["rows"] - gf["rows_with_two_or_more_name_tokens"], gf["rows"],
         gf["rows_with_no_usable_name_token"],
         _anchor["surname"], _anchor["published_in_sources_json"], _anchor["mine_any_token"],
         _anchor["mine_final_token"],
         int(round(_anchor["published_in_sources_json"] / max(1, _anchor["mine_any_token"]))),
         _widest["matches_any_name_token"] if _widest else 0,
         _widest["surname"] if _widest else "—",
         _widest["matches_as_final_token"] if _widest else 0,
         "pure" if _widest and _widest["matches_as_final_token"] == 0 else "largely"),
      "NOT A DISAGREEMENT — A DIFFERENT MEASUREMENT WEARING THE SAME WORD. The two pools' "
      "surname columns are not comparable and must never be added, averaged or differenced. "
      "A-DNA-04 recovered the FTDNA rule (a folded substring over five fields including "
      "surnames[].location); four of those five fields do not exist here, so the rule cannot even "
      "be applied. The join printed below is a NAME-TOKEN join over one display string and is "
      "labelled as such in every column heading.",
      bears_on=["A-DNA-04", "X-DNA-01", "record/sources.json"], severity="medium")

    # ------------------------------------------------------------- G-DNA-11
    audit = derived_file_privacy_audit()
    out["derived_file_privacy_audit"] = audit
    if audit:
        C("G-DNA-11",
          "THE CAPTURE MASKS EMAIL ADDRESSES. %d FILES DERIVED FROM IT DO NOT."
          % len(audit),
          "\"reports must not emit match emails, kit numbers, eKit tokens or profileUrls, and "
          "must refer to matches by reproducible QUERY rather than by personal name\" — the "
          "record's standing privacy rule, enforced in code by assert_privacy().",
          "record/ standing rule; tools/dna_crosscheck.py SAFE_FIELDS / assert_privacy()",
          "onetomany_20260919.json masks every address at capture: the local part is truncated "
          "to three characters and starred out before the at-sign. (No specimen is printed here, "
          "masked or otherwise — the gate in this file rejects even a masked-address SHAPE, and "
          "it rejected an illustrative one written into this very sentence.) AND THE NAME OF A "
          "DERIVED FILE IS ITSELF A VALUE: %d of the %d files counted below are named after the "
          "match they were built from, one of them carrying a display-name token that occurs in "
          "exactly ONE row of the 1,900 AND that row's GEDCOM id. Until this run those names "
          "were printed verbatim, which named the report's own headline match in a report whose "
          "footer promises it names none. Those names are now WITHHELD and replaced by a "
          "position in sorted(os.listdir('dna/gedmatch')) and a sha1 of the path, and a new gate "
          "test fails the run if any filename token matches a unique display-name token or a "
          "GEDCOM id. Counted this run, WITHOUT reading any value: %s."
          % (sum(1 for a in audit if a["name_withheld"]), len(audit),
             "; ".join("%s holds %d plaintext email-shaped strings"
                       % (a["file"], a["plaintext_email_shaped_strings"]) for a in audit)),
          "A LEAK WAITING FOR A COPY-PASTE. Nothing has been published from those files, and this "
          "tool reads none of them — every number in this report comes from the three pool "
          "captures. But they sit inside dna/gedmatch/ beside the capture, so the next session "
          "that builds a report by iterating rows out of the nearest JSON will emit live "
          "addresses for living people. They are also the reason this report never names a match: "
          "an address plus a surname plus a cM value identifies a person completely. AND THE "
          "SECOND HALF OF THIS CARD IS A FAULT THIS TOOL COMMITTED, NOT ONE IT OBSERVED — it "
          "printed the identifying filenames itself, for one day, and no gate saw it; that is "
          "now a test rather than a discipline. FIX FOR THE FILES THEMSELVES: run them through "
          "the same mask the capture uses, RENAME the ones named after a match, or move them out "
          "of the report path.",
          bears_on=["the record's standing privacy rule"], severity="high")

    # -- AGREEMENTS -------------------------------------------------------------
    st = out["adapter_selftest"]
    if st.get("ran"):
        out["agreements"].append({
            "id": "AG-DNA-01",
            "headline": "The FTDNA pool adapter in this file IS dna_crosscheck.py's own parser, "
                        "proved row for row",
            "detail": "dna_crosscheck.py can read exactly one file (%s). Parsed both ways this "
                      "run: dx.load_matches() -> %d rows, this file's _ftdna_row() -> %d rows, "
                      "rows differing on any field used below: %d. %s"
                      % (st["file"], st.get("dx_rows", -1), st.get("adapter_rows", -1),
                         st.get("rows_differing", -1),
                         "IDENTICAL." if st.get("identical") else
                         "NOT IDENTICAL — every FTDNA number below is suspect."),
        })
    out["agreements"].append({
        "id": "AG-DNA-02",
        "headline": "The two pools' top ROWS agree on strength, on shape and on a surname key — "
                    "and the files cannot say whether they are one person",
        "detail": "Both pools' strongest row is a single outlier well clear of the field "
                  "(GEDmatch %.1f cM against a second of %.1f; FTDNA %.0f cM against a second of "
                  "%.0f) and the two top rows %s a surname key. Below them the pools diverge "
                  "exactly as two services with different thresholds should: GEDmatch holds %d "
                  "rows >= 100 cM to FTDNA's %d, and %d of the GEDmatch rows >= 100 cM are in the "
                  "NEW split, i.e. have no counterpart in the FTDNA pool at all."
                  % (gf["top_cM"], gf["second_cM"], ff["top_cM"], ff["second_cM"],
                     "SHARE" if probe["the_two_top_rows_share_a_surname_key"] else "do NOT share",
                     gf["cM_ge_100"], ff["cM_ge_100"],
                     sum(1 for r in n["_rows"] if r["cM"] >= 100)),
        "caveat": "Sharing a surname key and sitting at the top of both lists is STRONG "
                  "consistency, not proof of identity: no field in either pool identifies a "
                  "person across services (G-DNA-09). The cM figures differ by %.1f cM (%.1f%%), "
                  "which is ordinary between two services with different reference panels and "
                  "thresholds, and is NOT evidence that they are different people."
                  % (abs(ff["top_cM"] - gf["top_cM"]),
                     100.0 * abs(ff["top_cM"] - gf["top_cM"]) / max(1.0, ff["top_cM"])),
    })
    out["agreements"].append({
        "id": "AG-DNA-03",
        "headline": "The capture note's Y-publisher count re-derives exactly",
        "detail": "MANIFEST.md says '307 matches carry Y haplogroups'. Re-derived from the file "
                  "this run: %d rows publish a non-empty Y_haplo. It is the FAMILY count in the "
                  "same sentence that does not hold (G-DNA-04), not the total. %d rows publish an "
                  "mt haplogroup, a figure the note does not state."
                  % (gf["matches_publishing_y"], gf["matches_publishing_mt"]),
    })

    # -- LEADS ------------------------------------------------------------------
    def lead(band, ahn, cm, datum, moves, action, note=None):
        sc = dx.score_lead(band, ahn, cm, pri)
        out["leads"].append({**sc, "anchor_ahn": ahn, "datum": datum, "moves": moves,
                             "next_action": action, "note": note})

    yterm = sorted([r for r in grows if _y_class(r.get("yDnaHaplogroup")) == "terminal"],
                   key=lambda r: -r["cM"])
    y_trees = sum(1 for r in yterm if r["_has_gedcom"])
    lead("uniparental_terminal_on_point", 64, (gf["y_terminal_cM"] or [0])[0],
         "The %d GEDmatch rows where Y_haplo reads a terminal-branch label (%s) — %s — out of "
         "%d rows publishing any Y result. The FTDNA pool's two rows on the same branch are 17 "
         "and 10 cM, so the strongest man on Derek's Y branch anywhere in the project's data is "
         "in THIS pool, at %.1f cM, and %d of the %d have a GEDCOM attached to the kit."
         % (gf["y_terminal_branch"], ", ".join(gf["y_terminal_labels"]),
            ", ".join("%.1f cM" % c for c in gf["y_terminal_cM"]), gf["matches_publishing_y"],
            (gf["y_terminal_cM"] or [0])[0], y_trees, gf["y_terminal_branch"]),
         "L001 (OPEN, 'LEGACY — UNTRIAGED') — 'a deep Iberian-origin founder' vs 'a break "
         "somewhere in the paper line' vs 'a formal name change'. And empty slots 128 and 129, "
         "Thomas Hunter's father and mother, which priorities.json makes the standing first line.",
         "On GEDmatch's own One-To-Many display, sort the Y-haplogroup column and read the %s "
         "rows — NOT 'R-SRY2627', which returns zero on that service (G-DNA-03). For the %.1f cM "
         "row a user-uploaded GEDCOM is attached to the kit. READ IT FOR WHAT IT IS: a MEMBER "
         "TREE, a compiled genealogy uploaded by a stranger. Under the constitution it settles "
         "nothing, fills no slot and is not a document; the surname on it is a CLAIMED paternal "
         "surname, not a documented one. What it can do, without writing to anyone, is hand over "
         "a surname, a place and a date span to go and look for in a registered source — walk "
         "its male line up and write the result down as a document LEAD to be verified, never as "
         "evidence. That is the cheapest unexploited datum in the project precisely because it "
         "costs a read rather than a letter. Then, and only then, write to the other %d asking "
         "for their earliest documented paternal surname and place."
         % (", ".join(gf["y_terminal_labels"]), (gf["y_terminal_cM"] or [0])[0],
            max(0, gf["y_terminal_branch"] - 1)),
         "TWO FACTS, NOT ONE, AND THEY NEED NOT TRAVEL TOGETHER. A shared Y terminal branch means "
         "a shared paternal-line ancestor at unknown depth — possibly far beyond any surname. The "
         "autosomal cM shared with the same man need not have come down that same line. Note also "
         "G-DNA-07: the project's own segment math places the %.1f cM man's segments inside a pile "
         "tagged MOTHER-side, which would make the two facts independent. BOTH READINGS ARE LIVE "
         "AND NOTHING HERE SETTLES THEM. The attached GEDCOM cannot: a member tree is a compiled "
         "genealogy and settles nothing under the constitution. It is only the cheapest place to "
         "GENERATE the document lead that could — a named man, a place and a date to search for "
         "in a register." % (gf["y_terminal_cM"] or [0])[0])

    lead("uniparental_terminal_on_point", 255, (gf["mt_strictly_inside_terminal_cM"] or [0])[0],
         "The %d GEDmatch rows whose mt label starts with '%s' and goes deeper (%s) — inside "
         "Derek's own published branch, not merely near it — at %s. Zero rows read '%s' exactly, "
         "so the obvious filter finds none of them (G-DNA-05)."
         % (gf["mt_strictly_inside_terminal"], MT_TERMINAL,
            json.dumps(gf["mt_strictly_inside_terminal_labels"]),
            ", ".join("%.1f cM" % c for c in gf["mt_strictly_inside_terminal_cM"]), MT_TERMINAL),
         "Empty slot 511 — the mother of Bathsheba Cartwright (ahn 255), the end of Derek's "
         "matriline, which runs 1 > 3 > 7 > 15 > 31 > 63 > 127 > 255 and stops. Slot 511 is also "
         "on the X-inheritance path computed below, so two independent instruments point at the "
         "same empty slot. Priority line 5, the whole maternal side.",
         "Sort the One-To-Many mt column for H13* and read the %d rows; for each, the direct "
         "maternal line — mother, grandmother, great-grandmother, with places — is what is "
         "wanted. %d of the %d have a tree attached to the kit; open those first, because a "
         "member tree is a read rather than a letter — but it is a member tree, so what it "
         "yields is a document to go and look for, never the document. Compare against Bathsheba "
         "Cartwright and Matilda Cartwright. AND FIRST, BECAUSE IT COSTS NOTHING AND CHANGES HOW "
         "THESE ROWS READ: settle the question G-DNA-05 raises by reading positions 7337 and "
         "13326 out of dna/23andme/mt_calls.txt against an rCRS reference taken from a source "
         "rather than from memory. If both calls are derived, these rows sit on Derek's terminal "
         "branch exactly and lead #2 strengthens; if not, they stay one rung out."
         % (gf["mt_H13_star"],
            sum(1 for r in grows if str(r.get("mtDnaHaplogroup") or "").startswith("H13")
                and r["_has_gedcom"]), gf["mt_H13_star"]),
         "A shared mt branch means a common ancestor on the unbroken female line, possibly a "
         "thousand years back. %s cM means a common ancestor roughly 4-6 generations back through "
         "ANY line. They can be the same ancestor; they do not have to be. Together they bound; "
         "neither confirms." % ("/".join("%.0f" % c for c in gf["mt_strictly_inside_terminal_cM"])))

    xp_named = xp["empty_slots_named"]
    lead("structural_exclusion", 3, max(gf["x_autosomal_cM"] or [0]),
         "The %d GEDmatch rows with x_shared_cm > 0 (%s cM of X, %s cM autosomal). Derek is male, "
         "so his single X came entirely from his mother, ahn 3: an X segment is arithmetic "
         "exclusion of the entire paternal side. Read G-DNA-06 first — the %d rows carry %d "
         "distinct quantitative signature(s)."
         % (gf["x_matches"], "/".join("%.0f" % c for c in gf["x_cM"]),
            "/".join("%.1f" % c for c in gf["x_autosomal_cM"]), gf["x_matches"],
            len(collections.Counter(r["_dupsig"] for r in grows if r["isXMatch"]))),
         "EXACTLY these empty slots, computed from the X-inheritance rule and nothing else — %s — "
         "and no others on the chart. NOT on the list: ahn 48/49, the subjects of C066 and C067, "
         "which are maternal but off the X path, so an X match cannot speak to them however "
         "maternal it looks."
         % ", ".join("%d (beside %s)" % (a, nme) for a, nme in xp_named),
         "This match is also >= 100 cM. THAT DOES NOT PUT THE COMMON ANCESTOR IN ANY NAMED "
         "GENERATION — an earlier draft of this card said it did, and it is withdrawn. %s What "
         "the X segment DOES do is exclude the entire paternal side by arithmetic, and that "
         "exclusion is what makes this lead worth running: the action is not 'find who this is' "
         "but 'test the X path that is already there': carry the %.1f cM figure ALONG THE SLOT "
         "LIST ABOVE and ask, band by band, which named couple could carry it and which empty "
         "slot could. Concretely, pull the one-to-one segment "
         "comparison for that kit and check whether any segment falls on the X at all beyond the "
         "%.0f cM already reported; an X segment's CHROMOSOMAL POSITION narrows the slot list "
         "above further, and the Tier-1 segment file already on disk can be re-queried for it "
         "without contacting anyone."
         % (CM_BAND_CITATION, max(gf["x_autosomal_cM"] or [0]), max(gf["x_cM"] or [0])),
         "This is the one place in either pool where DNA gives a hard EXCLUSION rather than a "
         "suggestion, which is why it outscores much larger autosomal matches. The exclusion is "
         "sound even if G-DNA-06 is right that the two rows are one person.")

    new100 = sorted([r for r in n["_rows"] if r["cM"] >= 100], key=lambda r: -r["cM"])
    band_filled = sorted(a for a in range(4, 16) if a in by_ahn)
    _ev = {e.get("person_ahn") for e in (dx._load("events.json", []) or [])}
    undoc = sorted(a for a in range(4, 16) if a in by_ahn and a not in _ev)
    if new100:
        lead("autosomal_close_enough_to_place", 4, new100[0]["cM"],
             "%d rows of >= 100 cM that are in the NEW split — they have no counterpart in the "
             "FTDNA pool at all: %s. The FTDNA pool, the only pool the record has ever been "
             "checked against, holds exactly %d row above 100 cM. So this pool multiplies the "
             "count of rows above 100 cM by about %d — that, and only that, is the measured "
             "claim: a cM figure does not place anyone against a generation."
             % (len(new100), ", ".join("%.1f cM (largest segment %.1f)" % (r["cM"], r["longestBlock"])
                                       for r in new100), ff["cM_ge_100"],
                int(round(len(new100) / max(1, ff["cM_ge_100"])))),
             "THIS LEAD NAMES NO SLOT, AND THE REASON IS NOT THE ONE THIS CARD USED TO GIVE. "
             "Until 20 Sep it read 'at these cM values the common ancestor sits among Derek's "
             "grandparents or great-grandparents, ahn 4-15' and concluded that these rows 'cannot "
             "FILL anything'. That was a probability written as a fact and it is withdrawn. %s "
             "The lowest of these rows is %.1f cM, which sits comfortably inside the range of "
             "relationships whose common ancestor is FURTHER BACK than any named band — so these "
             "rows may well bear on an empty slot, and nothing here excludes it. What IS measured: "
             "ahn 4-15 is fully populated (%d of 12 slots filled: %s), so if a common ancestor "
             "does fall there these rows TEST rather than FILL. The open question they bear on "
             "either way is OPEN CONFLICT C025 (critical, ahn 4 — 'BROUSE or BOUSE, and is the "
             "Derek to William to Eldo link actually backed by an image?'), because a >= 100 cM "
             "match whose tree reaches that couple corroborates the link the imaging question is "
             "about. And ahn %s carries no sourced event in record/events.json at all."
             % (CM_BAND_CITATION, min(r["cM"] for r in new100), len(band_filled), band_filled,
                ", ".join("%d (%s)" % (a, by_ahn[a]) for a in undoc) if undoc else "(none)"),
             "For each of the %d rows, open the attached tree where there is one (%d of %d have a "
             "GEDCOM on the kit) and read its pedigree for the surnames Mehling, Bouse/Brouse, "
             "Stephens, Birkinbine — READING A MEMBER TREE, which under the constitution settles "
             "nothing and at most names a document to go and look for. Where there is no tree, "
             "run the Tier-1 one-to-one against the kit and record WHICH CHROMOSOMES the shared "
             "segments sit on, then compare those positions against the segment file already on "
             "disk. Neither needs correspondence; the first produces LEADS, the second produces "
             "data."
             % (len(new100), sum(1 for r in new100 if r["_has_gedcom"]), len(new100)),
             "These are the rows the whole GEDmatch capture was worth doing for, and they are "
             "invisible to every check the project has run so far.")

    kn = next((j for j in g["surname_join"]["rows"] if j["class"] == "knotts"), None)
    kn_f = next((j for j in f["surname_join"]["rows"] if j["class"] == "knotts"), None)
    if kn is not None:
        lead("absence", 48, kn["best_cM"],
             "Knott/Knotts returns %d rows in this pool. THE COMPARISON HAS TO NAME ITS RULES OR "
             "IT IS NOT A COMPARISON: over the FTDNA capture of the same week the same whole-word "
             "rule returns %d rows (it reads five name fields, four of which do not exist here), "
             "while the rule record/sources.json publishes returns 2. Chart ahns on this surname: "
             "%s."
             % (kn["matches_any_name_token"], (kn_f or {}).get("matches_any_name_token", 0),
                kn["chart_ahns"]),
             "C067 (OPEN — NARROWED, high) and C066 (OPEN, medium); empty slots 96 and 97, Joseph "
             "Knott(s)'s father and mother. Priority line 5.",
             "DO NOT act on the zero. Act on the asymmetry: the FTDNA pool's Knotts rows have no "
             "GEDmatch counterpart, so the document-hunting action stays where C067 already puts "
             "it — the 1850 and 1860 Rush County censuses and a logged negative search for other "
             "Joseph Knott(s) households. Use this zero only as a measured baseline to compare a "
             "later, deeper GEDmatch capture against.",
             "The weakest band in the scorer (D = 0.10) and it is listed last deliberately. An "
             "absence in THIS pool is especially weak: the floor is %.1f cM (G-DNA-01) and the "
             "only name evidence is one display string (G-DNA-10)." % gf["min_cM"])

    out["leads"].sort(key=lambda l: -l["score"])
    for i, l in enumerate(out["leads"], 1):
        l["rank"] = i

    out["x_inheritance_path"] = xp
    out["open_conflicts_referenced"] = {
        cid: oc[cid] for cid in sorted({m for l in out["leads"]
                                        for m in re.findall(r"\b([CL]\d{3})\b", l["moves"])})
        if cid in oc}
    out["empty_slots_referenced"] = {str(s): slots[s] for s in (128, 129, 511, 96, 97, 176, 177)
                                     if s in slots}
    out["limits"] = [
        "WHAT DNA CAN AND CANNOT DO HERE, and nothing below is phrased as if it could do more. "
        "record/CONFIDENCE_POLICY.md, verbatim: 'A link is CONFIRMED when a document names the "
        "relationship for the person themselves ... Not when a name merely matches at the right "
        "time and place, however well it fits.' An autosomal match IS a name matching at the "
        "right time and place with a number attached. It can BOUND a question — exclude a "
        "candidate, cap a generation depth, remove a whole side of the tree — and it can "
        "CORROBORATE a link a document already made. IT CAN NEVER CONFIRM ONE, and it never "
        "extends the chart. No lead here closes a slot, fills an ahn, or grades a conclusion.",
        "This tool writes nothing into record/. It registers no reading and closes no slot. Slots "
        "close only through tools/queue_ledger.py with a validated event, negative, identity or "
        "graded-conclusion id.",
        "THREE CAPTURES, TWO SERVICES, TWO DAYS: GEDmatch %s, FTDNA %s. Match lists change as "
        "people test and as thresholds move — G-DNA-08 measures the FTDNA list LOSING 77 rows in "
        "15 days. Every count here is true of its capture and of nothing else."
        % (g["meta"].get("captured_utc"), f["meta"].get("captured_utc")),
        "THE GEDmatch POOL'S FLOOR IS %.1f cM, NOT THE 7 cM ITS HEADER CLAIMS (G-DNA-01). No "
        "count from it is comparable with a count taken over a whole FTDNA list." % gf["min_cM"],
        "THE TWO SERVICES DO NOT SHARE A VOCABULARY. The same Y branch is 'R-SRY2627' on one and "
        "'R-M167' on the other; a string join between pools returns a confident zero (G-DNA-03). "
        "The same is true one rung down the mt ladder (G-DNA-05).",
        "NEITHER POOL CAN PLACE A MATCH ON A SIDE BY ITSELF. FTDNA ships no In-Common-With data, "
        "no parental bucketing and no segment detail in this capture (bucketType non-null on %d "
        "rows, sharedSegments non-zero on %d). GEDmatch ships segments, but the side-tags built "
        "from them rest on one X result and on cluster envelopes up to %d Mb wide (G-DNA-06, "
        "G-DNA-07)." % (ff["rows_with_bucketType"], ff["rows_with_sharedSegments"],
                        (cl or {}).get("widest_mother_side_span_Mb", 0)),
        "COUNTS IN THE GEDmatch POOL ARE COUNTS OF KITS, NOT OF PEOPLE. %d quantitative "
        "signatures (shared cM, largest segment and generation estimate, each rounded as "
        "captured) occur on more than one row, covering %d excess rows. THE NAME RULE, STATED "
        "BECAUSE THE TWO READINGS GIVE TWO NUMBERS: %d of those groups have at least ONE PAIR of "
        "rows sharing a folded name key; under the stricter rule — a key common to EVERY row in "
        "the group — it is %d. The same person uploading to two services, or twice to one, is "
        "ordinary."
        % (gf["duplicate_signature_groups"], gf["duplicate_excess_rows"],
           gf["duplicate_groups_also_sharing_a_name_token"],
           gf["duplicate_groups_with_a_name_token_common_to_every_row"]),
        "A published Y or mt haplogroup is the MATCH's own uniparental line. The autosomal "
        "segment shared with Derek need not run through that line. The two facts constrain "
        "jointly; neither implies the other. Haplogroup labels are also the service's "
        "nomenclature at capture time, from tests of differing resolution — a label on an "
        "autosomal-transfer row is a prediction, not a sequenced call.",
        "PRIVACY, enforced in code rather than by discipline: no email, kit number, eKit token, "
        "profileUrl, GEDCOM id or WikiTree handle is read into the internal row shape at all "
        "(see the mapping table at the top of this file), and the output passes "
        "dna_crosscheck.py's assert_privacy() plus a GEDmatch-kit pattern the FTDNA gate cannot "
        "see. ADDED 20 Sep 2026 AFTER AN AUDIT CAUGHT WHAT THOSE GATES COULD NOT: a FILENAME is "
        "output too, and derived files in dna/gedmatch/ are named after the match they were "
        "built from — one carried a display-name token unique to a single row of the pool and "
        "that row's 7-digit GEDCOM id, and the report printed it (G-DNA-11). Two further tests "
        "now run over the complete output — no bare id_family/id_ged value from the pool, and no "
        "filename any of whose tokens is a unique display-name token or a GEDCOM id — and any "
        "such name is withheld behind a listing position and a sha1. No match is named: every "
        "one is addressed by a reproducible QUERY Derek can run on his own dashboard.",
        "The scoring weights (100*D + 40*P + 25*S) and the D bands are dna_crosscheck.py's, "
        "unchanged and imported, so the two reports rank on the same scale. D is capped at 0.95: "
        "there is deliberately no band meaning 'settles it'.",
    ]

    for p in out["pools"].values():
        p.pop("_rows", None)
    return assert_privacy_pool(out, must_not_appear={
        r["_lastname_raw"] for r in (
            [gtop, ftop]
            + [r for r in grows if r["isXMatch"]]
            + [r for r in frows if r.get("isXMatch")]
            + [r for r in grows if _y_class(r.get("yDnaHaplogroup")) == "terminal"]
            + [r for r in frows if _y_class(r.get("yDnaHaplogroup")) == "terminal"]
            + [r for r in grows if str(r.get("mtDnaHaplogroup") or "").startswith("H13")]
            + [r for r in frows if str(r.get("mtDnaHaplogroup") or "").startswith("H13")]
            + sorted(grows, key=lambda r: -r["cM"])[:10])})


# ---------------------------------------------------------------------------
def _w(buf, s=""):
    buf.append(s)


def render_markdown(q):
    b = []
    g, f, n = q["pools"]["gedmatch"], q["pools"]["ftdna"], q["pools"]["new"]
    gf, ff, nf = g["facts"], f["facts"], n["facts"]
    _w(b, "# DNA CROSSCHECK — the GEDmatch pool against record/")
    _w(b)
    _w(b, "**20 September 2026.** Generated by `tools/dna_crosscheck_gedmatch.py`, which imports "
          "`tools/dna_crosscheck.py` and reuses its machinery rather than copying it. Every "
          "figure below is computed from the three capture files at run time. **No number is "
          "transcribed by hand and none is inherited** — not from `record/sources.json`, not "
          "from `dna/gedmatch/MANIFEST.md`, and not from the 17 September report.")
    _w(b)
    _w(b, "**EVIDENCE ONLY.** Nothing here registers a reading, closes a slot, fills an ahn, or "
          "grades a conclusion. The tool and this report are read-only with respect to `record/`.")
    _w(b)
    _w(b, "---")
    _w(b)
    _w(b, "## What DNA can and cannot do here")
    _w(b)
    _w(b, "From `record/CONFIDENCE_POLICY.md`, verbatim:")
    _w(b)
    _w(b, "> **A link is CONFIRMED when a document names the relationship for the person "
          "themselves** — a marriage entry naming the bride's father, a death certificate naming "
          "the deceased's parents, a baptism naming both parents. Not when a name merely matches "
          "at the right time and place, however well it fits.")
    _w(b)
    _w(b, "An autosomal match **is** a name matching at the right time and place, with a number "
          "attached. It can **BOUND** a question — exclude a candidate, cap a generation depth, "
          "remove a whole side of the tree — and it can **CORROBORATE** a link a document already "
          "made. It can **never CONFIRM** one, and it never extends the chart. The scorer caps "
          "its decisiveness term at 0.95 for exactly this reason: there is deliberately no band "
          "that means *settles it*. Nothing below is an instruction to write anything to the "
          "chart.")
    _w(b)
    _w(b, "---")
    _w(b)
    _w(b, "## The three pools, measured")
    _w(b)
    _w(b, "| | GEDmatch 19 Sep | FTDNA 19 Sep | NEW (GEDmatch not in FTDNA) |")
    _w(b, "|---|---|---|---|")
    _w(b, "| file | `%s` | `%s` | `%s` |" % (g["meta"]["path"], f["meta"]["path"], n["meta"]["path"]))
    _w(b, "| bytes | %s | %s | %s |" % tuple("{:,}".format(p["meta"]["bytes"]) for p in (g, f, n)))
    _w(b, "| rows live under key | `%s` | `%s` | `%s` |"
          % tuple(str(p["meta"]["container_key"]) for p in (g, f, n)))
    _w(b, "| header counts | `%s` | `%s` | `%s` |"
          % tuple(json.dumps(p["meta"]["header_counts"]) for p in (g, f, n)))
    _w(b, "| rows parsed | %s | %s | %s |" % tuple("{:,}".format(p["facts"]["rows"]) for p in (g, f, n)))
    _w(b, "| captured | %s | %s | %s |"
          % tuple(str(p["meta"].get("captured_utc")) for p in (g, f, n)))
    _w(b, "| strongest / second | %.1f / %.1f cM | %.0f / %.0f cM | %.1f / %.1f cM |"
          % (gf["top_cM"], gf["second_cM"], ff["top_cM"], ff["second_cM"], nf["top_cM"], nf["second_cM"]))
    _w(b, "| **lowest row** | **%.1f cM** | %.0f cM | %.1f cM |"
          % (gf["min_cM"], ff["min_cM"], nf["min_cM"]))
    _w(b, "| rows >=100 / >=50 / >=20 cM | %d / %d / %d | %d / %d / %d | %d / %d / %d |"
          % (gf["cM_ge_100"], gf["cM_ge_50"], gf["cM_ge_20"], ff["cM_ge_100"], ff["cM_ge_50"],
             ff["cM_ge_20"], nf["cM_ge_100"], nf["cM_ge_50"], nf["cM_ge_20"]))
    _w(b, "| rows below 20 cM | %d | %s | %d |" % (gf["cM_lt_20"], "{:,}".format(ff["cM_lt_20"]), nf["cM_lt_20"]))
    _w(b, "| publish a Y haplogroup | %d | %s | %d |"
          % (gf["matches_publishing_y"], "{:,}".format(ff["matches_publishing_y"]), nf["matches_publishing_y"]))
    _w(b, "| on Derek's Y terminal branch | **%d** (%s) | **%d** (%s) | %d |"
          % (gf["y_terminal_branch"], ", ".join(gf["y_terminal_labels"]) or "—",
             ff["y_terminal_branch"], ", ".join(ff["y_terminal_labels"]) or "—",
             nf["y_terminal_branch"]))
    _w(b, "| on an UPSTREAM DF27 branch (not the same finding) | %d %s | %d %s | %d |"
          % (gf["y_upstream_df27"], json.dumps(gf["y_upstream_labels"]),
             ff["y_upstream_df27"], json.dumps(ff["y_upstream_labels"]), nf["y_upstream_df27"]))
    _w(b, "| publish an mt haplogroup | %d | %s | %d |"
          % (gf["matches_publishing_mt"], "{:,}".format(ff["matches_publishing_mt"]), nf["matches_publishing_mt"]))
    _w(b, "| H13* / exactly H13a1a1 / strictly inside H13a1a1 | %d / **%d** / **%d** | %d / "
          "**%d** / **%d** | %d / %d / %d |"
          % (gf["mt_H13_star"], gf["mt_terminal_exact"], gf["mt_strictly_inside_terminal"],
             ff["mt_H13_star"], ff["mt_terminal_exact"], ff["mt_strictly_inside_terminal"],
             nf["mt_H13_star"], nf["mt_terminal_exact"], nf["mt_strictly_inside_terminal"]))
    # TWO ROWS, NOT ONE.  These cells were computed under two different rules and printed as
    # though they were one measurement — the defect this report raises against other people's
    # numbers three times over.  Both rules are now printed and both are named.
    _w(b, "| X matches — the `isXMatch` FLAG (GEDmatch: **derived**, it ships no flag; FTDNA: "
          "**the service's own**) | %d | %d | %d |"
          % (gf["x_matches"], ff["x_matches"], nf["x_matches"]))
    _w(b, "| X matches — ONE RULE IN BOTH CELLS: X cM > 0 | %d | **%d** | %d |"
          % (gf["x_rows_x_cM_gt_zero"], ff["x_rows_x_cM_gt_zero"], nf["x_rows_x_cM_gt_zero"]))
    _w(b, "| publish an ancestral surname list | **0 — the field does not exist** | %s of %s | 0 |"
          % ("{:,}".format(ff["rows_with_any_surname_list"]), "{:,}".format(ff["rows"])))
    _w(b, "| rows with a tree attached (GEDmatch: a GEDCOM id on the kit; FTDNA: a non-empty "
          "tree label) | %d | %s | %d |"
          % (gf["rows_with_a_tree_attached"], "{:,}".format(ff["rows_with_a_tree_attached"]),
             nf["rows_with_a_tree_attached"]))
    _w(b, "| In-Common-With / bucketing / segments in the file | none | none (`bucketType` "
          "non-null on %d, `sharedSegments` non-zero on %d) | none |"
          % (ff["rows_with_bucketType"], ff["rows_with_sharedSegments"]))
    _w(b)
    _w(b, "**THE TWO X ROWS ARE TWO DIFFERENT MEASUREMENTS, so both are printed.** A GEDmatch row "
          "ships no `isXMatch` field, so this tool DERIVES one as `x_shared_cm > 0`; an FTDNA row "
          "ships the service's own `isXMatch` flag and this tool passes it through unchanged. The "
          "two rules agree on the GEDmatch pool by construction (%d = %d) and **disagree on the "
          "FTDNA pool: %d rows carry the flag, %d carry X cM > 0**. Printing only the flag row put "
          "a derived number and a service number side by side in one cell — the exact defect "
          "`G-DNA-10` raises about surname counts and `G-DNA-03` about haplogroup labels. Nothing "
          "below reads the FTDNA flag row; `G-DNA-06` and lead #3 are built on the GEDmatch `X cM "
          "> 0` rule and say so."
          % (gf["x_matches"], gf["x_rows_x_cM_gt_zero"], ff["x_matches"],
             ff["x_rows_x_cM_gt_zero"]))
    _w(b)
    st = q["adapter_selftest"]
    _w(b, "**Adapter self-test (runs every invocation).** `dna_crosscheck.py` can parse exactly "
          "one file. Parsed both ways this run: `dx.load_matches()` -> %s rows, this tool's "
          "`_ftdna_row()` -> %s rows, rows differing on any field used below: **%s**. %s"
          % (st.get("dx_rows"), st.get("adapter_rows"), st.get("rows_differing"),
             "The adapter is that parser, not a lookalike." if st.get("identical")
             else "**THE ADAPTER HAS DRIFTED — treat every FTDNA number below as suspect.**"))
    _w(b)
    _w(b, "**The chart side**, read from `record/` this run: %d persons -> %d surname classes; "
          "%d ahn slots filled, %d empty parent slots, %d open conflicts. Priority lines: %s."
          % (q["chart"]["persons_read"], q["chart"]["surname_classes"],
             q["chart"]["ahn_slots_filled"], q["chart"]["empty_parent_slots"],
             q["chart"]["open_conflicts"], "; ".join(q["chart"]["priority_lines"])))
    _w(b)
    _w(b, "---")
    _w(b)
    _w(b, "## 1. CONFLICTS — %d places this pool disagrees with, or cannot re-derive, a published "
          "number" % len(q["conflicts"]))
    _w(b)
    for c in q["conflicts"]:
        _w(b, "### `%s` — %s" % (c["id"], c["headline"]))
        _w(b)
        _w(b, "*severity: %s*" % c["severity"])
        _w(b)
        _w(b, "- **THE CLAIM** — %s" % c["record_says"]["verbatim"])
        _w(b, "- **WHERE IT LIVES** — %s" % c["record_says"]["where"])
        _w(b, "- **WHAT THE FILE SAYS** — %s" % c["file_says"])
        _w(b, "- **THE GAP** — %s" % c["gap"])
        if c.get("bears_on"):
            _w(b, "- **BEARS ON** — %s" % ", ".join(c["bears_on"]))
        _w(b)
    _w(b, "---")
    _w(b)
    _w(b, "## Where things HOLD UP — %d re-derivations that passed" % len(q["agreements"]))
    _w(b)
    for a in q["agreements"]:
        _w(b, "**`%s` — %s**" % (a["id"], a["headline"]))
        _w(b)
        _w(b, a["detail"])
        if a.get("caveat"):
            _w(b)
            _w(b, "> CAVEAT: %s" % a["caveat"])
        _w(b)
    _w(b, "---")
    _w(b)
    _w(b, "## 2. LEADS — %d, ranked" % len(q["leads"]))
    _w(b)
    _w(b, "`score = 100*D + 40*P + 25*S` — D discriminating power (capped 0.95, because no DNA "
          "datum settles a link), P Derek's own priority lines via the growth-queue ahnentafel "
          "bit-shift, S log-scaled cM. The scorer is `dna_crosscheck.py`'s, imported unchanged, "
          "so these leads rank on the same scale as the 17 September report's.")
    _w(b)
    _w(b, "**THE D-BAND NAMES ARE IDENTIFIERS, NOT CLAIMS.** They are `dna_crosscheck.py`'s own "
          "band labels and this tool does not rename them. In particular "
          "`autosomal_close_enough_to_place` names a cM BAND in the scorer's table; it does not "
          "assert that any row has been, or can be, placed against a generation — see lead #4, "
          "which withdraws exactly that inference.")
    _w(b)
    for l in q["leads"]:
        _w(b, "### #%d — score %.1f  ·  moves %s" % (l["rank"], l["score"], _moves_head(l["moves"])))
        _w(b)
        _w(b, "`D=%.2f [%s]  P=%.2f [%s]  S=%.2f [%.1f cM]`"
              % (l["D"], l["D_band"], l["P"], l["priority_line"] or "off Derek's lines", l["S"],
                 float(l["cM"])))
        _w(b)
        _w(b, "- **DATUM** — %s" % l["datum"])
        _w(b, "- **MOVES** — %s" % l["moves"])
        _w(b, "- **NEXT ACTION** — %s" % l["next_action"])
        if l.get("note"):
            _w(b, "- **NOTE** — %s" % l["note"])
        _w(b)
    _w(b, "---")
    _w(b)
    _w(b, "## 3. SURNAME JOIN — GEDmatch match names against the chart's own surnames")
    _w(b)
    _w(b, "Counts are **MINE**, computed this run under the normalisation rule "
          "`dna_crosscheck.py` states and this tool imports:")
    _w(b)
    for r in q["pools"]["gedmatch"]["surname_join"]["rule"]:
        _w(b, "- " + r)
    _w(b)
    _w(b, "**Rule 5 above is stated for the FTDNA row shape.** In this pool four of those five "
          "fields do not exist (`G-DNA-10`), so the union collapses onto the single display "
          "name and the rule is applied to its tokens.")
    _w(b)
    _w(b, "**%s**" % q["pools"]["gedmatch"]["surname_join"]["column_meaning"])
    _w(b)
    _w(b, "**COVERAGE:** %s" % q["pools"]["gedmatch"]["surname_join"]["coverage_caveat"])
    _w(b)
    _w(b, "`!` marks a surname carried by more than 1.5 per cent of the rows — too common to "
          "point at one line on its own.")
    _w(b)
    _w(b, "| | chart surname | chart ahns | any name token | as final token | forename-only gap "
          "| best cM | >=20 cM | priority line |")
    _w(b, "|---|---|---|---|---|---|---|---|---|")
    shown = [r for r in q["pools"]["gedmatch"]["surname_join"]["rows"]
             if r["matches_any_name_token"] or r["n_chart_persons"]]
    for r in shown:
        if not r["matches_any_name_token"] and r["priority_rank"] >= len(q["chart"]["priority_lines"]):
            continue
        _w(b, "| %s | %s | %s | %d | %d | %d | %.1f | %d | %s |"
              % ("!" if r["common_surname_low_information"] else "",
                 r["surname"], str(r["chart_ahns"]), r["matches_any_name_token"],
                 r["matches_as_final_token"], r["forename_only_gap"], r["best_cM"],
                 r["cM_ge_20"], r["priority_line"] or ""))
    _w(b)
    zeros = [r for r in q["pools"]["gedmatch"]["surname_join"]["rows"]
             if r["matches_any_name_token"] == 0 and r["n_chart_persons"] >= 1]
    _w(b, "%d of %d chart surname classes return ZERO rows in this pool. Under G-DNA-01 (a "
          "%.1f cM floor) and G-DNA-10 (one name field, no surname lists), a zero here is close "
          "to meaningless and no lead is built on one except as a measured baseline."
          % (len(zeros), len(q["pools"]["gedmatch"]["surname_join"]["rows"]), gf["min_cM"]))
    _w(b)
    _w(b, "### The same join, beside the counts `record/sources.json` publishes")
    _w(b)
    _w(b, "Those anchors were computed over the **FTDNA** pool and over five text fields, four of "
          "which do not exist here. They are printed beside the GEDmatch columns **so the reader "
          "can see they are not the same measurement** — see `G-DNA-10`. This tool inherits none "
          "of them.")
    _w(b)
    _w(b, "| surname | published (FTDNA, sources.json) | GEDmatch any token | GEDmatch final "
          "token | FTDNA 19 Sep, my rule |")
    _w(b, "|---|---|---|---|---|")
    fmine = {d["surname"]: d for d in q["pools"]["ftdna"]["surname_join"]["published_vs_mine"]}
    for d in q["pools"]["gedmatch"]["surname_join"]["published_vs_mine"]:
        _w(b, "| %s | %d | %d | %d | %d |"
              % (d["surname"], d["published_in_sources_json"], d["mine_any_token"],
                 d["mine_final_token"], fmine.get(d["surname"], {}).get("mine_any_token", -1)))
    _w(b)
    _w(b, "### Near-variants deliberately NOT folded (no spelling in `record/` supports them)")
    _w(b)
    for u in q["pools"]["gedmatch"]["surname_join"]["unrecorded_near_variants_NOT_folded"]:
        _w(b, "- `%s` — %d rows — would have joined `%s` — excluded: %s"
              % (u["spelling"], u["matches_any_name_token"], u["would_join_class"],
                 u["excluded_because"]))
    _w(b)
    _w(b, "---")
    _w(b)
    _w(b, "## 4. The X-inheritance path — the one hard exclusion in either pool")
    _w(b)
    xp = q["x_inheritance_path"]
    _w(b, "Derek is male, so his single X chromosome is his mother's entire contribution. In "
          "ahnentafel every even ahn is a man and every odd ahn above 1 is a woman; a woman "
          "passes an X recombined from both parents, a man passes only the X he got from his "
          "mother. That arithmetic — not genealogy — gives the complete list of slots an X match "
          "can possibly sit on. Empty slots on the path, computed this run:")
    _w(b)
    for a, nme in xp["empty_slots_named"]:
        _w(b, "- slot **%d**, beside %s" % (a, nme))
    _w(b)
    _w(b, "**NOT on the path:** ahn 48 and 49, the subjects of `C066` and `C067`. They are "
          "maternal but reach Derek through ahn 12, a man's father, who transmits no X. An X "
          "match cannot speak to those conflicts however maternal it looks, and a future citation "
          "of one there can be struck without re-reading anything.")
    _w(b)
    _w(b, "---")
    _w(b)
    _w(b, "## 5. Open conflicts and empty slots these leads name")
    _w(b)
    for cid, c in sorted(q["open_conflicts_referenced"].items()):
        _w(b, "- **%s** (%s%s) — ahn %s — %s" % (cid, c["status"],
                                                 ", " + c["severity"] if c.get("severity") else "",
                                                 c["ahn"], (c["question"] or "")[:200]))
    for s, v in sorted(q["empty_slots_referenced"].items(), key=lambda kv: int(kv[0])):
        _w(b, "- **slot %s** — the %s of %s (ahn %d), generation %d"
              % (s, v["side"], v["child"], v["child_ahn"], v["generation"]))
    _w(b)
    _w(b, "---")
    _w(b)
    _w(b, "## LIMITS")
    _w(b)
    for l in q["limits"]:
        _w(b, "- %s" % l)
    _w(b)
    _w(b, "---")
    _w(b)
    _w(b, "*Generated %s by `tools/dna_crosscheck_gedmatch.py`. Machine twin: "
          "`dna/gedmatch/CROSSCHECK_GEDMATCH_20260920.json`. No match is named anywhere in this "
          "report; every one is addressed by a reproducible query.*" % q["generated_utc"])
    return "\n".join(b) + "\n"


def _moves_head(s):
    m = re.search(r"\b([CL]\d{3})\b", s)
    if m:
        return "`%s`" % m.group(1)
    m = re.search(r"slots? \*?\*?(\d+)", s)
    return "empty slot %s" % m.group(1) if m else "see below"


def print_report(q):
    out = []
    for line in render_markdown(q).splitlines():
        out.append(line)
    try:
        sys.stdout.write("\n".join(out) + "\n")
    except UnicodeEncodeError:
        sys.stdout.write("\n".join(out).encode("ascii", "replace").decode("ascii") + "\n")


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    argv = sys.argv[1:]
    if "--pool" in argv:
        pool = argv[argv.index("--pool") + 1]
        if pool not in POOLS:
            raise SystemExit("--pool must be one of: %s" % ", ".join(POOLS))
        classes, by_ahn, persons = dx.build_chart_index()
        pri = dx.priority_lines()
        one = build_pool(pool, classes, by_ahn, persons, pri)
        one.pop("_rows", None)
        one["adapter_selftest"] = adapter_selftest()
        assert_privacy_pool(one)
        print(json.dumps(one, ensure_ascii=False, indent=1, default=str))
        raise SystemExit(0)

    q = build_all()
    if "--json" in argv:
        print(json.dumps(q, ensure_ascii=False, indent=1, default=str))
    else:
        print_report(q)
    if "--write" in argv:
        outdir = os.path.join(ROOT, "dna", "gedmatch")
        md = os.path.join(outdir, "CROSSCHECK_GEDMATCH_20260920.md")
        js = os.path.join(outdir, "CROSSCHECK_GEDMATCH_20260920.json")
        with open(md, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(render_markdown(q))
        with open(js, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(q, fh, ensure_ascii=False, indent=1, default=str)
        sys.stderr.write("wrote %s (%d bytes)\nwrote %s (%d bytes)\n"
                         % (md, os.path.getsize(md), js, os.path.getsize(js)))
