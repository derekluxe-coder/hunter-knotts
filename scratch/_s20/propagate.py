"""Two propagations the record needs, both found by a completeness critic.

(1) THE SOUTH CAROLINA LEAD IS REFUTED AND FOUR PLACES STILL SAY IT IS OPEN.
    The 18 Sep withdrawal on E0332-parents ended with an owed task - "read
    those two boxes blind a third time" - and that wording was copied into
    four files. The read has now been done. Leaving "OWED" standing in four
    places would send the next session to repeat a job that is finished, and
    leaving "ONE WITNESS EACH WAY" standing would misdescribe the evidence.
    Each place gets the OUTCOME appended. Nothing is deleted.

(2) TODAY'S NATIVE-RESOLUTION READ CORROBORATES TWO EXISTING EVENTS AND
    NOBODY LINKED IT. E0253 (ahn 42 born England) and E0254 (ahn 43 born New
    York) both rest on media/321 - a 1.09 MP viewer screenshot read by the
    orchestrator, never by the two required families. Today both families read
    the same two fields blind on media/384, the 7.53 MP native re-capture of
    THE SAME CERTIFICATE, and agree.py returned 'england' and 'n y' as agreed
    VALUES. That is a better reading of the same document - NOT a second
    document - and it is recorded as exactly that.
"""
import json
import sys

sys.path.insert(0, "tools")
from atomic_json import write_atomic  # noqa: E402

IMG384 = "media/384_1922_death_certificate_Madison_Co_Monroe_Twp_no35934_native.jpg"

OUTCOME = (
    " *** THE OWED THIRD READ WAS DONE, 18 Sep 2026, AND THE SOUTH CAROLINA "
    "HYPOTHESIS IS REFUTED. Both required families read the two birthplace boxes "
    "blind at scale 4 on a tight band (reading E0332-parent-birthplaces, targets "
    "in1917-cert104-parent-birthplaces). WHAT REFUTES IT IS THE SECOND WORD: "
    "cowork-opus reads it 'k[?] n[?] o[?] w', four letters ending in an unhedged "
    "w; cowork-fable resolves it 'Know'. 'Carolina' is eight letters and ends in "
    "a. No reader read a place name in either box, so the phrase cannot be South "
    "Carolina and NEITHER BOX NAMES A PLACE. "
    "WHAT IS STILL NOT SETTLED, stated so this is not read as more than it is: "
    "WORD 1 REMAINS UNRESOLVED. At scale 4 cowork-opus offers the SAME "
    "alternatives it offered at scale 2 - the capital D-or-S and the third letter "
    "n-or-u, which is the very letter separating 'Dont' from 'Sout'. It has NOT "
    "withdrawn 'Sout'. The magnification settled word 2, not word 1. "
    "CONSEQUENCE: slots 196 and 197 gain nothing from this certificate and the "
    "lead is closed. The live route to either parent's origin is the one already "
    "recorded here - the 1860 Jackson Township, Rush County Sherry household, "
    "still never captured.")

CORROB = (
    " *** CORROBORATED AT NATIVE RESOLUTION BY BOTH REQUIRED READER FAMILIES, "
    "18 Sep 2026, AND THE DISTINCTION MATTERS. This event rested on media/321, a "
    "1115x981 (1.09 MP) viewer screenshot read by the orchestrator and never by "
    "the two required families. media/384 is the SAME CERTIFICATE re-captured at "
    "2935x2567 (7.53 MP, 6.9x the pixels), and on 18 Sep cowork-opus "
    "(r0498_20260918_012839) and cowork-fable (r0498_20260918_012841) read its "
    "parents block blind. tools/agree.py returns the birthplace values as agreed "
    "between the families, unhedged by either (reading IN384-parents). "
    "THIS IS A BETTER READING OF THE SAME DOCUMENT, NOT A SECOND DOCUMENT. It "
    "removes the risk that the birthplace was misread off a low-resolution "
    "screenshot; it does NOT add an independent witness, and it does not change "
    "who the informant was. The grade therefore stays PROBABLE for the reason it "
    "always had: the statement is a grandson's, about a grandparent, in 1922. "
    "THE PARENT NAMES ARE STILL UNRESOLVED at 7.53 MP - both families hedge "
    "them - so the quoted name in this event remains as unsettled as before.")


def append_to(obj, key, text):
    obj[key] = (obj.get(key) or "") + text


