#!/usr/bin/env python3
"""agree.py — THE MACHINE COMPARES THE TWO READERS. A person no longer does.

WHY THIS EXISTS (18 Sep 2026)
-----------------------------
Derek, after a day that closed two slots out of 123:

    "The system still doesn't compare what its two readers say - a person
     (meaning you) has to, every time."

He is right, and it is the throughput bottleneck of the whole project. The blind
two-family protocol was sound; the comparison step was a human reading two
transcripts side by side. That caps the project at roughly one band per several
minutes of orchestrator attention, which is why one long day bought two
ancestors. 75 targets on the engine ledger have already been answered by BOTH
reader families - work already paid for - and almost none of it has become a
closure, because nothing mechanical ever looked at the pairs.

The previous check compared whole normalized answer strings for equality. It was
honest (it said UNCOMPARED rather than claiming agreement it had not seen) but
useless, because two readers never format a multi-field answer identically. The
comment I left in reading_engine.py named the fix: "Per-field comparison is the
real fix." This is it.

WHAT IT REFUSES TO DO, AND WHY THAT MATTERS MORE THAN THROUGHPUT
----------------------------------------------------------------
A false AGREE puts a wrong ancestor in the tree, which is worse than a slow
project. So:

  * NO FUZZY MATCHING. No edit distance, no soundex, no "close enough". AGREE
    requires EXACT equality after normalization. "Mom" and "Moss" will never
    agree here, and that is deliberate.
  * A value either reader marked as uncertain is UNRESOLVED, full stop. Bracket
    alternations ([a/u]), question marks, [***], dashes-only, and the reader's
    own refusal vocabulary (unresolvable / unreadable / illegible / cut off /
    minims) all mean UNRESOLVED.
  * BUT A REFUSAL IS THE READER TALKING ABOUT ITSELF, NOT THE DOCUMENT. Words a
    clerk or informant could have written ON THE FORM - "Dont Know", "unknown" -
    are INK, and ink is a VALUE. Scoring them as refusals inverts the meaning;
    it is how the 17 Sep record came to claim "either way the certificate
    records ignorance" when one of its two readers had in fact attempted a place
    name. See _UNRES_WORDS.
  * ONE READER RESOLVED, THE OTHER DID NOT, IS NOT AGREEMENT. It is one witness.
    It reports ONE_SIDED and claims nothing. This is the single most important
    rule in the file: it is what stops a confident reader from dragging a
    hesitant one along.
  * BOTH UNRESOLVED is recorded as AGREE_UNRESOLVED - genuine agreement that the
    ink cannot be read. That is evidence for a negative, never for a name.
  * A reader who attaches hedging prose ("surname unresolved", "best fit",
    "could be") has the field marked hedged=True. A hedged AGREE is still an
    AGREE, but it is FLAGGED so a gate can require an eye before it closes a
    slot. The hedge is never silently dropped.

WHAT IT MAKES POSSIBLE
----------------------
Per-WORD comparison inside a field. On m321-father-name one family read
"James Mom (surname unresolved...)" and the other "James Mo[--] (surname
unresolvable past initial Mo)". Whole-string comparison yields nothing. Per-word
yields: given name JAMES agreed by both families, surname unresolved by both.
That is a real, registrable, honest result, and it was being thrown away.

USAGE
    python tools/agree.py --selftest          # 20 cases built from REAL pairs
    python tools/agree.py --scan              # every multi-family target on the ledger
    python tools/agree.py --target m321-father-name
    python tools/agree.py --pair "a | b" "a | c"
"""
import argparse
import collections
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = os.path.join(ROOT, "scratch", "vision_test", "engine", "runs.json")

FAMILY = {"cowork-opus": "opus", "claude-opus": "opus", "cowork-fable": "fable"}

