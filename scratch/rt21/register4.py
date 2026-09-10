# -*- coding: utf-8 -*-
"""Part 4 - the chart correction at ahn 56 and ahn 57, and the conflicts that record it.

WHAT WAS WRONG.  The chart carried ahn 56 CHARLES KILGORE (1848-?) and ahn 57 MARY J.
LEER (1851-?), both sourced to nothing but the Slevin index of the Tipton County
marriage of 9 Sept 1889 (images 140/141).  That index reads, in both directions,
"LEER, Charles M. x KILGORE, Mary J.".  The record had been calling this a transposition
and L010 closed it on 7 Sep 2026 on Derek's word that the direct line is KILGORE.

WHAT IS RIGHT.  Derek's word was right and is confirmed - the line is Kilgore.  The
inference drawn from it was not.  The 1900 census (image 377) has Charles M. Leer and
Mary J. Leer married ten years, with her two KILGORE sons living as his STEP-SONS.  So
the index was never transposed: Mary J. was a Kilgore widow who married Charles M. LEER,
Charles Leer is her second husband and nobody's ancestor, and Elmer's own father is the
Kilgore his death certificate names.

THE SURGERY.
  * the person at ahn 56 is renamed CHARLES M. LEER and taken OFF the chart (ahn []).
    He is kept, not deleted: he is a real, documented man - the second husband - and his
    two events would otherwise lose their subject.  His P-id is NOT reused.
  * a NEW person is minted for ahn 56: [G/H]ILBERT KILGORE, born Indiana, named as
    Elmer's father on Elmer's own death certificate.
  * ahn 57 keeps her person and her id - she is the same woman throughout - and is
    renamed MARY J. MISER, her maiden name from her son's certificate.
  * ahn 28's father_id is repointed to the new person.
  * E0130, the 1889 marriage as it sat on ahn 56, is WITHDRAWN: the marriage is real but
    it is ahn 57's SECOND marriage, to a man who is not ahn 56, and E0155 already carries
    it on her.  Following the E0208 precedent it keeps its id, loses its person_ahn, and
    carries withdrawn_reasoning.
"""
import datetime as dt
import json
import os

WS = r"C:\Users\derek\hunter-knotts"
REC = os.path.join(WS, "record")
M376 = ("media/376_1937_Indiana_death_certificate_16925_Elmer_La_Fayette_Kilgore_"
        "Alexandria_Madison.jpg")
M377 = ("media/377_1900_census_Pipe_Creek_Madison_IN_ED106_sheet13_Leer_household_"
        "Kilgore_stepsons.jpg")
M140 = "media/140_Slevin_Tipton_p185_Kilgore_Leer_1889.jpg"
M141 = "media/141_Slevin_Tipton_p517_Leer_Kilgore_1889.jpg"

NEW56_ID = "I5B1C0A7E44"      # not previously used in persons.json (asserted below)
OLD56_ID = "IC4FC5B71FC"      # the person the chart called "Charles Kilgore"
AHN57_ID = "IB588365249"
AHN28_ID = "ID0D3F4E498"


def jload(n):
    return json.load(open(os.path.join(REC, n), encoding="utf-8"))


