# -*- coding: utf-8 -*-
"""Adopt MASTIN in the record's own prose, keep Ma[r/s]tin wherever the record is quoting
a blind reader. The distinction matters: text_read and engine_answers are what the readers
gave and may never be edited; captions, citations and notes are the record speaking."""
import json, os

REC = r"C:\Users\derek\hunter-knotts\record"

src = json.load(open(os.path.join(REC, "sources.json"), encoding="utf-8"))
n = 0
for s in src:
    if not s.get("id", "").startswith(("media/372", "media/374")):
        continue
    # citation is the record's own prose
    if "Ma[r/s]tin" in s.get("citation", ""):
        s["citation"] = s["citation"].replace("Ma[r/s]tin Hunter", "Mastin Hunter"); n += 1
    # caption: the QUOTED heading keeps the readers' bracket; the surrounding prose does not
    c = s.get("caption", "")
    c = c.replace("'A settlement this day made with Ma[r/s]tin Hunter adm[r] of Nathan Hunter as per notice herewith filed'",
                  "'A settlement this day made with Ma[r/s]tin Hunter adm[r] of Nathan Hunter as per notice "
                  "herewith filed' (the readers' bracket; the name is settled as MASTIN below)")
    c = c.replace("'September 27th 1855. A Settlement this day made with Ma[r/s]tin Hunter Adm[r] of Nathan Hunters Dec[d] Estate",
                  "'September 27th 1855. A Settlement this day made with Ma[r/s]tin Hunter Adm[r] of Nathan Hunters Dec[d] Estate")
    c = c.replace("Ma[r/s]tin Fain 19 $30.00", "Mastin Fain 19 $30.00")
    c = c.replace("Ma[r/s]tin Fain 23 $3.00", "Mastin Fain 23 $3.00")
    s["caption"] = c
json.dump(src, open(os.path.join(REC, "sources.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("citations/captions corrected:", n)

rd = json.load(open(os.path.join(REC, "readings.json"), encoding="utf-8"))
for r in rd:
    if r.get("reading_id") == "NH1853-H575-heading":
        r["note"] = r["note"].replace(
            "The administrator's given name is DISPUTED on the ink and is carried Ma[r/s]tin.",
            "The administrator's given name split the readers evenly and was first carried as "
            "undecidable; it is now SETTLED AS MASTIN on two same-page exemplars (see the exhaustion "
            "block). text_read above keeps the readers' bracket, which is what they gave.")
    if r.get("reading_id") == "NH1855-I237-heading":
        r["note"] = r["note"].replace(
            "The administrator's given name splits two and two "
            "between Mastin and Martin and is carried Ma[r/s]tin.",
            "The administrator's given name split the readers two and two between Mastin and Martin; "
            "it is SETTLED AS MASTIN on the two same-page exemplars in image 372 that the blind "
            "verifier found (see the exhaustion block). text_read keeps the readers' bracket.")
json.dump(rd, open(os.path.join(REC, "readings.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("reading notes corrected")
