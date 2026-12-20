#!/usr/bin/env python3
"""Add 18 Sep's three findings to C067, and do not let any of them overstate.

C067 asks whether the woman in the 1880 Rush County household and the woman in
the 1900 Madison County household are both ahn 49, and it lists five hypotheses.
Today produced three things that bear on it and NOT ONE of them settles it.
They are added because a conflict that does not accumulate its evidence is a
conflict nobody can close.
"""
import json
import sys

sys.path.insert(0, "tools")
from atomic_json import write_atomic  # noqa: E402

ADDED = {
    "date": "2026-09-18",
    "event": "E0343",
    "source": "media/382_1917_death_certificate_Randolph_Co_Nettle_Creek_Twp_reg104.jpg",
    "what": (
        "THREE FINDINGS, none of which closes this. "
        "(1) HER OWN DEATH CERTIFICATE NAMES A BIRTHPLACE AND THE RECORD DID NOT "
        "KNOW IT. The BIRTHPLACE OF DECEASED line reads 'Madison Co' - both "
        "required reader families, blind, independently, agreeing (reading "
        "E0343-birthplace). It was found because the blind verifier of E0343 "
        "caught its decoy and then reported that the record's own transcription "
        "of this sheet showed that field as BLANK. It is not blank, and the "
        "transcription is corrected. "
        "(2) HER BIRTH YEAR IS REGISTERED AS 1851 (E0343, PROBABLE), and 1850 and "
        "1852 are now excluded. That became possible only on 18 Sep, because an "
        "age is not a date until you know the day it was counted back from, and "
        "E0340 put 3 June 1917 on the record. "
        "(3) THE CLAIM THAT ahn 48's OWN MOTHER SITS IN THE 1900 HOUSEHOLD IS "
        "WITHDRAWN. Both families read the five relationship cells of that "
        "household blind and NEITHER READ 'MOTHER' ANYWHERE; the 'P. Knotts' of "
        "the card narrative is a given name, PEARL, read as such by both "
        "families on the row one of them reads 'Daughter[?]'."),
    "why_not_closed": (
        "THE BIRTHPLACE HELPS THE MADISON COUNTY SIDE AND MUST NOT BE PUSHED "
        "FURTHER THAN THAT. The 1900 household this conflict disputes is in "
        "Monroe Township, MADISON COUNTY, INDIANA, and her own certificate now "
        "says she was born in a Madison County. THE DOCUMENT NAMES NO STATE. "
        "Madison County exists in Indiana, Kentucky, Ohio, Illinois, New York and "
        "elsewhere, and the reason Indiana looks obvious is the very page under "
        "dispute - so reading the state off that page and then offering it back "
        "as corroboration would be a circle. What it is NOT circular about is "
        "worth stating: the identification of the 1917 decedent as ahn 49 (ID014) "
        "rests on media/381 and E0327, NOT on media/351, so this birthplace is "
        "independent of the disputed sheet. "
        "AND IT DOES NOT TOUCH THE HARD CONTRADICTION. The 1900 sheet's April "
        "1842 against a birth in 1851 is a ten-year gap and a birthplace decides "
        "nothing about it. A THIRD INDEPENDENT READ FAILED ON THAT VERY CELL "
        "TODAY: both families read the personal-description columns of the "
        "household blind at 5x on a differently framed band and returned the "
        "wife's birth month and year as '18??' and '1---' (reading "
        "E0165-hh160-personal). That is three independent attempts defeated by "
        "the same scan. The open route is unchanged and now much better "
        "evidenced: A NATIVE RE-CAPTURE OF media/351 FROM THE HOLDER, exactly as "
        "media/384 was re-captured from media/321. "
        "WHAT FINDING (3) CHANGES FOR THE HYPOTHESIS LIST: nothing is added and "
        "one thing is removed. No hypothesis here ever rested on a mother in the "
        "household; but the withdrawn sentence WAS a named claim about slot 97, "
        "and a session hunting a cheap closure would have found a woman of the "
        "right surname in the right household with the relationship apparently "
        "stated. It is off the board."),
    "corrects": (
        "record/sources.json's transcription of the 1917 certificate, which "
        "showed BIRTHPLACE OF DECEASED and DATE OF DEATH as blank when both are "
        "written; and E0165's quote and note, which placed ahn 48's mother in "
        "the 1900 household on the strength of a card narrative that its own "
        "read_by field says was never read from an image."),
}


def main():
    path = "record/conflicts.json"
    doc = json.load(open(path, encoding="utf-8"))
    cs = doc["conflicts"] if isinstance(doc, dict) and "conflicts" in doc else doc
    for c in cs:
        if c.get("conflict_id") != "C067":
            continue
        ev = c.setdefault("evidence_added", [])
        if any(e.get("date") == "2026-09-18" for e in ev):
            print("C067 already carries an 18 Sep entry"); return
        ev.append(ADDED)
        img = ADDED["source"]
        if img not in c.get("evidence", []):
            c.setdefault("evidence", []).append(img)
        c["resolution"] = c["resolution"] + (
            " *** 18 Sep 2026: the birth YEAR is now REGISTERED as 1851 (E0343, "
            "PROBABLE) and 1850 and 1852 are excluded, which the age alone could "
            "never do before a date of death existed. Her certificate also names "
            "a BIRTHPLACE the record did not know it carried - 'Madison Co', no "
            "state - which points at the disputed county without naming its "
            "state and is independent of the disputed page. STILL OPEN, and the "
            "reason is unchanged: this is an IDENTITY question with five named "
            "hypotheses, the ten-year gap on the 1900 sheet is untouched, and a "
            "third independent blind read was defeated by that scan today. The "
            "route that would actually move it is a native re-capture of "
            "media/351.")
        write_atomic(path, doc)
        print("C067 updated")
        return
    print("C067 not found")


if __name__ == "__main__":
    main()