def jsave(n, d):
    json.dump(d, open(os.path.join(REC, n), "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)


def main():
    persons = jload("persons.json")
    byid = {p["id"]: p for p in persons if p.get("id")}
    assert NEW56_ID not in byid, "id collision"
    old56 = byid[OLD56_ID]
    p57 = byid[AHN57_ID]
    p28 = byid[AHN28_ID]
    assert old56.get("ahn") == [56], old56.get("ahn")
    assert p28.get("father_id") == OLD56_ID

    # --- 1. the man the chart mistook for an ancestor -------------------------
    old56["name"] = "Charles M. Leer"
    old56["ahn"] = []
    old56["life_string"] = "b. Oct 1848 Indiana"
    old56["confidence"] = "CONFIRMED"
    old56.setdefault("source_ids", [])
    for s in (M140, M141, M377):
        if s not in old56["source_ids"]:
            old56["source_ids"].append(s)
    old56.setdefault("notes", []).insert(0, (
        "NOT AN ANCESTOR, and taken off the chart 10 Sep 2026. This person stood at ahn 56 "
        "as 'Charles Kilgore' on the strength of one index entry that the record had been "
        "reading as a transposition. It is not a transposition: the 1900 census of Pipe "
        "Creek Township (image 377) has CHARLES M. LEER, head, born Oct 1848 Indiana, "
        "married ten years to MARY J., with her two KILGORE sons in the house as his "
        "STEP-SONS. He is Mary J.'s SECOND HUSBAND, married to her 9 Sept 1889 in Tipton "
        "County (images 140/141), and Elmer Kilgore's step-father, not his father. His id "
        "is kept with him and is not reused for the man who now stands at ahn 56."))

    # --- 2. the man who actually stands there --------------------------------
    persons.append({
        "id": NEW56_ID, "ahn": [56], "name": "[G/H]ilbert Kilgore",
        "living": False, "life_string": "b. Indiana", "life_parsed": None,
        "father_id": None, "mother_id": None, "confidence": "CONFIRMED",
        "source_ids": [M376],
        "kin_raw": None, "page": None,
        "notes": [(
            "FILLED 10 Sep 2026 from his son's own death certificate (image 376), which "
            "names him as the father and gives his birthplace as Indiana. THE GIVEN NAME IS "
            "DISPUTED ON THE CAPITAL and is carried bracketed: cowork-opus read Gilbert and "
            "named that capital its own least secure letter, cowork-fable read Hilbert from "
            "a two-staff capital with a below-baseline hook, and both read the body "
            "'-ilbert' identically. Ancestry's index of the certificate gives GILBERT. See "
            "C063 for the route that settles it. He has no record of his own yet; he was "
            "dead or gone by 1889, when his widow remarried."),
        ]})

    p28["father_id"] = NEW56_ID
    p28.setdefault("notes", []).insert(0, (
        "PARENTS REPLACED 10 Sep 2026 on his own death certificate (image 376) and the 1900 "
        "census (image 377): the chart's 'Charles Kilgore' was Charles M. Leer, his "
        "STEP-FATHER. See C064."))

    # --- 3. his mother, the same woman throughout ----------------------------
    p57["name"] = "Mary J. Miser"
    p57["life_string"] = "b. Aug 1851 Indiana"
    p57["confidence"] = "CONFIRMED"
    for s in (M376, M377):
        if s not in p57.setdefault("source_ids", []):
            p57["source_ids"].append(s)
    p57.setdefault("notes", []).insert(0, (
        "RENAMED 10 Sep 2026. The chart carried her as 'Mary J. Leer' - LEER being her "
        "SECOND husband's surname, which the old cards took for her own. Her maiden name is "
        "MISER, read blind by both strong readers on her son Elmer's death certificate "
        "(image 376) in exact agreement. Her sequence: born Aug 1851 Indiana (1900 census, "
        "image 377); married a KILGORE and bore Joseph (1878) and Elmer (Nov 1882); widowed "
        "or separated by 1889; married CHARLES M. LEER 9 Sept 1889 in Tipton County (images "
        "140/141, entered as KILGORE, Mary J. - which is exactly right and was never a "
        "transposition); in 1900 keeping house at 2316 East South Street, Elwood City, with "
        "four children born and her two Kilgore boys at home."))
    jsave("persons.json", persons)
    print("persons.json: ahn 56 replaced, ahn 57 renamed, ahn 28 repointed")

    # --- 4. idmap: a new P-id, the old one not reused -------------------------
    idmap = jload("idmap.json")
    old_p = idmap["by_ahn"]["56"]
    newp = "P%04d" % idmap["next"]
    idmap["next"] += 1
    idmap["by_ahn"]["56"] = newp
    idmap["by_label"]["[g/h]ilbert kilgore"] = newp
    jsave("idmap.json", idmap)
    print("idmap: ahn 56 %s -> %s (%s stays with Charles M. Leer, not reused)"
          % (old_p, newp, old_p))

    # --- 5. E0130 withdrawn ---------------------------------------------------
    ev = jload("events.json")
    for e in ev:
        if e.get("event_id") == "E0130":
            e["person_ahn"] = None
            e["person_name"] = ("Charles M. Leer (formerly carried as 'Charles Kilgore' at "
                                "ahn 56 - see C064)")
            e["spouse_ahn"] = 57
            e["spouse_name"] = "Mary J. Miser"
            e["confidence"] = "UNVERIFIED"
            e["subject_is_not_a_person"] = True
            e["subject_note"] = ("WITHDRAWN claim about ahn 56; carries no person subject so "
                                 "that build.py mints no chart record for it.")
            e["withdrawn_reasoning"] = (
                "WITHDRAWN 10 Sep 2026. This event put the 1889 Tipton marriage on ahn 56 as "
                "a marriage of ahn 56 to ahn 57. The marriage is real and its index reading "
                "was always correct; what was wrong was who ahn 56 is. The 1900 census "
                "(image 377) shows Charles M. Leer and Mary J. married ten years with her "
                "two KILGORE sons as his STEP-SONS, so this is her SECOND marriage, to a man "
                "who is not Elmer Kilgore's father and is not on the chart. E0155 already "
                "carries the same marriage on ahn 57, where it belongs. Nothing about the "
                "index reading is withdrawn - only the identification.")
            e.setdefault("note", "")
            e["note"] = ("WITHDRAWN 10 Sep 2026 - see withdrawn_reasoning. Original note "
                         "kept below. || " + str(e.get("note") or ""))
        if e.get("event_id") == "E0155":
            e["person_name"] = "Mary J. Miser"
            e["spouse_name"] = "Charles M. Leer"
            e["note"] = ("CONFIRMED AND EXPLAINED 10 Sep 2026: this is her SECOND marriage. "
                         "The index is not transposed - she was a Kilgore widow marrying a "
                         "Leer, which the 1900 census (image 377) shows outright. Original "
                         "note kept below. || " + str(e.get("note") or ""))
    jsave("events.json", ev)
    print("events.json: E0130 withdrawn and detached; E0155 explained")

    # --- 6. conflicts ---------------------------------------------------------
    cf = jload("conflicts.json")
    have = {c.get("conflict_id") for c in cf}
    assert "C063" not in have and "C064" not in have
    cf.append({
        "conflict_id": "C063", "status": "OPEN", "severity": "medium",
        "subject_ahn": 56, "subject_name": "[G/H]ilbert Kilgore",
        "question": ("Is the given name of Elmer Kilgore's father GILBERT or HILBERT? Two "
                     "blind readers of his son's death certificate split on the capital."),
        "positions": [
            {"claim": "Gilbert", "type": "blind reading + the collection's index",
             "support": ("cowork-opus, controls passed: 'Gilbert Kilgore', reading the "
                         "capital as a Palmer G whose top arc closes and turns down, and "
                         "naming that letter its own least secure. Ancestry's index of this "
                         "certificate also gives Gilbert.")},
            {"claim": "Hilbert", "type": "blind reading",
             "support": ("cowork-fable, controls passed: 'Hilbert Kilgore', reading a "
                         "two-staff capital - a staff with a below-baseline leftward hook "
                         "plus a loop-topped second staff - and distinguishing it from the "
                         "same hand's F (no bars) and W (rounded, unlooped).")}],
        "evidence": [M376],
        "resolves_if": ("An exemplar of this clerk's capital G and capital H, or the man's "
                        "own record: the 1880 census of Tipton County for a Kilgore household "
                        "with a wife Mary and a son Joseph aged about 2, and the Kilgore x "
                        "Miser marriage in Tipton or Howard County about 1875-78. Either "
                        "names him in another clerk's hand."),
        "note": ("Both readers read the BODY of the name identically ('-ilbert') and the "
                 "surname identically. Nothing on the chart turns on which capital it is - "
                 "the man, his county and his son are the same either way - but the card "
                 "carries the bracket rather than adopt a form from ink neither reader would "
                 "commit to."),
        "opened": "2026-09-10"})
    cf.append({
        "conflict_id": "C064", "status": "SETTLED", "severity": "critical",
        "subject_ahn": 57, "subject_name": "Mary J. Miser",
        "question": ("Was the Slevin Tipton index of 9 Sept 1889 transposed, so that the "
                     "chart's 'Charles Kilgore x Mary J. Leer' is right - or was the index "
                     "right, and the chart wrong about who these two people are?"),
        "positions": [
            {"claim": "the index was transposed; ahn 56 is Charles Kilgore",
             "type": "the chart as it stood, and L010's resolution of 7 Sep 2026",
             "support": ("Derek, as the living family informant, confirmed on 7 Sep 2026 "
                         "that the direct line is KILGORE - Carolyn Sue Kilgore, Fred "
                         "Kilgore, Elmer Kilgore. L010 took that to mean the chart's pairing "
                         "stood and the index had swapped the surnames.")},
            {"claim": "the index is correct; the chart had the wrong man at ahn 56",
             "type": "a federal census that states the relationship",
             "support": ("1900 census, Pipe Creek Township, Madison County, dwelling 80, "
                         "family 311 (image 377): LEER, CHARLES M., head, married TEN YEARS; "
                         "Mary J., wife, four children born; and KILGORE, JOSEPH and ELMER "
                         "entered as STEP-SONS of the head. Read blind by cowork-opus and "
                         "cowork-fable, controls passed, agreed. Ten years before June 1900 "
                         "is the 9 Sept 1889 marriage exactly.")}],
        "evidence": [M377, M376, M140, M141],
        "resolves_if": "Settled - see the resolution.",
        "resolution": ("THE INDEX WAS ALWAYS RIGHT; THE CHART HAD THE WRONG MAN. Mary J. was "
                       "a KILGORE WIDOW who married CHARLES M. LEER on 9 Sept 1889 in Tipton "
                       "County. Her Kilgore sons Joseph (b. June 1878) and Elmer (b. Nov "
                       "1882) appear in Leer's 1900 household as his STEP-SONS, which the "
                       "schedule states for each of them personally. So Charles Leer is her "
                       "second husband and nobody's ancestor; ahn 56 is instead the Kilgore "
                       "named on Elmer's own death certificate, [G/H]ilbert Kilgore of "
                       "Indiana (image 376); and ahn 57 keeps her person but takes her real "
                       "maiden name, MISER, from the same certificate. DEREK'S WORD OF 7 SEP "
                       "IS CONFIRMED, NOT OVERTURNED: the line is Kilgore. What fails is the "
                       "inference L010 drew from it. This also removes the impossibility "
                       "sections 12 and 14 kept handing forward - a couple married in 1889 "
                       "being the parents of a boy born in 1882 - because they were never "
                       "his parents. E0130 is withdrawn and detached; E0155 stays on ahn 57 "
                       "as her second marriage."),
        "note": ("This is the decision NEXT_SESSION sections 12, 14 and 18 were holding for "
                 "Derek. It was made by evidence instead, which is what section 18 said the "
                 "certificate would do."),
        "opened": "2026-09-10", "closed": "2026-09-10"})
    for c in cf:
        if c.get("conflict_id") == "L010":
            c["status"] = "REOPENED AND RE-RESOLVED 10 Sep 2026 - see C064"
            c["resolution"] = (str(c.get("resolution") or "") +
                " || CORRECTED 10 Sep 2026 (C064): the surname finding stands - the direct "
                "line IS Kilgore - but the inference that the index therefore transposed the "
                "two surnames is WITHDRAWN. The 1900 census shows Mary J. was a Kilgore "
                "widow who married Charles M. LEER, whose step-sons her Kilgore boys are. "
                "ahn 56 is not Charles Kilgore; he is [G/H]ilbert Kilgore, named on Elmer's "
                "own death certificate.")
    jsave("conflicts.json", cf)
    print("conflicts.json: +C063 (open), +C064 (settled); L010 re-resolved")


if __name__ == "__main__":
    main()