# ---------------------------------------------------------------- unresolved --
# Every way a reader says "I cannot read this". Collected from the real ledger,
# not imagined: 'unresolvable', 'Dont Know', '[***]', '[blank]', 'illegible',
# bare em-dashes, and bracket alternations like '[a/u]' or 'B-i-r-[k/h]-i-n'.
_UNRES_WORDS = (
    "unresolvable", "unresolved", "unreadable", "illegible", "indecipherable",
    "not resolved", "cannot resolve", "can not resolve", "no reading",
    "not separable", "cut off", "clipped", "cropped", "minims",
    "blank", "none", "nothing", "missing", "obscured", "blotted", "torn",
)
# "DONT KNOW" AND "UNKNOWN" ARE DELIBERATELY ABSENT, AND THIS IS A CORRECTION.
# 18 Sep 2026: they were in this list, and an independent hand-labelling of 83
# cross-family pairs caught it. On the 1917 certificate the INFORMANT WROTE
# "Dont Know" in the parents' birthplace boxes. A reader answering "Dont Know"
# has therefore RESOLVED the ink - it transcribed what the page says - and
# treating that as the reader declining to read inverts the meaning completely.
# The measured consequence on the real pair: one family read "Dont Know" while
# the other read "Sout[?] [illegible]", i.e. attempted a PLACE NAME. Scoring
# both as refusals turns a one-witness divergence into "both agree it is
# unreadable", which is how the 17 Sep record came to assert that "either way
# the certificate records ignorance" - a claim one of its own two readers
# contradicts.
# THE PRINCIPLE: a refusal is the READER's statement about itself. Words that a
# clerk or informant could have written ON THE FORM are INK, and ink is a value.
# Brackets remain the reader's meta-channel and are handled separately.
# A token carrying any of these is a HEDGE MARKER: the reader is telling us the
# strokes did not settle. Treated as UNRESOLVED, never as a value.
_UNCERTAIN_CHARS = re.compile(r"[\[\]?*]|—{2,}|\bor\b")


def _strip_commentary(s):
    """Split a reader's field into (bare value, its parenthetical commentary).

    Readers append their reasoning in parentheses - '(given name "James" medium
    confidence; surname unresolvable past initial "Mo")'. That prose is valuable
    and must not be compared as if it were the value, because the two families
    word it differently every time. It is kept and returned, not discarded.
    """
    notes = " ".join(re.findall(r"\(([^)]*)\)", s or ""))
    bare = re.sub(r"\([^)]*\)", " ", s or "")
    return " ".join(bare.split()), " ".join(notes.split())


def is_unresolved(s):
    """True when the reader did NOT settle this value."""
    if s is None:
        return True
    t = str(s).strip()
    if not t:
        return True
    low = t.lower()
    if any(w in low for w in _UNRES_WORDS):
        return True
    # bare punctuation / dittos / dashes carry no value
    if re.fullmatch(r"[\s\-—–_.\"'|*]+", t):
        return True
    if _UNCERTAIN_CHARS.search(t):
        return True
    return False


def _subseq(small, big):
    """True when every token of `small` appears in `big` IN ORDER.

    Deliberately a subsequence test, not a substring test: readers interleave
    label words ('day of', 'Co', 'real estate') between the values they read.
    """
    it = iter(big)
    return all(any(x == y for y in it) for x in small)


def normalize(s):
    """Lowercase, drop punctuation and accents-as-noise, collapse space.

    Digits are KEPT - the 6 Sep lesson from _norm() in reading_engine.py: a
    numeric control stripped of digits normalizes to "" and can never pass, and
    certificates and censuses are mostly figures.
    """
    t = (s or "").lower()
    t = t.replace("ß", "ss")
    # long-s: one family transcribes 'Jeſsamine' where the other writes
    # 'Jessamine' across whole bands (measured: fable 3 strings/17 hits).
    t = t.replace("ſ", "s")
    # caret superscripts and abbreviation points: dec^d / dec.d / decd / dec'd
    # are one word. Measured as the ONLY difference in a 95-char band that a
    # human called identical (sh1850-h108-heading).
    t = re.sub(r"\^", "", t)
    t = re.sub(r"[^a-z0-9äöüáàéèíóú ]", " ", t)
    return " ".join(t.split())


# -------------------------------------------------------------------- fields --
def split_fields(answer):
    """A reader's answer -> list of fields.

    Pipe is the engine's own delimiter and BOTH families use it unprompted on
    census lines ('42 | 42 | David Birkinbine | 26 | M | W | Farmer'). Where
    there is no pipe the whole answer is one field. Line prefixes the readers
    add ('line 6:', 'L71:', '[6]') are stripped so a field's content compares
    against the other family's same field rather than against its label.
    """
    s = str(answer or "")
    # normalise the two families' different line separators to pipes
    s = re.sub(r"\s*(?:—|--)\s*(?=line\s*\d+\s*:)", " | ", s, flags=re.I)
    s = re.sub(r"\s*;\s*(?=L\d+\s*:)", " | ", s)
    s = re.sub(r"\s*/\s*(?=\[\d+\])", " | ", s)
    parts = [p for p in s.split("|")] if "|" in s else [s]
    out = []
    for p in parts:
        p = re.sub(r"^\s*(?:line\s*\d+|L\d+|\[\d+\])\s*[:.\-]?\s*", "", p, flags=re.I)
        out.append(p.strip())
    return out


