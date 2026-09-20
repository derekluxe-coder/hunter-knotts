#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""dna_reply_log.py - a REPLY from a living DNA match, recorded as what it is: TESTIMONY.

WHY THIS EXISTS (20 Sep 2026)
-----------------------------
Eight letters to eight GEDmatch matches are drafted and approved (scratch/dna/
MESSAGES_TO_SEND.md, 19 Sep 2026). None has been sent; there are zero replies. This tool
is built BEFORE the first reply arrives, because the dangerous moment is the one where a
stranger's friendly email names an ancestor and a tired session writes that name onto the
chart. This record has suffered that failure mode repeatedly; the fix has to be mechanical.

WHAT A REPLY IS, decided from the record's own rules and not invented here
-------------------------------------------------------------------------
A reply is an assertion by a LIVING PERSON. It is not a document. Therefore:

  * It can NEVER FILL a slot. record/CONFIDENCE_POLICY.md:58-61 - "A link is CONFIRMED when
    a DOCUMENT names the relationship for the person themselves ... Not when a name merely
    matches at the right time and place, however well it fits." record/policy.json:184
    (closures.FILLED) - "a registered document names the relationship for that person
    (event id, E....)". A reply is not a registered document, so no E... can rest on it.

  * It can NEVER be the substance of a negative (N...). record/policy.json:185
    (closures.CLOSED) requires "a logged negative enumerates every unit of a record series",
    and the verdict of a negative is COMPUTED, not written: tools/negative.py:2-6 and its
    TEMPLATE (lines 27-48) require coverage.units each carrying `read_by` engine run ids,
    with record/policy.json:163 min_strong_readers_closing = 2 drawn from
    record/policy.json:151 strong_readers (claude-opus, cowork-opus, cowork-fable). A human
    correspondent is not an engine run and an email is not a coverage unit. "Our family has
    no record of that" enumerates nothing. The ONLY way a reply touches a negative is by
    naming the series that should then be enumerated by strong readers - and the negative
    still rests entirely on those enumerated units.

  * It can NEVER be one of the >= 2 registered documents a graded conclusion cites.
    tools/conclude.py:153-169 requires every cited document to be present in
    record/sources.json AND to exist on disk under deploy/main/ or snap/main/
    (tools/conclude.py:95-123, "Registration is not possession"). A reply has no such image;
    and registering an email as a source in order to cite it would be exactly the
    promotion-by-paperwork this record forbids. tools/queue_ledger.py:122-135 re-validates
    the conclusion at close time, so the hole cannot be opened later either.

  * It can NEVER be an identity/blocker (ID...) on its own: record/policy.json identity
    block (min_facts 3, min_non_name_facts 1) is built from source_ids - documents.

  WHAT A REPLY CAN LEGITIMATELY DO, and this is not small:
    - AIM a document hunt: name a county, a parish, a surname, a date window, a repository.
      Its home register for that is record/routes_log.jsonl via tools/route.py, which exists
      precisely to name a route BEFORE anything is opened (tools/route.py:2-19).
    - EXCLUDE an alternative candidate, or BOUND a generation depth, when combined with the
      shared-cM arithmetic already held in dna/gedmatch/.
    - Stand as a typed POSITION inside an existing conflict in record/conflicts.json - the
      record already types positions as "inference", "lead", "record (informant statement)"
      and so on - provided its type says plainly that it is testimony, and provided the
      conflict carries a resolves_if naming the DOCUMENT that would settle it
      (record/CONFIDENCE_POLICY.md:85-86).
    None of those three extends the chart by one person, and none closes a slot.
    A slot closes ONLY through tools/queue_ledger.py with a validated E / N / ID / GC id
    (tools/queue_ledger.py:162-180; CLAUDE.md never-list item 7; .claude/PIN.md:11-13).

HOW THIS TOOL ENFORCES THAT
---------------------------
Every promotion word and every closure flag is REFUSED at the command line with exit code 3
and the citation printed. There is no --force. Asking this tool to mark a reply as filling
a slot is not a warning; it is a hard failure, by design.

PRIVACY (record/ standing rule; the same gate tools/dna_crosscheck.py:35-44 applies)
------------------------------------------------------------------------------------
No email address, no kit number, no eKit token, no profileUrl is ever written into
REPLY_TRACKER.json or printed - not even inside a verbatim reply. Verbatim text is stored
with those values REDACTED IN PLACE and each redaction counted, so nothing is silently
dropped; the unredacted original stays where it already is (the mailbox), reachable by
--message-ref. Matches are referred to by their project tag and by a reproducible QUERY
against scratch/night_ahn331/target_contacts.json, never by kit and never by email.

USAGE
    python tools/dna_reply_log.py seed              # (re)build the eight entries; idempotent
    python tools/dna_reply_log.py check             # state of all eight (also --check)
    python tools/dna_reply_log.py check --json
    python tools/dna_reply_log.py sent  --tag RIC_R-M167 --at 2026-09-21T09:14:00
    python tools/dna_reply_log.py reply --tag RIC_R-M167 --at 2026-09-23T18:02:00 \\
        --text "..." [--text-file f] [--message-ref <mailbox id>] \\
        [--bounds "..."] [--excludes "..."] [--aims "..."] [--route RT0042]
    python tools/dna_reply_log.py reply --tag X --at ... --text ... --fills-slot 511   # REFUSED
    python tools/dna_reply_log.py selftest          # every refusal path, on a temp file
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
from pathlib import Path

os.environ["PYTHONUTF8"] = "1"
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from atomic_json import write_atomic  # noqa: E402

