#!/usr/bin/env python
"""VOID step 1's control c2 (ctrl_20260913_194702_03, expect 'parocho') on the
14 Sep eye pass, and record why, with the measurements attached.

This is the eye pass doing its standing job (22.11a: eye every card, trust no
machine grade; 22.14(4) precedent: cards graded CLEAN by a staging note were
rejected by eye).  It is NOT a gate change -- certify.py's own refusal text
tells you to void a bad card and cut a new one.  The three prior VOIDs stay in
runs.json as evidence; no reader is re-rolled.

Effect: step 1's attaching-control count drops to 1, so certify.py ask REFUSES
and names the blocker instead of silently burning two reader votes on a fourth
identical halt.
"""
import json

STEPS = "scratch/prep_de/certify_steps.json"
CARD = "ctrl_20260913_194702_03"

d = json.load(open(STEPS, encoding="utf-8"))
s = d["1"]
before = [c["card"] for c in s["controls"]]
s["controls"] = [c for c in s["controls"] if c["card"] != CARD]
after = [c["card"] for c in s["controls"]]

s.setdefault("voided_controls", []).append({
    "card": CARD,
    "expect_was": "parocho",
    "voided_at": "2026-09-14T17:05:00",
    "voided_by": "orchestrator eye pass, 14 Sep",
    "verdict": "NOT A VALID CONTROL -- the word is not identifiable from its "
               "own ink, so the card cannot calibrate anything.",
    "measurements": [
        "Re-cut with the token's FULL own-ink extent plus 46 px clamped "
        "headroom -- 129 px tall against the 66 px staged (scratch/prep_de/"
        "_tokcand_14sep_00.jpg). The token is unchanged: a minim run with one "
        "terminal loop. Re-cutting cannot rescue it, so 22.14(1)'s 'not a card "
        "defect' is CONFIRMED by a second, independent method.",
        "Contamination is not the problem either: 0.00% foreign ink at the "
        "token's own columns; the only intruder anywhere near it is a 4 px "
        "sliver of the '1776' marginal annotation (PAGE XML: that annotation "
        "is x620-740 y210-281, the card x736-937 y163-228).",
        "The word has almost no ascender/descender content in this hand. My "
        "own eye can name it 'parocho' ONLY because the PAGE XML line reads "
        "'Sub eodem parocho'. Remove the transcript and the strokes do not "
        "determine the word -- which is precisely the condition a control card "
        "is read under.",
        "Therefore cowork-opus's repeated refusal ('I cannot resolve this to a "
        "word') is CORRECT and is what the blind prompt orders. cowork-fable "
        "passes it at MEDIUM confidence. 22.14(1)(b) holds exactly: a control "
        "one family systematically declines is not a calibration, it is a coin "
        "flip on reader identity.",
    ],
    "replacement_supply": "NONE AVAILABLE ON THIS FRAME. Three independent "
        "scans (scratch/prep_de/token_controls_14sep.py, "
        "token_controls_14sep_pass2.py, glyph_controls_14sep.py) over 282 "
        "tokens outside the target band agree: exactly one word on "
        "216_folio97_1777 is crisply legible in isolation -- 'Ibidem', in "
        "three instances, one of which is already c1. Everything else is a "
        "minim run, a fragment, a multi-token strip, or a multi-line merge.",
    "do_not": "Do NOT stage a second instance of 'Ibidem' as c2. It would "
        "attach and the tool would accept it, but step 1's questions are about "
        "NAMES (the father's surname, the mother's name as written), and a "
        "calibration that only proves a reader can read the most formulaic "
        "word in a Latin baptismal register tests the wrong skill. That is "
        "calibration theatre, and it weakens the gate in the same act that "
        "passes it.",
})

json.dump(d, open(STEPS, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"step 1 controls: {before} -> {after}")
print("step 1 is now BLOCKED ON CONTROL SUPPLY, and the tool will say so.")