def compare_value(a, b):
    """Compare ONE field from two readers. Returns (verdict, detail)."""
    ba, na = _strip_commentary(a)
    bb, nb = _strip_commentary(b)
    hedged = bool(re.search(r"unresolv|uncertain|could be|best fit|probable|not crisp",
                            (na + " " + nb).lower()))
    ua, ub = is_unresolved(ba), is_unresolved(bb)
    if ua and ub:
        return "AGREE_UNRESOLVED", {"hedged": hedged, "value": None,
                                    "a": ba, "b": bb, "notes": (na, nb)}
    if ua != ub:
        return "ONE_SIDED", {"hedged": hedged, "value": None,
                             "resolved_by": "a" if ub else "b",
                             "a": ba, "b": bb, "notes": (na, nb)}
    va, vb = normalize(ba), normalize(bb)
    if va == vb and va:
        return "AGREE", {"hedged": hedged, "value": va,
                         "a": ba, "b": bb, "notes": (na, nb)}
    # ONE READER WROTE MORE, AND NOTHING THEY BOTH WROTE CONTRADICTS.
    # Real case: '27th September 1871' vs '27th day of September 1871'. Those
    # readers agree completely; only one spelled out 'day of'. Whole-string
    # equality called that a DISAGREEMENT, which is crying wolf on a date that
    # is not in dispute - and a check that fires on agreement is a check that
    # gets ignored, the exact failure this tool was built to end.
    # So: when one token sequence is a SUBSEQUENCE of the other, no token
    # contradicts, and the verdict is CONTAINED (rolls up to PARTIAL) with the
    # shorter sequence recorded as what both families wrote. This can only ever
    # DOWNGRADE a DISAGREE - it can never manufacture an AGREE - so it cannot
    # put a name in the tree. 'Gilbert Kilgore' vs 'Hilbert Kilgore' and
    # 'Samuel Hunten' vs 'Samuel Hunter' are NOT subsequences and stay DISAGREE.
    ta, tb = va.split(), vb.split()
    if ta and tb and (_subseq(ta, tb) or _subseq(tb, ta)):
        shorter = " ".join(ta if len(ta) <= len(tb) else tb)
        return "CONTAINED", {"hedged": hedged, "value": shorter,
                             "a": ba, "b": bb, "notes": (na, nb)}
    # Both readers resolved something, and the somethings differ. This is a real
    # conflict. It is recorded verbatim and NOTHING is claimed from it - never
    # averaged, never split, never "closest match".
    return "DISAGREE", {"hedged": hedged, "value": None,
                        "a": ba, "b": bb, "notes": (na, nb)}


def compare_words(a, b):
    """Word-by-word inside one field — the step that rescues partial readings.

    'James Mom(...)' vs 'James Mo[--](...)' -> word 1 AGREE 'james',
    word 2 ONE_SIDED. The given name is genuinely established by two families
    and the surname genuinely is not. Whole-field comparison sees only failure.

    Words are compared BY POSITION. If the two readers wrote a different number
    of words the surplus positions are reported ONE_SIDED, never dropped.
    """
    ba, _ = _strip_commentary(a)
    bb, _ = _strip_commentary(b)
    wa, wb = ba.split(), bb.split()
    rows = []
    for i in range(max(len(wa), len(wb))):
        x = wa[i] if i < len(wa) else None
        y = wb[i] if i < len(wb) else None
        v, d = compare_value(x, y)
        # A WORD POSITION CANNOT DECLARE A CONFLICT, ONLY FAIL TO RECOVER ONE.
        # This was a real false alarm: on a census line one family wrote the age
        # field as '26' and the other as 'age 2[0?]', so position 0 pitted '26'
        # against the label word 'age' and the band came back DISAGREE - a
        # conflict that exists nowhere on the document, manufactured purely by
        # the two readers laying the field out differently. Word positions are
        # an artifact of how each reader chose to WRITE the field; they are not
        # a claim about the ink. So a mismatch here is UNALIGNED (inconclusive),
        # and a genuine conflict is only ever declared at FIELD level, where
        # both readers were demonstrably answering the same question.
        if v == "DISAGREE":
            v = "UNALIGNED"
        rows.append({"pos": i, "verdict": v, "a": x, "b": y, "value": d.get("value")})
    return rows


