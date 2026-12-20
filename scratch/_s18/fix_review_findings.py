"""Apply the second opinion's three findings. Two are my errors; one is a
package-construction limit. All three are corrected in the record rather than
argued with.
"""
import json
import sys

sys.path.insert(0, "tools")
from atomic_json import write_atomic  # noqa: E402

# ------------------------------------------------- 1. the geography error ---
P = "record/identities.json"
I = json.load(open(P, encoding="utf-8"))
rows = I if isinstance(I, list) else I.get("identities", I)
blk = next(x for x in rows if x.get("identity_id") == "ID014")

for f in blk["facts"]:
    if f["type"] == "place":
        f["claim"] = (
            "filed in Randolph County, Nettle Creek Township, Registered No. 104 - NOT a name. "
            "CORRECTED 17 Sep after the second-opinion review: an earlier version of this fact "
            "called Randolph 'the county adjoining' the Madison Co. township where the 1900 "
            "census placed the family. THAT WAS FALSE - Randolph and Madison counties do not "
            "share a border; DELAWARE COUNTY lies between them. The reviewer caught it and was "
            "right. What is true and all that is claimed: Randolph is two counties east of "
            "Madison, an ordinary late-life distance in east-central Indiana, and the undertaker "
            "on this certificate is at ALEXANDRIA - the Madison Co. town where the 1900 census "
            "placed the family - so the body was returned there for burial. The distance is "
            "CONTEXT, not identity evidence, and it is not load-bearing for the parentage."
        )
    if f["type"] == "other":
        f["claim"] += (
            " | REVIEW NOTE: the review package built by review_pack.py contained only this "
            "event's own source, so the second-opinion reviewer could NOT open media/381 and "
            "could not verify this corroborating fact. The fact stands on the record (E0331 "
            "cites that sheet), but it was unverifiable within the review's scope. "
            "review_pack.py should include every source an identity block cites, not only the "
            "event's own - that is a tooling gap, not a defect in the fact."
        )

blk.setdefault("review_corrections", []).append({
    "date": "2026-09-17",
    "from": "RV023 second opinion (PKG033), cowork-fable",
    "corrected": "the false Randolph/Madison adjacency claim in the place fact",
    "unverifiable_in_package": "media/381 was absent from the review folder",
    "reviewer_observation_not_yet_acted_on": (
        "the certificate's OWN birthplace row reads 'Madison Co' - a directly relevant identity "
        "fact visible on the image that the blind bands deliberately trimmed out. Reading that "
        "one line blind would give the identity a documented Indiana birthplace and would remove "
        "any need for geographic reasoning at all. Cheap, and owed."
    ),
})
write_atomic(P, I)
print("ID014: geography error corrected; package limit recorded")

# ----------------------------------- 2. the 'printed fields' overstatement ---
PE = "record/events.json"
E = json.load(open(PE, encoding="utf-8"))
e = next(x for x in E if x.get("event_id") == "E0332")
e["basis"] = e["basis"].replace(
    "Indiana has required statewide death certificates since 1899 and this "
    "form carries PRINTED fields for the father's name and the mother's "
    "maiden name, so the document names both parents FOR THE DECEDENT "
    "HERSELF - which is what CONFIDENCE_POLICY requires for a CONFIRMED link "
    "and what a census or an index can never give. ",
    "Indiana has required statewide death certificates since 1899 and this form devotes fixed "
    "rows of the decedent's own Personal and Statistical Particulars to the father's name and "
    "the mother's maiden name, so the document names both parents FOR THE DECEDENT HERSELF - "
    "which is what CONFIDENCE_POLICY requires for a CONFIRMED link and what a census or an index "
    "can never give. "
    "PRECISION FORCED BY THE SECOND-OPINION REVIEW, and it is a correction to this basis as first "
    "written: on THIS bitonal scan the printed row labels for NAME OF FATHER and MAIDEN NAME OF "
    "MOTHER are ILLEGIBLE - the reviewer tried several gray windows at 6-8x and recovered nothing "
    "word-legible. The row assignment therefore rests on the form's LAYOUT relative to printed "
    "anchors that ARE legible (FULL NAME, PERSONAL AND STATISTICAL PARTICULARS, COLOR OR RACE, "
    "the SINGLE/MARRIED/WIDOWED label, the informant certification line, Registered No.), not on "
    "reading those two labels. The reviewer judged that the layout admits no alternative reading "
    "and did not treat it as a blocker; that judgement is accepted and the overstatement is "
    "withdrawn. Saying the labels were read would have been the kind of claim this project exists "
    "to refuse. ")
e.setdefault("review_corrections", []).append({
    "date": "2026-09-17",
    "from": "RV023 second opinion (PKG033), cowork-fable",
    "withdrawn": "the claim that the father/mother row labels are PRINTED AND READ on this scan",
    "stands": "the row assignment, on layout relative to legible printed anchors",
})
write_atomic(PE, E)
print("E0332: 'printed fields' overstatement withdrawn; layout basis stated")