TRACKER = ROOT / "scratch" / "dna" / "REPLY_TRACKER.json"
CONTACTS = ROOT / "scratch" / "night_ahn331" / "target_contacts.json"
LETTERS = ROOT / "scratch" / "dna" / "MESSAGES_TO_SEND.md"
ONETOMANY = ROOT / "dna" / "gedmatch" / "onetomany_20260919.json"
SCHEMA_VERSION = "1.0.0"

EXIT_OK, EXIT_USAGE, EXIT_REFUSED = 0, 2, 3

# --------------------------------------------------------------------------------------
# THE REGISTER. One string, quoted into every entry, so the file itself carries the rule.
# --------------------------------------------------------------------------------------
REGISTER = "TESTIMONY (living correspondent) - a LEAD, never a document"
REGISTER_BLOCK = {
    "name": REGISTER,
    "what_it_is": ("an assertion by a living person about their own family, made in 2026. "
                   "Not a record made by a record-keeper at the time of the event."),
    "may_fill_a_slot": False,
    "may_close_a_slot_as_a_negative": False,
    "may_be_cited_as_a_graded_conclusion_document": False,
    "may_be_an_identity_or_blocker": False,
    "may_extend_the_chart": False,
    "may_aim_a_document_hunt": True,
    "may_exclude_an_alternative_or_bound_a_depth": True,
    "may_stand_as_a_typed_conflict_position": True,
    "lives_in": [
        "scratch/dna/REPLY_TRACKER.json (this file - outside record/, which is the point)",
        "record/routes_log.jsonl as an RT route, written with tools/route.py BEFORE anything "
        "is opened (tools/route.py:2-19)",
        "record/conflicts.json as a POSITION whose `type` names it as testimony, under a "
        "conflict that carries a resolves_if naming the document that would settle it "
        "(record/CONFIDENCE_POLICY.md:85-86)",
    ],
    "may_never_enter": [
        "record/sources.json (a source needs an image on disk + route_id + captured; "
        "record/policy.json:65 required_source_fields)",
        "record/events.json (closures.FILLED needs a registered document - policy.json:184)",
        "record/negatives.json coverage.units (verdict computed from engine reads - "
        "tools/negative.py:27-48, policy.json:163 min_strong_readers_closing = 2)",
        "record/conclusions.json documents[] (must be in sources.json AND on disk - "
        "tools/conclude.py:153-169)",
        "record/identities.json source_ids",
    ],
    "citations": [
        "record/CONFIDENCE_POLICY.md:58-61 - a link is CONFIRMED only by a document naming "
        "the relationship for the person themselves",
        "record/CONFIDENCE_POLICY.md:21-23 - UNVERIFIED: asserted somewhere, never seen in a "
        "record; never published as a fact, carried only as a lead",
        "record/CONFIDENCE_POLICY.md:87 - a grade may be raised only by a new document, "
        "never by accumulated confidence",
        "record/policy.json:184-187 - the four closures: FILLED / CLOSED / BLOCKED / CONCLUDED",
        "tools/queue_ledger.py:162-180 - --via must be E... / N... / ID... / GC...; a slot "
        "never closes on narration",
        ".claude/PIN.md:11-13 and CLAUDE.md never-list item 7 - narration closes nothing",
        "tools/dna_crosscheck.py:27-33 - a DNA match can BOUND or CORROBORATE, never CONFIRM",
    ],
}

ALLOWED_STATUS = ("DRAFTED_NOT_SENT", "SENT", "REPLIED", "DECLINED", "BOUNCED",
                  "NO_REPLY", "WITHDRAWN")
# Statuses that belong to the ahn ledger, not to a letter. Asking for one is a hard failure.
FORBIDDEN_STATUS = ("FILLED", "CLOSED", "CONCLUDED", "BLOCKED", "CONFIRMED", "PROBABLE",
                    "REGISTERED", "PROVEN", "RESOLVED")

# Promotion language: a reply may describe what was SAID, never what is now TRUE of the chart.
PROMOTION_PATTERNS = (
    (r"\bconfirm(?:s|ed|ing)?\b", "'confirm' - only a document naming the relationship for "
     "the person themselves confirms a link (record/CONFIDENCE_POLICY.md:58-61)"),
    (r"\bprove[sdn]?\b|\bproven\b", "'prove' - testimony proves nothing in this record"),
    (r"\bestablish(?:es|ed)\b", "'establish' - a reply establishes no link"),
    (r"\bsettle[sd]?\b", "'settle' - a conflict is settled by the record named in its "
     "resolves_if, not by a correspondent"),
    (r"\bfills?\b.{0,20}\bslot\b|\bslot\b.{0,20}\bfilled\b", "filling a slot - slots close "
     "only through tools/queue_ledger.py with a validated id"),
    (r"\bcloses?\b.{0,20}\bslot\b", "closing a slot"),
    (r"\bis the (?:father|mother|parent|son|daughter|wife|husband) of\b",
     "a bare relationship claim - state what the correspondent SAID, in reported speech"),
    (r"\bwe now know\b|\bthis means she is\b|\bthis means he is\b", "a conclusion stated as "
     "fact - a reply may only bound, exclude or aim"),
    (r"\bCONFIRMED\b|\bPROVEN\b", "a grade word"),
)
# A reply may cite a route (RT...). It may never be attached to a document or closure id.
ID_PATTERNS = (
    (r"\bE\d{3,4}\b", "an event id"),
    (r"\bN\d{3}\b", "a negative id"),
    (r"\bID\d{3}\b", "an identity id"),
    (r"\bGC\d{3}\b", "a graded-conclusion id"),
    (r"\bmedia/\S+", "a registered media path"),
)