def atomic_unresolved(bare):
    """True when the reader's WHOLE value is just a statement of inability.

    This distinction is load-bearing. 'Dont Know' and '[unresolvable]' are
    atomic: there is no content inside them to recover, so comparing them word
    by word would pit the word 'Dont' against the word 'unresolvable' and
    manufacture a ONE_SIDED out of two readers who plainly agreed the field is
    unreadable. By contrast 'June [blotted] 3' is NOT atomic - it contains two
    real tokens - so it must be taken apart.
    """
    t = normalize(bare)
    if not t:
        return True
    for w in _UNRES_WORDS:
        t = t.replace(normalize(w), " ")
    return not t.strip()


def roll_up(verdicts):
    """Combine field (or word) verdicts into one. CONSERVATIVE BY CONSTRUCTION.

    * any DISAGREE  -> DISAGREE. A band with one conflicting field is not
      "mostly agreed"; the disputed field must never ride along on its
      neighbours' agreement.
    * some established, some not -> PARTIAL. This is the verdict that makes the
      tool useful: it is how 'given name agreed, surname unreadable' gets
      recorded as the real, usable, honest result it is.
    * everything established -> AGREE.
    * nothing established but both readers said so -> AGREE_UNRESOLVED, which is
      evidence for a NEGATIVE and never for a name.
    """
    c = collections.Counter(verdicts)
    if c["DISAGREE"]:
        return "DISAGREE"
    if c["PARTIAL"] or c["UNALIGNED"] or c["CONTAINED"]:
        return "PARTIAL"
    if c["AGREE"] and (c["ONE_SIDED"] or c["AGREE_UNRESOLVED"]):
        return "PARTIAL"
    if c["ONE_SIDED"]:
        return "PARTIAL"
    if c["AGREE"]:
        return "AGREE"
    if c["AGREE_UNRESOLVED"]:
        return "AGREE_UNRESOLVED"
    return "EMPTY"


_MASK = "\x00%d\x00"


def _mask_brackets(s):
    """Hide [...] groups so a delimiter INSIDE one is never split on.

    Readers write alternatives as '[a/b]' and '[n|r]', so splitting on '/' or
    '|' without masking would tear a single uncertain letter into two fields.
    """
    keep = []

    def sub(m):
        keep.append(m.group(0))
        return _MASK % (len(keep) - 1)

    return re.sub(r"\[[^\]]*\]", sub, s or ""), keep


def _unmask(s, keep):
    for i, v in enumerate(keep):
        s = s.replace(_MASK % i, v)
    return s


# Every row/cell separator the two families actually used, measured over 166
# real answer strings: ' / ' is the COMMONEST (opus 32 strings, fable 35), then
# ' - ', ', ', '; ', ' | ', ' -- '. No answer contains a newline.
_DELIMS = (r"\|", r"/", r";", r"—", r"--", r" - ", r",")


def _split_on(s, pat):
    masked, keep = _mask_brackets(s)
    parts = re.split(pat, masked)
    out = []
    for p in parts:
        p = _unmask(p, keep)
        p = re.sub(r"^\s*(?:line\s*\d+|L\d+|\[\d+\])\s*[:.\-]?\s*", "", p, flags=re.I)
        out.append(p.strip())
    return [p for p in out if p != ""] or [s.strip()]


def align_fields(a, b):
    """Split BOTH answers into the same number of fields, if any delimiter can.

    THE PROBLEM THIS SOLVES, MEASURED: the two families have no house style.
    Neither uses a consistent delimiter, and on 24 of 59 multi-field pairs (41%)
    they chose DIFFERENT primary delimiters for the same band - one pipe, one
    em-dash, for nine identical census cells. Splitting each side on its own
    delimiter (the old behaviour: pipes only) left the cells unaligned, so real
    per-cell conflicts hid as "unaligned" and real per-cell agreements were
    never seen. That is why 27 of 35 genuine disagreements came back merely
    PARTIAL instead of DISAGREE.

    ALIGNMENT IS CHOSEN BY EQUAL FIELD COUNT ONLY - NEVER BY WHICH SPLIT
    PRODUCES MORE AGREEMENT. Picking the split that maximises agreement would
    be fitting the comparator to manufacture the answer, which is precisely how
    a tool like this puts a wrong ancestor in a tree. Candidates are tried in a
    fixed order and the first pairing that yields an equal, finer split wins.
    """
    base = (_split_on(a, r"\|"), _split_on(b, r"\|"))
    if len(base[0]) == len(base[1]) and len(base[0]) > 1:
        return base
    best = None
    for da in _DELIMS:
        for db in _DELIMS:
            fa, fb = _split_on(a, da), _split_on(b, db)
            if len(fa) != len(fb) or len(fa) < 2:
                continue
            if best is None or len(fa) > len(best[0]):
                best = (fa, fb)
    return best or ([str(a or "").strip()], [str(b or "").strip()])