# ---- (1) events.json: E0332 basis; and (2) E0253 / E0254 corroboration ----
path = "record/events.json"
events = json.loads(open(path, encoding="utf-8").read())
touched = []
for e in events:
    eid = e.get("event_id")
    if eid == "E0332":
        append_to(e, "basis", OUTCOME)
        touched.append("E0332.basis")
    elif eid in ("E0253", "E0254"):
        append_to(e, "basis", CORROB)
        if IMG384 not in e.get("source_ids", []):
            e.setdefault("source_ids", []).append(IMG384)
        e.setdefault("reading_ids", [])
        if "IN384-parents" not in e["reading_ids"]:
            e["reading_ids"].append("IN384-parents")
        touched.append(eid)
    elif eid == "E0340":
        append_to(e, "note", (
            " *** ADDED 18 Sep 2026 after an adversarial re-read of both "
            "transcripts. TWO VALUES IN THIS QUOTE ARE HEDGED BY THE READERS AND "
            "THE QUOTE DOES NOT SHOW IT. The physician's SIGNATURE: cowork-opus "
            "wrote 'F. E. Keith [?]' and added that the 'ei' could be 'ie'; "
            "cowork-fable wrote '[F/L?] E Keith'. The two families hedge "
            "DIFFERENT parts of the name, so neither the initial nor the surname "
            "has two resolving witnesses. The ADDRESS: cowork-opus wrote 'Modoc "
            "[?]' and offered 'Modoe'; cowork-fable wrote 'Modoc' unhedged. The "
            "quote stands as written because a blind verifier (RV024, decoy "
            "caught) read both from the ink and AGREED - but a review is not a "
            "reading and does not vote, so these two values rest on one blind "
            "family plus one reviewer. NOTHING ON THE CHART DEPENDS ON EITHER: "
            "the load-bearing value of this event is the DATE, which both "
            "families resolved with no hedge at all. See reading "
            "E0332-physician, where every hedge is recorded verbatim."))
        touched.append("E0340.note")
    elif eid == "E0341":
        append_to(e, "note", (
            " *** SHARPENED 18 Sep 2026 after an adversarial re-read. The hedge "
            "on the day is not a formality and the alternative has a name: BOTH "
            "families read 5 AND BOTH NAMED 6 as the reading they could not "
            "exclude. cowork-opus: 'it is 5, though 6 cannot be fully excluded - "
            "call it 5[?]'. cowork-fable: 'most likely 5. A 6 is possible but "
            "less consistent with the stroke.' WHY 5 IS CARRIED: a blind "
            "verifier (RV024, decoy caught) compared the glyph with the two 6s "
            "elsewhere on the same page - in '66 years' and '16 days' - and found "
            "they are continuous strokes closing into a bottom loop while this "
            "glyph is not. That argument is checkable, and it is the eye the "
            "hedged-agreement rule asks for. A REVIEW IS NOT A VOTE, so 6 June is "
            "not excluded. AND THE DEATH DATE CANNOT DECIDE IT: a burial three "
            "days after death is as ordinary as one two days after, so the "
            "consistency noted above supports neither 5 nor 6 over the other and "
            "must not be offered as if it did."))
        touched.append("E0341.note")
write_atomic(path, events, indent=1)
print("events.json: %s" % ", ".join(touched))

# ---- (1) readings.json: E0332-parents ----
path = "record/readings.json"
data = json.loads(open(path, encoding="utf-8").read())
rows = data["readings"] if isinstance(data, dict) else data
for r in rows:
    if r.get("reading_id") == "E0332-parents":
        append_to(r, "note", OUTCOME)
        ex = r.get("exhausted")
        if isinstance(ex, dict) and "same_hand_search" in ex:
            ex["same_hand_search"] += OUTCOME
        print("readings.json: E0332-parents.note (+ exhausted.same_hand_search)")
write_atomic(path, data, indent=1)

# ---- (1) sources.json: media/382 caption ----
path = "record/sources.json"
sources = json.loads(open(path, encoding="utf-8").read())
rows = sources["sources"] if isinstance(sources, dict) else sources
for s in rows:
    if str(s.get("id", "")).startswith("media/382"):
        append_to(s, "caption", OUTCOME)
        print("sources.json: media/382 caption")
write_atomic(path, sources, indent=1)

# ---- (1) persons.json: ahn 98 ----
path = "record/persons.json"
persons = json.loads(open(path, encoding="utf-8").read())
rows = persons["persons"] if isinstance(persons, dict) else persons
for p in rows:
    if p.get("ahn") == 98:
        for key in ("notes", "note", "research_note"):
            if isinstance(p.get(key), str):
                append_to(p, key, OUTCOME)
                print("persons.json: ahn 98 %s" % key)
                break
        else:
            p["notes"] = OUTCOME.strip()
            print("persons.json: ahn 98 notes (created)")
write_atomic(path, persons, indent=1)

print("\ndone")