# --------------------------------------------------------------------------------------
# PRIVACY GATE - values, not words (same shape as tools/dna_crosscheck.py assert_privacy).
# --------------------------------------------------------------------------------------
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
KIT_RE = re.compile(r"\b[A-Z]{1,2}\d{6,7}\b")   # GEDmatch (2 letters + 7 digits) and FTDNA (B + 7)
EKIT_RE = re.compile(r"_ekit=[A-Za-z0-9+/=]+")
B64_RE = re.compile(r"\b[A-Za-z0-9+/]{16,}={1,2}")
URL_RE = re.compile(r"https?://\S*(?:gedmatch|familytreedna|ancestry)\S*", re.I)


def scrub(text):
    """Redact every identifying value IN PLACE and count what was removed.

    Nothing is silently dropped: each redaction leaves a visible [REDACTED:<class>] marker
    and is counted in the entry, so a later reader can see exactly how much was removed and
    fetch the original from the mailbox via message_ref.
    """
    counts = {}

    def sub(pat, label, s):
        n = len(pat.findall(s))
        if n:
            counts[label] = counts.get(label, 0) + n
            s = pat.sub(f"[REDACTED:{label}]", s)
        return s

    t = text or ""
    t = sub(EKIT_RE, "ekit", t)
    t = sub(URL_RE, "dna-site-url", t)
    t = sub(EMAIL_RE, "email", t)
    t = sub(KIT_RE, "kit", t)
    t = sub(B64_RE, "opaque-id", t)
    return t, [{"class": k, "count": v} for k, v in sorted(counts.items())]


def assert_privacy(blob, where):
    """Fail loudly rather than write or print an identifier. No --force exists."""
    s = blob if isinstance(blob, str) else json.dumps(blob, ensure_ascii=False)
    for pat, what in ((EKIT_RE, "an eKit token"), (EMAIL_RE, "an email address"),
                      (KIT_RE, "a DNA kit number"), (B64_RE, "an opaque base64 identifier")):
        m = pat.search(s)
        if m:
            print(f"PRIVACY GATE: {where} contains {what} ({m.group(0)[:6]}...); refusing.")
            raise SystemExit(EXIT_REFUSED)
    return blob


def emit(text):
    assert_privacy(text, "printed output")
    print(text)


def _rel(path):
    try:
        return str(Path(path).relative_to(ROOT))
    except ValueError:
        return str(path)


# --------------------------------------------------------------------------------------
# Seeding: read the approved letters and the held GEDmatch pull; keep identifiers in RAM.
# --------------------------------------------------------------------------------------
LETTER_HEAD = re.compile(r"^## TO:\s*(\S+)\s*\((.*?)\)\s*$", re.M)


def _letters_by_kit():
    """{kit: {question, line, haplogroup_asserted, cm_in_letter}} - kits stay in memory."""
    if not LETTERS.exists():
        return {}
    text = LETTERS.read_text(encoding="utf-8", errors="replace")
    out = {}
    heads = list(LETTER_HEAD.finditer(text))
    for i, m in enumerate(heads):
        meta = m.group(2)
        body = text[m.end():heads[i + 1].start() if i + 1 < len(heads) else len(text)]
        kit = None
        for part in (p.strip() for p in meta.split(",")):
            if KIT_RE.fullmatch(part):
                kit = part
        cm = next((float(p.split()[0]) for p in (q.strip() for q in meta.split(","))
                   if p.endswith("cM")), None)
        hap = re.search(r"(father|mother)-line\s+(\S+)", meta)
        q = re.search(r"(If you are willing[^\n]*(?:\n[^\n]+)*?)\n\s*\n", body)
        if kit:
            out[kit] = {
                "question_asked": " ".join(q.group(1).split()) if q else None,
                "line": (hap.group(1) if hap else None),
                "haplogroup_asserted_in_letter": (hap.group(2) if hap else None),
                "shared_cm_in_letter": cm,
            }
    return out


def _measured_by_kit():
    """{kit: measured fields} from the 19 Sep GEDmatch one-to-many pull. Kits stay in RAM."""
    if not ONETOMANY.exists():
        return {}, None
    d = json.loads(ONETOMANY.read_text(encoding="utf-8"))
    rows = d.get("data") or []
    out = {}
    for r in rows:
        k = str(r.get("kit_num") or "")
        if k:
            out[k] = {
                "shared_cm": r.get("shared_cm"),
                "largest_segment_cm": r.get("largest"),
                "gedmatch_gen_estimate": round(float(r.get("gen") or 0), 2),
                "x_shared_cm": r.get("x_shared_cm"),
                "sex_on_kit": r.get("sex"),
                "y_haplogroup": r.get("Y_haplo") or None,
                "mt_haplogroup": r.get("MT_haplo") or None,
                "has_gedcom_attached": bool(r.get("id_family")),
                "test_source": r.get("source") or None,
            }
    return out, d.get("captured_utc")


FATHER_BEARS_ON = {
    "conflict_id": "L001",
    "conflict_status_when_seeded": "LEGACY - UNTRIAGED",
    "conflict_subject_ahn": 1,
    "conflict_question": ("Derek's paternal haplogroup is R-M167/SRY2627, a Pyrenean "
                          "signature, under a Scottish surname: deep Iberian founder, a "
                          "misattributed parentage event, or a name change?"),
    "open_ahn_slots": [128],
    "open_slot_note": ("slot 128 = father of Thomas Hunter (ahn 64); open in "
                       "record/queue_ledger.json as seeded 2026-09-17"),
}
MOTHER_BEARS_ON = {
    "conflict_id": None,
    "conflict_status_when_seeded": ("no conflict id exists for this wall; it is carried as an "
                                    "OPEN SLOT, not a conflict. Adjacent: L017 (Thomas "
                                    "Cartwright, ahn 254, LEGACY - UNTRIAGED) is about "
                                    "Matilda's father, not the matriline."),
    "conflict_subject_ahn": 255,
    "conflict_question": ("Who was the mother of Bathsheba Cartwright (ahn 255)? The "
                          "matriline runs 1 > 3 > 7 > 15 > 31 > 63 > 127 > 255, so slot 511 "
                          "is the mtDNA wall."),
    "open_ahn_slots": [511],
    "open_slot_note": ("slot 511 = mother of Bathsheba Cartwright (ahn 255); open in "
                       "record/queue_ledger.json as seeded 2026-09-17"),
}

