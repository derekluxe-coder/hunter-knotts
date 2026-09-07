# -*- coding: utf-8 -*-
"""Answers the six gate refusals on batch N4 (7 Sep 2026). Every one is answered by
saying more, never by lowering a bar."""
import json, os
WS = r"C:\Users\derek\hunter-knotts"
REC = os.path.join(WS, "record")
M360 = "media/360_1908_birth_certificate_Frederick_Earle_Kilgore_Alexandria_Madison_IN.jpg"
M361 = "media/361_1910_census_Alexandria_Ward3_Madison_IN_ED0114_sheet9A_Kilgore_household.jpg"

src = json.load(open(os.path.join(REC, "sources.json"), encoding="utf-8"))
for s in src:
    if s.get("id") == M361:
        before = list(s["people"])
        # Check S: Hazel is written on this sheet as 'Hazel - Wife', with no surname of her own
        # and no event of her own citing it, so she does not render it. Attribution removed
        # rather than invented; her line here is quoted inside her husband's household event.
        s["people"] = [p for p in s["people"] if p["id"] != "P0029"]
        print("media 361 people:", before, "->", s["people"])
json.dump(src, open(os.path.join(REC, "sources.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)

ev = json.load(open(os.path.join(REC, "events.json"), encoding="utf-8"))
by = {e["event_id"]: e for e in ev}

# E0306 birth: the census is a real second witness to the YEAR (age 2 in April 1910), so the
# event is no longer single-source. The DAY still rests on the certificate alone and says so.
e = by["E0306"]
e["source_ids"] = [M360, M361]
e["quote"] = (e["quote"] + "  ||  1910: Fredrick - Son - M W 2 S")
e["basis"] = (e["basis"] + " CORROBORATION: the 1910 census (image 361) enters him aged 2 in April 1910, "
              "which is exactly consistent with a birth on 14 February 1908 and is an independent witness "
              "to the year. The DAY and the month rest on the certificate alone - a state birth certificate "
              "filed three weeks after the birth is the primary record of the event and nothing of equal "
              "rank exists to set beside it.")

# E0307 parentage: name the two people the document establishes (completeness matrix).
by["E0307"]["parents"] = ["Elmer L. Kilgore", "Hazel Walker"]

# E0310 household: one enumeration is one witness by nature.
by["E0310"]["single_source_reason"] = (
    "One census sheet: a single witness, the enumeration itself, which is the record of the household. "
    "The father-mother-child triad inside it is independently corroborated by the 1908 birth certificate "
    "(image 360); the other three children, the ages and the marriage year are on this sheet alone and "
    "each child's own records are the named corroboration route.")

# E0311 Fred as Son: the certificate is a genuine second witness to the same relationship.
e = by["E0311"]
e["source_ids"] = [M361, M360]
e["quote"] = (e["quote"] + "  ||  FATHER Full Name Elmer L. Kilgore | MOTHER Full Maiden Name Hazel Walker")
e["basis"] = (e["basis"] + " CORROBORATION: his own 1908 birth certificate (image 360) names the same two "
              "people as his parents, so the relationship is stated for him on two independent records "
              "two years apart.")
json.dump(ev, open(os.path.join(REC, "events.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("fixed E0306 (second source), E0307 (parents list), E0310 (single_source_reason), E0311 (second source)")
