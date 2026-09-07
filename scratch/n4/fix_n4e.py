# -*- coding: utf-8 -*-
"""Folds in RV005 (verifier, opus) and RV006 (second opinion, fable). Both AGREED on
E0307 and E0310 and both caught their decoys; these are their remaining notes."""
import json, os
REC = os.path.join(r"C:\Users\derek\hunter-knotts", "record")
M361 = "media/361_1910_census_Alexandria_Ward3_Madison_IN_ED0114_sheet9A_Kilgore_household.jpg"
OLD = "El[m/n]er"
NEW = "El[?]er [Elmer or Elener]"

# 1. NOTATION: 'El[m/n]er' implies a five-letter alternative; the rival reading is the
#    six-letter 'Elener'. Both reviewers said so independently.
for fn in ("events.json", "sources.json", "readings.json"):
    p = os.path.join(REC, fn)
    txt = open(p, encoding="utf-8").read()
    n = txt.count(OLD)
    if n:
        open(p, "w", encoding="utf-8").write(txt.replace(OLD, NEW))
    print(fn, "notation fixed in", n, "place(s)")

ev = json.load(open(os.path.join(REC, "events.json"), encoding="utf-8"))
by = {e["event_id"]: e for e in ev}
by["E0310"]["basis"] += (" AFTER RE-REVIEW (RV005, RV006 - both AGREED): the surname's capital on the census "
                         "is itself contested by the reviewers - the verifier matches it to this enumerator's "
                         "H (as in Head, Hazel, Herron), the second opinion to his kick-leg K - so KILGORE on "
                         "this sheet rests on the birth certificate, where the capital is unambiguously K, and "
                         "not on the census hand. The verifier also reads the youngest child's given name as "
                         "about seven letters (Ah...anah), longer than the bracket allows, and reports the "
                         "dwelling and family numbers as struck through by tally marks and unverifiable from "
                         "this image - the caption's 286 and 292 come from the index, not from the page.")
json.dump(ev, open(os.path.join(REC, "events.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)

# 2. The identity blocks still stated the disputed name as the certificate's own text, and
#    ID002 called him 'husband' on a document that names him only as father.
ids = json.load(open(os.path.join(REC, "identities.json"), encoding="utf-8"))
for b in ids:
    for f in b.get("facts", []):
        c = f.get("claim", "")
        c = c.replace("child of Elmer L. Kilgore and Hazel Walker on the certificate",
                      "child of El[?]er L. Kilgore (given name disputed on that document) and Hazel Walker on the certificate")
        c = c.replace("Elmer L. Kilgore, father, on his son's birth certificate",
                      "El[?]er L. Kilgore, father, on his son's birth certificate (the given name is disputed there; the census reads Elmer)")
        c = c.replace("husband of Hazel and father of Fredrick on both records",
                      "father of Fredrick on both records; named as husband of Hazel on the census only - the certificate names him as father, not as husband")
        if c != f.get("claim"):
            print("identity", b.get("identity_id"), "claim corrected")
            f["claim"] = c
json.dump(ids, open(os.path.join(REC, "identities.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)

# 3. The caption's dwelling/family numbers are the index's, not the page's.
src = json.load(open(os.path.join(REC, "sources.json"), encoding="utf-8"))
for s in src:
    if s.get("id") == M361:
        s["transcription_note"] += (" AFTER RE-REVIEW: the dwelling and family numbers (286, 292) are struck "
                                    "through by the enumerator's tally marks and are NOT readable on this "
                                    "image; they come from the index and are named as such.")
json.dump(src, open(os.path.join(REC, "sources.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("RV005/RV006 folded in")