FATHER_BOUNDS = [
    "If the correspondent's documented paternal line is NOT Hunter, that CORROBORATES "
    "(never confirms) reading L001 hypothesis (1) - an old Iberian-founder branch carried "
    "under several surnames - and it aims a surname-and-region document hunt.",
    "If the correspondent's documented paternal line IS Hunter with a stated region, it "
    "gives a county and a date window to hunt in, which is the only thing that can move "
    "slot 128: a Madison County guardian appointment, a marriage bond naming a Hunter "
    "surety, an estate settlement.",
    "With the shared-cM arithmetic already held (this row's shared_cm and GEDmatch gen "
    "estimate), a named earliest paternal ancestor with dates can EXCLUDE a proposed common "
    "ancestor as sitting too recently or too far back for the segment total.",
]
FATHER_EXCLUDES = [
    "It can exclude a CANDIDATE common ancestor. It cannot exclude hypothesis (2), the "
    "misattributed parentage event: no correspondent's tree can speak to a break inside "
    "Derek's own documented line.",
    "L001's own text names what would resolve it - a Big Y-700 test plus documents. A reply "
    "is neither, and must never be logged as resolving it.",
]
MOTHER_BOUNDS = [
    "An earliest documented maternal-line ancestor with a PLACE gives a country, a county "
    "and a surname set to hunt for the mother of Bathsheba Cartwright (slot 511).",
    "Four independent exact H13a1a1a matrilines agreeing on a region would bound where "
    "Bathsheba's own matriline can have come from - a bound on the SEARCH, never a fact "
    "about her mother.",
    "A dated maternal line lets the shared-cM total and the GEDmatch gen estimate test "
    "whether a proposed common matrilineal ancestor is even reachable at that depth.",
]
MOTHER_EXCLUDES = [
    "It can exclude a proposed origin region or a proposed candidate mother by making her "
    "matriline impossible. It can never name Bathsheba's mother: only a document naming the "
    "relationship for Bathsheba herself can do that (record/CONFIDENCE_POLICY.md:58-61).",
    "mtDNA is shared by every descendant of a matriline for many generations; an exact "
    "H13a1a1a match bounds nothing about a specific woman by itself.",
]
CANNOT = [
    "Cannot fill an ahn slot (no E... can rest on testimony).",
    "Cannot close one as a negative (a correspondent enumerates no units and is not one of "
    "record/policy.json:151 strong_readers).",
    "Cannot be one of the >= 2 registered documents a graded conclusion cites "
    "(tools/conclude.py:153-169 - registered in sources.json AND present on disk).",
    "Cannot raise the grade of anything already on the chart "
    "(record/CONFIDENCE_POLICY.md:87).",
    "Cannot put a name in the frontier column, a member tree, or a person card.",
]


