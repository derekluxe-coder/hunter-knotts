# -*- coding: utf-8 -*-
"""Folds in RV003 (verifier, opus) and RV004 (second opinion, fable) on batch N4.
Both reviewers caught their decoys. Every finding below is a correction to what THIS
session wrote; none of it is smoothed."""
import json, os
WS = r"C:\Users\derek\hunter-knotts"
REC = os.path.join(WS, "record")
M361 = "media/361_1910_census_Alexandria_Ward3_Madison_IN_ED0114_sheet9A_Kilgore_household.jpg"

ev = json.load(open(os.path.join(REC, "events.json"), encoding="utf-8"))
by = {e["event_id"]: e for e in ev}

# --- RV004 finding 3 / RV003 finding 2: the youngest child's line was over-read by the
# orchestrator. Two reviewers, two different results, neither of them '3/12'.
e = by["E0310"]
e["quote"] = e["quote"].replace("Ahwanah - Daughter - F W 3/12 S",
                                "Ah[?]nah - Daughter - F W [6?]/12 S")
e["basis"] += (" CORRECTED after review: the youngest child's line was written up by the orchestrator "
               "from an unblind read as 'Ahwanah ... 3/12'. Neither reviewer supports that. The verifier "
               "(RV003) resolves the given name only as 'Ah[?]nah' and calls the age numerator unreadable "
               "at this resolution; the second opinion (RV004) reads the numerator as 6, matching that "
               "enumerator's 6 in '62', '65' and '26' and unlike his 3. The orchestrator's '3/12' is "
               "WITHDRAWN; the name and the numerator are carried as unresolved and owe a blind read.")

# --- RV004 finding 2: the quote presented the ADOPTED reading as the document's own text.
e = by["E0307"]
e["quote"] = e["quote"].replace("FATHER Full Name Elmer L. Kilgore",
                                "FATHER Full Name El[m/n]er L. Kilgore [given name disputed on this document]")
e["basis"] += (" CORRECTED after review: the quote had presented the adopted reading as the certificate's "
               "own text. It does not read that way to everyone. Four independent looks at the "
               "certificate's father line split two and two - cowork-opus (blind) and the second-opinion "
               "reviewer RV004 read 'El[n|u]er' / 'Elener', both counting an e and a two-peak letter after "
               "the l, which is also how Ancestry's index renders it; cowork-fable (blind) and the verifier "
               "RV003 read 'Elmer', both counting three arcade humps. The certificate does NOT settle the "
               "given name. The 1910 census does: there the given name is read 'Elmer' by both blind "
               "readers AND by both reviewers, unanimously. ELMER therefore stands on the census, not on "
               "this certificate, and the certificate's line is carried as disputed.")

# --- RV003 finding 3: the printed header wording.
for eid in ("E0307", "E0310", "E0311"):
    by[eid]["basis"] = by[eid]["basis"].replace(
        "states RELATION TO HEAD OF HOUSE",
        "states, in the printed column header, 'Relationship of this person to the head of the family'")

# --- RV004: the census occupation corroborates the certificate's trade. A reviewer's finding.
by["E0310"]["basis"] += (" IDENTITY, added by the second-opinion reviewer: the census gives the head's "
                         "occupation as 'Salesman, Butcher shop' - the certificate two years earlier gives "
                         "the father's occupation as 'Butcher'. Same trade, same street, same wife, same son.")

# --- RV003: the chart's middle initial for ahn 29 is not on either document.
by["E0309"]["basis"] += (" NOTED by the verifier: the chart carries her as 'Hazel M. Walker'; the MIDDLE "
                         "INITIAL M is on neither document and comes from family prose. Only 'Hazel Walker' "
                         "is documented.")

# --- RV004 finding 5: a real discrepancy between the two records, recorded not resolved.
by["E0310"]["basis"] += (" DISCREPANCY, recorded: the 1908 certificate calls Frederick the 4th child of this "
                         "mother with 3 then living; the 1910 census gives her 4 children born and 4 living "
                         "after a fifth child, Ah[?]nah, appears in the household. The two counts cannot both "
                         "be complete. Not resolved here.")
json.dump(ev, open(os.path.join(REC, "events.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)

# --- the reading itself must carry the split, not the adopted answer.
rd = json.load(open(os.path.join(REC, "readings.json"), encoding="utf-8"))
for r in rd:
    if r.get("reading_id") == "E0307-father-name":
        r["text_read"] = ("El[m/n]er L. Kilgore [DISPUTED 2-2 on this document: cowork-opus blind and "
                          "reviewer RV004 read El[n|u]er/Elener; cowork-fable blind and reviewer RV003 read "
                          "Elmer. Adopted as Elmer on the 1910 census, where all four looks agree.]")
        r["note"] = ("Two strong blind readers disagreed; the two reviewers then split the same way. The "
                     "certificate does not settle this given name. It is settled on the census (reading "
                     "E0310-head-name), where cowork-opus, cowork-fable, RV003 and RV004 all read Elmer.")
json.dump(rd, open(os.path.join(REC, "readings.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)

# --- the source caption repeats the header wording and the withdrawn child line.
src = json.load(open(os.path.join(REC, "sources.json"), encoding="utf-8"))
for s in src:
    if s.get("id") == M361:
        s["caption"] = (s["caption"]
                        .replace("Ahwanah Daughter F W 3/12 S", "Ah[?]nah Daughter F W [6?]/12 S")
                        .replace("The 1910 schedule states RELATION TO HEAD OF HOUSE",
                                 "The 1910 schedule's printed column header is 'Relationship of this person "
                                 "to the head of the family'"))
        s["transcription"] = s["transcription"].replace("Ahwanah - Daughter - F W 3/12 S",
                                                        "Ah[?]nah - Daughter - F W [6?]/12 S")
        s["transcription_note"] += (" CORRECTED after review: the youngest child's given name and her age "
                                    "numerator were over-read by the orchestrator as 'Ahwanah' and '3/12'; "
                                    "the verifier can resolve neither and the second opinion reads the "
                                    "numerator as 6. Both are carried unresolved.")
json.dump(src, open(os.path.join(REC, "sources.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("RV003 and RV004 findings folded in: E0307 quote+reading, E0310 quote+basis, E0309 note, caption, transcription")