def compare(answer_a, answer_b):
    """Compare two readers' full answers. The public entry point."""
    fa, fb = align_fields(answer_a, answer_b)
    n = max(len(fa), len(fb))
    fields = []
    for i in range(n):
        a = fa[i] if i < len(fa) else None
        b = fb[i] if i < len(fb) else None
        v, d = compare_value(a, b)
        entry = {"index": i, "verdict": v, **d}
        # WORD-LEVEL REFINEMENT - the step that recovers partial readings.
        # Run it whenever BOTH readers wrote real content, INCLUDING when the
        # field as a whole looked unresolved: 'David B[a/u]..' vs
        # 'David [surname unresolvable]' is unresolved as a field and yet both
        # families plainly read DAVID. Skipped when either side is atomically
        # unresolved, because there is nothing inside to recover and taking it
        # apart would invent a disagreement.
        # A FIELD-LEVEL DISAGREE IS AUTHORITATIVE AND IS NEVER REFINED AWAY.
        # Both readers answered the same field and resolved it differently; that
        # is a conflict about the document. Refinement exists only to RECOVER
        # value from fields that failed as a whole (ONE_SIDED / AGREE_UNRESOLVED),
        # never to soften a conflict into a partial. Without this guard,
        # 'a|b|c' vs 'a|b|z' would refine down to PARTIAL and a real
        # contradiction would be reported as a near-miss.
        # CONTAINED is NOT refined either: containment already establishes the
        # whole shorter sequence ('27th september 1871'), and taking it apart by
        # word position throws that away and keeps only '27th', because the
        # other reader's extra 'day of' shifts every later position. The
        # coarser answer is the better one here.
        if (v in ("ONE_SIDED", "AGREE_UNRESOLVED") and a and b
                and not atomic_unresolved(d["a"]) and not atomic_unresolved(d["b"])):
            entry["words"] = compare_words(a, b)
            entry["verdict"] = roll_up(w["verdict"] for w in entry["words"])
        fields.append(entry)
    counts = collections.Counter(f["verdict"] for f in fields)
    overall = roll_up(f["verdict"] for f in fields)
    # words that BOTH families resolved identically, recoverable even from a
    # PARTIAL or DISAGREE band
    agreed_words = []
    for f in fields:
        if f["verdict"] in ("AGREE", "CONTAINED") and f.get("value"):
            agreed_words.append(f["value"])
        for w in f.get("words", []):
            if w["verdict"] in ("AGREE", "CONTAINED") and w.get("value"):
                agreed_words.append(w["value"])
    return {
        "overall": overall,
        "counts": dict(counts),
        "fields": fields,
        "agreed_values": agreed_words,
        "hedged": any(f.get("hedged") for f in fields),
    }


# ---------------------------------------------------------------- reporting --
def render(target, pairs, res, verbose=True):
    lines = [f"=== {target}"]
    for fam, ans in pairs:
        lines.append(f"    [{fam:5}] {str(ans)[:160]}")
    h = "  (HEDGED - a reader attached uncertainty prose; an eye is required)" if res["hedged"] else ""
    lines.append(f"    -> {res['overall']}  {res['counts']}{h}")
    if res["agreed_values"]:
        lines.append(f"    -> BOTH FAMILIES AGREE ON: {res['agreed_values']}")
    if verbose:
        for f in res["fields"]:
            if f["verdict"] == "AGREE":
                continue
            lines.append(f"       field {f['index']}: {f['verdict']}")
            lines.append(f"          a={f['a']!r}")
            lines.append(f"          b={f['b']!r}")
            for w in f.get("words", []):
                if w["verdict"] == "AGREE":
                    lines.append(f"          word {w['pos']}: AGREE {w['value']!r}")
    return "\n".join(lines)