def seed(path=TRACKER):
    contacts = json.loads(CONTACTS.read_text(encoding="utf-8"))
    letters = _letters_by_kit()
    measured, captured = _measured_by_kit()
    existing = {}
    if path.exists():
        try:
            old = json.loads(path.read_text(encoding="utf-8"))
            existing = {t["tag"]: t for t in old.get("targets", [])}
        except ValueError:
            existing = {}

    targets = []
    for i, c in enumerate(contacts, start=1):
        tag, kit = c.get("tag"), str(c.get("kit") or "")
        L = letters.get(kit, {})
        M = measured.get(kit, {})
        line = L.get("line") or ("father" if "R-" in (tag or "") else "mother")
        bears = dict(FATHER_BEARS_ON if line == "father" else MOTHER_BEARS_ON)
        asserted = L.get("haplogroup_asserted_in_letter")
        held = (M.get("y_haplogroup") if line == "father" else M.get("mt_haplogroup"))
        mismatch = None
        if asserted and held and asserted != held:
            if held.startswith(asserted):
                mismatch = (f"UNDERSTATED: the letter names {asserted}; the held 19 Sep pull "
                            f"records the more specific downstream branch {held} for this "
                            f"row. The letter's claim is true and cautious.")
            else:
                mismatch = (f"NOT SUPPORTED BY HELD DATA: the letter tells this "
                            f"correspondent we share {asserted}; the held 19 Sep pull "
                            f"records {held} for this row, which is not that branch. This "
                            f"changes what a reply from this person can bound, and the "
                            f"letter should be corrected before it is sent.")
        prev = existing.get(tag, {})
        targets.append({
            "target_id": f"T{i}",
            "tag": tag,
            "line": line,
            # PRIVACY: no kit, no email, no profileUrl - a reproducible QUERY instead.
            "kit_ref": f"target_contacts.json -> tag == '{tag}'",
            "kit_query": (f"the row in dna/gedmatch/onetomany_20260919.json whose kit_num "
                          f"equals the kit recorded for tag '{tag}' in "
                          f"scratch/night_ahn331/target_contacts.json "
                          f"(shared_cm == {M.get('shared_cm')})"),
            "identifiers_held_in": "scratch/night_ahn331/target_contacts.json (not copied here)",
            "contact_channel": "email (address never written into this file)",
            "letter": {
                "file": "scratch/dna/MESSAGES_TO_SEND.md",
                "approved": "2026-09-19",
                "question_asked": L.get("question_asked"),
                "haplogroup_asserted_in_letter": asserted,
                "shared_cm_in_letter": L.get("shared_cm_in_letter"),
                "letter_vs_held_data": mismatch,
            },
            "measured": dict(M, pull="dna/gedmatch/onetomany_20260919.json",
                             pull_captured_utc=captured),
            "bears_on": bears,
            "date_sent": prev.get("date_sent"),
            "date_replied": prev.get("date_replied"),
            "reply_verbatim": prev.get("reply_verbatim"),
            "would_bound": FATHER_BOUNDS if line == "father" else MOTHER_BOUNDS,
            "would_exclude": FATHER_EXCLUDES if line == "father" else MOTHER_EXCLUDES,
            "cannot_do": CANNOT,
            "register": REGISTER,
            "status": prev.get("status", "DRAFTED_NOT_SENT"),
            "replies": prev.get("replies", []),
        })

    doc = {
        "schema_version": SCHEMA_VERSION,
        "generated": dt.datetime.now().isoformat(timespec="seconds"),
        "generator": "tools/dna_reply_log.py",
        "what_this_is": ("the correspondence ledger for the eight approved DNA letters. It "
                         "lives in scratch/, NOT in record/, because a reply is testimony "
                         "and testimony is not part of the record's evidence chain."),
        "register": REGISTER_BLOCK,
        "status_vocabulary": list(ALLOWED_STATUS),
        "forbidden_status_words": list(FORBIDDEN_STATUS),
        "privacy": {
            "rule": "record/ standing rule; the same gate as tools/dna_crosscheck.py:35-44",
            "emitted": "project tag + reproducible query + measured numbers",
            "never_emitted": ["email", "kit number", "eKit token", "profileUrl",
                              "correspondent's personal name beyond the project tag"],
            "verbatim_handling": ("stored with identifiers REDACTED IN PLACE and counted; "
                                  "the unredacted original stays in the mailbox, reachable "
                                  "by message_ref"),
        },
        "how_a_reply_is_processed": "scratch/dna/REPLY_PROTOCOL.md",
        "targets": targets,
    }
    assert_privacy(doc, "REPLY_TRACKER.json")
    write_atomic(str(path), doc, indent=1)
    sent = sum(1 for t in targets if t["date_sent"])
    rep = sum(1 for t in targets if t["replies"])
    emit(f"seeded {len(targets)} target(s) into {_rel(path)} "
         f"({sent} sent, {rep} with replies; existing replies preserved)")
    return EXIT_OK


# --------------------------------------------------------------------------------------
def _load(path):
    if not path.exists():
        emit(f"REFUSED: {_rel(path)} does not exist - run: "
             f"python tools/dna_reply_log.py seed")
        raise SystemExit(EXIT_USAGE)
    return json.loads(path.read_text(encoding="utf-8"))


def _find(doc, tag):
    t = next((x for x in doc["targets"] if x["tag"] == tag), None)
    if t is None:
        emit(f"REFUSED: no target tagged {tag!r}. Known tags: "
             + ", ".join(x["tag"] for x in doc["targets"]))
        raise SystemExit(EXIT_USAGE)
    return t


def _iso(s, what):
    try:
        return dt.datetime.fromisoformat(s).isoformat(timespec="seconds")
    except Exception:
        emit(f"REFUSED: {what} must be an ISO timestamp (2026-09-23T18:02:00), got {s!r}")
        raise SystemExit(EXIT_USAGE)


def _refuse(msg, cites):
    emit("REFUSED - this tool records TESTIMONY, and what you asked for is a CLAIM the "
         "register does not allow.")
    emit("  " + msg)
    for c in cites:
        emit("  cite: " + c)
    emit("  If a document really does say it, register the DOCUMENT and close the slot with "
         "tools/queue_ledger.py. A reply is never that document.")
    raise SystemExit(EXIT_REFUSED)


def _check_claim_text(field, text):
    if not text:
        return
    for pat, why in PROMOTION_PATTERNS:
        m = re.search(pat, text, re.I)
        if m:
            _refuse(f"--{field} says {m.group(0)!r}: {why}.",
                    ["record/CONFIDENCE_POLICY.md:58-61", "record/policy.json:184-187"])
    for pat, what in ID_PATTERNS:
        m = re.search(pat, text)
        if m:
            _refuse(f"--{field} cites {what} ({m.group(0)}). A reply is not attached to a "
                    f"document or a closure; log a route (RT...) instead.",
                    ["tools/route.py:2-19", "tools/conclude.py:153-169"])


def reply(a, path=TRACKER):
    doc = _load(path)
    t = _find(doc, a.tag)

    # ---- the hard refusals, before anything is read or written ------------------------
    if a.fills_slot is not None:
        _refuse(f"--fills-slot {a.fills_slot}: a reply can never fill an ahn slot. A slot is "
                f"FILLED only by a registered document naming the relationship for that "
                f"person.",
                ["record/CONFIDENCE_POLICY.md:58-61", "record/policy.json:184 (closures.FILLED)",
                 "tools/queue_ledger.py:162-180"])
    if a.closes_slot is not None:
        _refuse(f"--closes-slot {a.closes_slot}: a slot is CLOSED only by a logged negative "
                f"enumerating every unit of a record series, its verdict computed from reads "
                f"by at least 2 strong readers. A correspondent enumerates nothing.",
                ["record/policy.json:185 (closures.CLOSED)", "record/policy.json:163",
                 "tools/negative.py:2-6 and TEMPLATE lines 27-48"])
    if a.as_document or a.source_id:
        _refuse("--as-document/--source-id: a reply is not a registered document. A source "
                "needs an image on disk with route_id + captured, and conclude.py rejects a "
                "citation that is registered but absent.",
                ["record/policy.json:65 (required_source_fields)",
                 "tools/conclude.py:95-123", "tools/conclude.py:153-169"])
    if a.concludes or a.conclusion_id:
        _refuse("--concludes/--conclusion-id: testimony can never be one of the >= 2 "
                "registered documents a graded conclusion cites, and queue_ledger.py "
                "re-validates the conclusion at close time.",
                ["tools/conclude.py:63 (MIN_DOCS)", "tools/conclude.py:153-169",
                 "tools/queue_ledger.py:122-135"])
    if a.grade:
        _refuse(f"--grade {a.grade!r}: a reply carries no grade. Grades belong to facts in "
                f"record/, and a grade may be raised only by a new document.",
                ["record/CONFIDENCE_POLICY.md:12-23", "record/CONFIDENCE_POLICY.md:87"])
    if a.status and a.status.upper() in FORBIDDEN_STATUS:
        _refuse(f"--status {a.status.upper()}: that word belongs to the ahn ledger, not to a "
                f"letter. Letter statuses are: {', '.join(ALLOWED_STATUS)}.",
                ["tools/queue_ledger.py:54 (CLOSING_ACTIONS)", ".claude/PIN.md:17-21"])
    if a.status and a.status.upper() not in ALLOWED_STATUS:
        emit(f"REFUSED: unknown --status {a.status!r}; allowed: {', '.join(ALLOWED_STATUS)}")
        return EXIT_USAGE
    for field, vals in (("bounds", a.bounds), ("excludes", a.excludes), ("aims", a.aims),
                        ("note", [a.note] if a.note else [])):
        for v in (vals or []):
            _check_claim_text(field, v)
    for r in (a.route or []):
        if not re.fullmatch(r"RT\d{4}", r):
            emit(f"REFUSED: --route must be an RT id from tools/route.py, got {r!r}")
            return EXIT_USAGE

    # ---- the reply itself --------------------------------------------------------------
    received = _iso(a.at, "--at")
    if a.text_file:
        raw = Path(a.text_file).read_text(encoding="utf-8", errors="replace")
    elif a.text is not None:
        raw = a.text
    else:
        emit("REFUSED: a reply needs --text or --text-file (the words the person actually "
             "wrote). An empty reply records nothing.")
        return EXIT_USAGE
    if not raw.strip():
        emit("REFUSED: the reply text is empty.")
        return EXIT_USAGE
    verbatim, redactions = scrub(raw)
    ref, _ = scrub(a.message_ref or "")

    digest = hashlib.sha256(
        (a.tag + "|" + received + "|" + " ".join(verbatim.split())).encode("utf-8")
    ).hexdigest()
    reply_id = f"RPL-{a.tag}-{digest[:8]}"

    if any(r.get("reply_id") == reply_id for r in t["replies"]):
        existing = next(r for r in t["replies"] if r["reply_id"] == reply_id)
        for r in (a.route or []):
            if r not in existing["route_ids"]:
                existing["route_ids"].append(r)
        assert_privacy(doc, "REPLY_TRACKER.json")
        write_atomic(str(path), doc, indent=1)
        emit(f"already recorded: {reply_id} (idempotent, nothing duplicated"
             + (f"; routes now {existing['route_ids']}" if a.route else "") + ")")
        return EXIT_OK

    entry = {
        "reply_id": reply_id,
        "received_at": received,
        "logged_at": dt.datetime.now().isoformat(timespec="seconds"),
        "channel": a.channel,
        "message_ref": ref or None,
        "verbatim": verbatim,
        "verbatim_sha256": hashlib.sha256(verbatim.encode("utf-8")).hexdigest(),
        "verbatim_redacted": bool(redactions),
        "redactions": redactions,
        "register": REGISTER,
        "weight": ("LEAD ONLY - may aim a document hunt, exclude an alternative or bound a "
                   "depth. Fills nothing, closes nothing, concludes nothing, grades nothing."),
        "bounds": list(a.bounds or []),
        "excludes": list(a.excludes or []),
        "aims": list(a.aims or []),
        "note": a.note,
        "route_ids": list(a.route or []),
        "conflict_positions": [],
        "disposition": "PENDING_TRIAGE",
        "next_step": ("write the route with tools/route.py BEFORE opening anything, then "
                      "record the RT id here with --route"),
    }
    t["replies"].append(entry)
    t["status"] = (a.status.upper() if a.status else "REPLIED")
    if not t["date_replied"]:
        t["date_replied"] = received
        t["reply_verbatim"] = verbatim
    doc["generated"] = dt.datetime.now().isoformat(timespec="seconds")
    assert_privacy(doc, "REPLY_TRACKER.json")
    write_atomic(str(path), doc, indent=1)
    emit(f"recorded {reply_id} for {a.tag} ({len(verbatim)} chars"
         + (f", redactions: {redactions}" if redactions else ", no redactions needed") + ")")
    emit(f"  register : {REGISTER}")
    emit(f"  status   : {t['status']}   disposition: PENDING_TRIAGE")
    emit("  it may aim a hunt, exclude an alternative, bound a depth. It fills no slot.")
    emit("  next     : python tools/route.py --slot <open slot> --person <ahn> "
         "--question ... --record ... --holder ... --hypothesis --confirm-if ... --kill-if ...")
    return EXIT_OK