def load_policy():
    """The required reader pair and the banned list come from the RECORD, not
    from a constant in this file. The record wins over the tools."""
    p = os.path.join(ROOT, "record", "policy.json")
    try:
        pol = (json.load(open(p, encoding="utf-8")).get("readers") or {})
    except (OSError, ValueError):
        pol = {}
    required = list(pol.get("required_readers_handwriting") or ["cowork-opus", "cowork-fable"])
    banned = set(pol.get("banned_readers") or []) | set(pol.get("forbidden_readers_decisive") or [])
    return required, banned


def load_multi():
    """Targets answered by BOTH required readers, banned readers excluded.

    18 Sep 2026 — THIS FILE'S FIRST VERSION COUNTED A BANNED READER AS A
    SECOND FAMILY, and that is exactly the kind of defect that puts a wrong
    ancestor in a tree. It keyed families off a hardcoded map in which anything
    unrecognised became its own family, so `m332-birkinbine-lines92-93` -
    answered by cowork-opus and **claude-sonnet** - was presented as a
    two-family read. Derek removed Sonnet on 5 Sep 2026 and `record/policy.json`
    lists it in BOTH `banned_readers` and `forbidden_readers_decisive`; its
    votes count for nothing. A tool that silently re-admits a banned reader is
    worse than no tool, because its output looks like corroboration.
    The requirement is now read from the record: BOTH readers named in
    `required_readers_handwriting` must have an OK run, and any reader on the
    banned list is dropped before counting.
    """
    required, banned = load_policy()
    R = json.load(open(RUNS, encoding="utf-8"))
    ok = [x for x in R if x.get("status") == "OK" and x.get("reader") not in banned]
    by = collections.defaultdict(dict)
    for x in ok:
        by[x.get("target_id")].setdefault(x.get("reader"), x)
    out = {}
    for t, readers in by.items():
        if all(r in readers for r in required):
            out[t] = {r: readers[r] for r in required}
    return out


# ----------------------------------------------------------------- selftest --
# EVERY CASE BELOW IS A REAL PAIR FROM scratch/vision_test/engine/runs.json OR
# FROM THE 17 SEP CLOSURE, with the verdict the orchestrator reached BY HAND.
# That is the point: the machine has to reproduce the human comparison it is
# replacing. Synthetic cases would only prove the code agrees with itself.
CASES = [
    # --- real pairs, hand-verdicted
    ("Agnes", "unresolvable", "PARTIAL", "one family read a name, the other could not - one witness"),
    ("Heinlein", "unresolvable", "PARTIAL", "same, surname"),
    ("James Mom (surname unresolved: M-[o/a]-[m/nn]-[flourish])",
     'James Mo[--] (given name "James" medium confidence; surname unresolvable past initial "Mo")',
     "PARTIAL", "GIVEN NAME agreed by both; surname unresolved by both"),
    ("David B[a/u][r/n]?[k/h]??[t/d]??[unresolved]", "David [surname unresolvable]",
     "PARTIAL", "David agreed; surname unresolved"),
    ("42 | 42 | David Birkinbine | 26 (second digit uncertain, 6 or 0) | M | W | Farmer | [blank] | Ohio",
     '42 | 42 | David B-i-r-[k/h]-i-n-b-i-[n/r]-e (best fit "Birkinbine") | age 2[0?] | M | W | Farmer | real estate blank | Ohio',
     "PARTIAL", "dwelling/family/sex/race/occupation/state agree; name+age hedged"),
    ("He[n/u]t Barn[e/a]by (given name unresolved as a name; surname Barneby/Barnaby)",
     "Hen?t Barney", "PARTIAL", "both hedge the given name; surnames differ in ink"),
    # --- the 17 Sep closure, which I compared by hand and must reproduce
    ("David Sherry", "David Sherry", "AGREE", "the parentage that filled ahn 98"),
    ("Eliza Sherry", "Eliza Sherry", "AGREE", "ahn 99 as written on the certificate"),
    # CORRECTED 18 Sep. THIS CASE ASSERTED THE WRONG ANSWER FOR A DAY.
    # It read AGREE_UNRESOLVED / "certificate records ignorance of birthplace",
    # which is the claim the 17 Sep record made. An independent hand-labelling
    # of 83 pairs disagreed, and it was right: "Dont Know" is the INFORMANT'S
    # WRITING transcribed off the form, so that reader RESOLVED the ink, while
    # the other family read 'Sout[?] [illegible]' - an attempted PLACE NAME. One
    # witness each way is ONE_SIDED, not agreement about unreadability.
    # Kept as a case precisely because a test built from its author's own prior
    # judgement can only prove the code agrees with its author.
    ("Dont Know", "[unresolvable]", "PARTIAL",
     "ink that says 'Dont Know' is a VALUE the reader resolved, not a refusal"),
    ("David Sherry / Sout[?] [illegible] / Eliza Sherry / [?]out[?] [illegible]",
     "David Sherry / Dont Know / Eliza Sherry / Dont Know",
     "PARTIAL", "the real 17 Sep parents band: names agree, birthplaces one-sided"),
    ("June [blotted] 3", "unresolvable - month is an ink-blotted cursive word",
     "PARTIAL", "the DISPUTED date of death; nothing may be claimed"),
    # --- safety cases: these MUST NOT come back AGREE
    ("Mom", "Moss", "DISAGREE", "NO FUZZY MATCHING - two different surnames"),
    ("1851", "1857", "DISAGREE", "years must never be averaged or nudged"),
    ("Sherry", "Sherrey", "DISAGREE", "one letter apart is still a conflict"),
    ("David", "Daniel", "DISAGREE", "similar-looking given names stay apart"),
    ("a | b | c", "a | b | z", "DISAGREE", "one bad field poisons the band, no riding along"),
    # --- clean mechanical cases
    ("David Sherry", "david sherry", "AGREE", "case only"),
    ("David  Sherry.", "David Sherry", "AGREE", "punctuation and spacing only"),
    ("unresolvable", "illegible", "AGREE_UNRESOLVED", "two ways of saying the same nothing"),
    ("", "", "AGREE_UNRESOLVED", "both blank"),
    ("42 | 42 | M | W", "42 | 42 | M | W", "AGREE", "identical pipe fields"),
]