def sent(a, path=TRACKER):
    doc = _load(path)
    t = _find(doc, a.tag)
    at = _iso(a.at, "--at")
    if t["date_sent"] == at:
        emit(f"already recorded: {a.tag} sent {at} (idempotent)")
        return EXIT_OK
    if t["date_sent"] and not a.resend:
        emit(f"REFUSED: {a.tag} is already marked sent at {t['date_sent']}. Use --resend to "
             f"record a second send.")
        return EXIT_USAGE
    t.setdefault("send_history", []).append(at)
    t["date_sent"] = at
    if t["status"] == "DRAFTED_NOT_SENT":
        t["status"] = "SENT"
    doc["generated"] = dt.datetime.now().isoformat(timespec="seconds")
    assert_privacy(doc, "REPLY_TRACKER.json")
    write_atomic(str(path), doc, indent=1)
    emit(f"{a.tag}: marked SENT at {at}")
    return EXIT_OK


def check(as_json=False, path=TRACKER):
    doc = _load(path)
    if as_json:
        assert_privacy(doc, "REPLY_TRACKER.json")
        emit(json.dumps({"schema_version": doc["schema_version"],
                         "generated": doc["generated"],
                         "register": REGISTER,
                         "targets": [{k: t[k] for k in ("target_id", "tag", "line", "status",
                                                        "date_sent", "date_replied")}
                                     | {"replies": len(t["replies"]),
                                        "bears_on_conflict": t["bears_on"]["conflict_id"],
                                        "bears_on_slots": t["bears_on"]["open_ahn_slots"]}
                                     for t in doc["targets"]]}, ensure_ascii=False, indent=1))
        return EXIT_OK
    ts = doc["targets"]
    emit(f"REPLY TRACKER  schema {doc['schema_version']}  generated {doc['generated']}")
    emit(f"register: {REGISTER}")
    emit("a reply may AIM a hunt, EXCLUDE an alternative, BOUND a depth. It may not FILL, "
         "CLOSE, CONCLUDE or BLOCK a slot.")
    emit("")
    emit(f"{'id':<4}{'tag':<22}{'line':<8}{'bears on':<22}{'status':<18}"
         f"{'sent':<22}{'replied':<22}{'#':<3}")
    emit("-" * 121)
    for t in ts:
        b = t["bears_on"]
        bears = (b["conflict_id"] or "-") + " / slot " + ",".join(str(s) for s in b["open_ahn_slots"])
        emit(f"{t['target_id']:<4}{t['tag']:<22}{t['line']:<8}{bears:<22}{t['status']:<18}"
             f"{str(t['date_sent'] or '-'):<22}{str(t['date_replied'] or '-'):<22}"
             f"{len(t['replies']):<3}")
    emit("-" * 121)
    by = {}
    for t in ts:
        by[t["status"]] = by.get(t["status"], 0) + 1
    emit("totals: " + ", ".join(f"{k} {v}" for k, v in sorted(by.items()))
         + f" | replies logged {sum(len(t['replies']) for t in ts)}"
         + f" | slots moved by a reply 0 (structurally impossible)")
    mism = [t for t in ts if t["letter"].get("letter_vs_held_data")]
    if mism:
        emit("")
        emit("MEASURED MISMATCH between the approved letter and the held 19 Sep pull:")
        for t in mism:
            emit(f"  {t['tag']}: {t['letter']['letter_vs_held_data']}")
    pend = [r for t in ts for r in t["replies"] if r["disposition"] == "PENDING_TRIAGE"]
    if pend:
        emit("")
        emit(f"{len(pend)} reply/replies PENDING_TRIAGE - run the steps in "
             f"scratch/dna/REPLY_PROTOCOL.md")
    return EXIT_OK


# --------------------------------------------------------------------------------------
def selftest():
    """Every refusal is triggered deliberately, on a throwaway copy. Nothing real is touched."""
    import tempfile
    import shutil
    tmpdir = Path(tempfile.mkdtemp(prefix="reply_selftest_"))
    tmp = tmpdir / "REPLY_TRACKER.json"
    results = []

    class A:  # a filled-in namespace, mutated per case
        def __init__(self, **kw):
            self.tag = "RIC_R-M167"; self.at = "2026-09-23T18:02:00"
            self.text = "Our line is Currie, from Ayrshire, then Ontario."
            self.text_file = None; self.message_ref = None; self.channel = "email"
            self.bounds = []; self.excludes = []; self.aims = []; self.note = None
            self.route = []; self.status = None
            self.fills_slot = None; self.closes_slot = None; self.as_document = False
            self.source_id = None; self.concludes = False; self.conclusion_id = None
            self.grade = None
            for k, v in kw.items():
                setattr(self, k, v)

    def run(fn, *args, **kw):
        try:
            return fn(*args, **kw)
        except SystemExit as e:
            return e.code

    try:
        seed(tmp)
        results.append(("seed writes eight targets",
                        len(json.loads(tmp.read_text(encoding='utf-8'))["targets"]) == 8))
        results.append(("seed is idempotent", run(seed, tmp) == EXIT_OK))
        cases = [
            ("--fills-slot is a hard failure", A(fills_slot=511)),
            ("--closes-slot is a hard failure", A(closes_slot=511)),
            ("--as-document is a hard failure", A(as_document=True)),
            ("--conclusion-id is a hard failure", A(conclusion_id="GC001")),
            ("--grade is a hard failure", A(grade="PROBABLE")),
            ("--status FILLED is a hard failure", A(status="FILLED")),
            ("'confirms' in --bounds is a hard failure",
             A(bounds=["this confirms the Hunter line"])),
            ("'is the father of' in --bounds is a hard failure",
             A(bounds=["John Hunter is the father of ahn 64"])),
            ("an event id in --aims is a hard failure", A(aims=["supports E0312"])),
            ("a media path in --note is a hard failure", A(note="see media/382_x.jpg")),
        ]
        for label, a in cases:
            results.append((label, run(reply, a, tmp) == EXIT_REFUSED))
        # a legitimate reply, then the same one again
        ok = A(bounds=["the correspondent reports a paternal line under another surname; "
                       "that aims a surname search, nothing more"],
               aims=["Ayrshire parish registers, 1750-1850"])
        results.append(("a legitimate reply is recorded", run(reply, ok, tmp) == EXIT_OK))
        doc = json.loads(tmp.read_text(encoding="utf-8"))
        t = next(x for x in doc["targets"] if x["tag"] == "RIC_R-M167")
        results.append(("status became REPLIED", t["status"] == "REPLIED"))
        results.append(("one reply stored", len(t["replies"]) == 1))
        results.append(("re-running the same reply is idempotent",
                        run(reply, ok, tmp) == EXIT_OK))
        doc = json.loads(tmp.read_text(encoding="utf-8"))
        t = next(x for x in doc["targets"] if x["tag"] == "RIC_R-M167")
        results.append(("still one reply after re-run", len(t["replies"]) == 1))
        # privacy: an email and a kit inside the verbatim are redacted, not stored
        # The fixture is assembled at RUNTIME so this source file itself never contains a
        # literal address or kit-shaped token that a privacy grep would (rightly) flag.
        fake_addr = "someone" + "@" + "example" + ".com"
        fake_kit = "ZZ" + "0000000"
        leaky = A(tag="Cogar_H13a1a1a", at="2026-09-24T08:00:00",
                  text=f"Write me at {fake_addr} about kit {fake_kit} please.")
        results.append(("a reply carrying an email and a kit is accepted",
                        run(reply, leaky, tmp) == EXIT_OK))
        blob = tmp.read_text(encoding="utf-8")
        results.append(("no email survives in the file", not EMAIL_RE.search(blob)))
        results.append(("no kit survives in the file", not KIT_RE.search(blob)))
        results.append(("the redaction is counted, not silent", "REDACTED:email" in blob
                        and "REDACTED:kit" in blob))
        results.append(("unknown tag refused",
                        run(reply, A(tag="NOPE"), tmp) == EXIT_USAGE))
        results.append(("bad timestamp refused",
                        run(reply, A(at="last tuesday", tag="Roy_H13a1a1a"), tmp) == EXIT_USAGE))
        results.append(("empty text refused",
                        run(reply, A(text="   ", tag="Roy_H13a1a1a"), tmp) == EXIT_USAGE))
        results.append(("bad route id refused",
                        run(reply, A(route=["RT-nope"], tag="Roy_H13a1a1a"), tmp) == EXIT_USAGE))
        results.append(("sent is idempotent",
                        run(sent, A(tag="LE_R-M167", at="2026-09-21T09:00:00",
                                    resend=False), tmp) == EXIT_OK
                        and run(sent, A(tag="LE_R-M167", at="2026-09-21T09:00:00",
                                        resend=False), tmp) == EXIT_OK))
        results.append(("check runs clean", run(check, False, tmp) == EXIT_OK))
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)
    for name, okk in results:
        print(("PASS" if okk else "FAIL"), "|", name)
    fails = [n for n, c in results if not c]
    print("DNA REPLY LOG SELFTEST PASS" if not fails
          else f"DNA REPLY LOG SELFTEST: {len(fails)} FAILURE(S)")
    return 1 if fails else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="same as the check subcommand")
    sub = ap.add_subparsers(dest="cmd")

    sub.add_parser("seed", help="(re)build the eight entries; preserves replies")
    c = sub.add_parser("check", help="state of all eight")
    c.add_argument("--json", action="store_true")
    sub.add_parser("selftest", help="trigger every refusal deliberately")

    s = sub.add_parser("sent", help="record that a letter went out")
    s.add_argument("--tag", required=True)
    s.add_argument("--at", required=True, help="ISO timestamp")
    s.add_argument("--resend", action="store_true")

    r = sub.add_parser("reply", help="append a received reply")
    r.add_argument("--tag", required=True)
    r.add_argument("--at", required=True, help="ISO timestamp the reply was RECEIVED")
    r.add_argument("--text")
    r.add_argument("--text-file")
    r.add_argument("--message-ref", help="mailbox id so the unredacted original stays findable")
    r.add_argument("--channel", default="email")
    r.add_argument("--bounds", action="append", help="what it BOUNDS (repeatable)")
    r.add_argument("--excludes", action="append", help="what it EXCLUDES (repeatable)")
    r.add_argument("--aims", action="append", help="the document hunt it aims (repeatable)")
    r.add_argument("--note", help="reported speech only")
    r.add_argument("--route", action="append", help="RT id from tools/route.py (repeatable)")
    r.add_argument("--status", help="one of: " + ", ".join(ALLOWED_STATUS))
    # Present ONLY so the tool can refuse them by name, loudly, with the citation.
    r.add_argument("--fills-slot", type=int, help="REFUSED - a reply fills no slot")
    r.add_argument("--closes-slot", type=int, help="REFUSED - a reply closes no slot")
    r.add_argument("--as-document", action="store_true", help="REFUSED - not a document")
    r.add_argument("--source-id", help="REFUSED - not a registered source")
    r.add_argument("--concludes", action="store_true", help="REFUSED - not a GC document")
    r.add_argument("--conclusion-id", help="REFUSED - not a GC document")
    r.add_argument("--grade", help="REFUSED - a reply carries no grade")

    a = ap.parse_args()
    if a.check and not a.cmd:
        return check(False)
    if a.cmd == "seed":
        return seed()
    if a.cmd == "check":
        return check(a.json)
    if a.cmd == "selftest":
        return selftest()
    if a.cmd == "sent":
        return sent(a)
    if a.cmd == "reply":
        return reply(a)
    ap.print_help()
    return EXIT_USAGE


if __name__ == "__main__":
    sys.exit(main())