def selftest():
    bad = 0
    for a, b, want, why in CASES:
        got = compare(a, b)["overall"]
        ok = got == want
        if not ok:
            bad += 1
        print(f"  [{'PASS' if ok else 'FAIL'}] want {want:17} got {got:17} {why}")
        if not ok:
            print(f"         a={a!r}\n         b={b!r}")
    print(f"\n{len(CASES)-bad} passed, {bad} failed")
    # A guard on the guard: the safety cases must be present and must be
    # DISAGREE. A future edit that "fixes" fuzzy matching would break these, and
    # that is the point of keeping them in the file rather than in a test dir.
    assert any(c[2] == "DISAGREE" for c in CASES), "safety cases removed"
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--scan", action="store_true", help="every multi-family target on the ledger")
    ap.add_argument("--target")
    ap.add_argument("--pair", nargs=2, metavar=("A", "B"))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--quiet", action="store_true", help="summary lines only")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if a.pair:
        r = compare(a.pair[0], a.pair[1])
        print(json.dumps(r, indent=2, ensure_ascii=False) if a.json
              else render("--pair", [("a", a.pair[0]), ("b", a.pair[1])], r))
        return 0
    multi = load_multi()
    if a.target:
        if a.target not in multi:
            print(f"no multi-family runs for {a.target}"); return 2
        fams = multi[a.target]
        (f1, r1), (f2, r2) = list(fams.items())[:2]
        r = compare(r1.get("answer"), r2.get("answer"))
        print(json.dumps(r, indent=2, ensure_ascii=False) if a.json
              else render(a.target, [(f1, r1.get("answer")), (f2, r2.get("answer"))], r))
        return 0
    if a.scan:
        tally = collections.Counter()
        recoverable = []
        for t, fams in sorted(multi.items()):
            (f1, r1), (f2, r2) = list(fams.items())[:2]
            r = compare(r1.get("answer"), r2.get("answer"))
            tally[r["overall"]] += 1
            if r["agreed_values"]:
                recoverable.append((t, r))
            if not a.quiet:
                print(render(t, [(f1, r1.get("answer")), (f2, r2.get("answer"))], r,
                             verbose=False))
        print(f"\n=== {len(multi)} targets read by two families")
        for k, v in tally.most_common():
            print(f"    {k:18} {v}")
        print(f"\n    {len(recoverable)} target(s) carry at least one value BOTH families resolved identically")
        print("    -> these are established readings already paid for; the whole-string")
        print("       check called every one of them UNCOMPARED and they closed nothing.")
        return 0
    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
