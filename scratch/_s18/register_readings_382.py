"""Register the four readings E0332 owes, so its pointer resolves AND check Q
actually evaluates it.

Two separate defects are being repaired here, and the second is the subtle one:

  * E0332's reading_id pointed at "in1917-cert104-parents", which existed
    nowhere in record/readings.json. The new publish gate now catches that.
  * check Q (rules/checks/check_reader_policy.py) only evaluates readings whose
    reading_id matches r"E(\\d+)" - its _after() helper compares the reading id
    against the event-id cutoff. So a reading named after an ENGINE TARGET is
    skipped silently, which is why 170 of 186 existing readings are invisible to
    it. Naming these E0332-* is what makes the two-family requirement actually
    enforced on them rather than merely asserted in prose.

Every text_read below is the AGREED content only. The two bands where the
families diverged are registered with the divergence stated and nothing claimed.
"""
import hashlib
import json
import os
import sys

sys.path.insert(0, "tools")
from atomic_json import write_atomic  # noqa: E402

IMG = "media/382_1917_death_certificate_Randolph_Co_Nettle_Creek_Twp_reg104.jpg"
for root in ("deploy/main/", "snap/main/"):
    if os.path.exists(root + IMG):
        DISK = root + IMG
        break
W, H = 3991, 3271
SHA = hashlib.sha256(open(DISK, "rb").read()).hexdigest()[:16]


def frac(x, y, w, h):
    return [x / W, y / H, (x + w) / W, (y + h) / H]


COMMON = (" Read BLIND with NO control card offered - this sheet was measured sheet-wide as unable "
          "to supply a control-grade single word, and control cards became optional on Derek's word "
          "17 Sep 2026. Both runs are recorded controls_offered=0 and uncontrolled=true and the "
          "engine printed UNCONTROLLED READ. THE MACHINE DOES NOT COMPARE THE TWO ANSWERS - that "
          "comparison was made by the orchestrator reading both transcripts in full, and then "
          "independently by two blind reviewers (RV022 verifier, RV023 second opinion) who each "
          "caught a planted decoy and confirmed the quote letter for letter against the image.")

READINGS = [
    {
        "reading_id": "E0332-parents",
        "image": IMG, "image_sha256": SHA,
        "box_fractional": frac(470, 2108, 1190, 502), "scale": 2,
        "text_read": "David Sherry | [birthplace DISPUTED] | Eliza Sherry | [birthplace DISPUTED]",
        "note": ("THE PARENTAGE ROWS of the decedent's own Personal and Statistical Particulars - "
                 "the two rows that fill ahn slots 98 and 99. AGREED BY BOTH REQUIRED READER "
                 "FAMILIES, independently: cowork-opus (r0491_20260917_210754) and cowork-fable "
                 "(r0491_20260917_210755) both read NAME OF FATHER as 'David Sherry' and MAIDEN "
                 "NAME OF MOTHER as 'Eliza Sherry'. "
                 "THE TWO BIRTHPLACE ROWS ARE DISPUTED AND NOTHING IS CLAIMED FROM THEM: "
                 "cowork-fable reads 'Dont Know' on both; cowork-opus will not resolve either and "
                 "explicitly refuses to force a place-name onto the strokes. Either way the "
                 "certificate records ignorance. "
                 "READER RESERVATION, kept rather than smoothed: cowork-opus notes the third letter "
                 "of the given name is not crisp and renders almost as 'Darid' while holding that "
                 "the stroke count supports David; cowork-fable reads D-a-v-i-d as fully resolved. "
                 "Both report the top edge clips the tall strokes of the first line. "
                 "THE MOTHER'S MAIDEN SURNAME IS NOT ESTABLISHED by this reading: the maiden-name "
                 "row carries the FATHER'S surname, the classic informant error on this form." + COMMON),
        "engine_targets": ["in1917-cert104-parents"],
        "readers": ["cowork-opus", "cowork-fable"],
        "uncontrolled": True,
        "hand": "handwritten",
    },
    {
        "reading_id": "E0332-identity",
        "image": IMG, "image_sha256": SHA,
        "box_fractional": frac(430, 760, 2040, 960), "scale": 1,
        "text_read": ("FULL NAME: Susan Knotts | COLOR OR RACE: W | WIDOWED | NAME OF HUSBAND OR "
                      "WIFE: Joseph Knotts | DATE OF BIRTH: April 19, 18[5?][1?] | AGE: 66 years "
                      "3 months 16 days"),
        "note": ("THE DECEDENT'S OWN PARTICULARS, which are what identify her as ahn 49 and carry "
                 "identity block ID014. AGREED by cowork-opus (r0490_20260917_210754) and "
                 "cowork-fable (r0490_20260917_210755). "
                 "THE BIRTH YEAR IS NOT COMMITTED TO: the figure is overwritten; cowork-fable reads "
                 "'18[5?][1?]' and declines, cowork-opus reports it as written over. Both note a "
                 "tt/ll and final-letter ambiguity in the Knotts flourish and both read Knotts. "
                 "THE DOCUMENT CONTRADICTS ITSELF and that is recorded, not reconciled: 66y 3m 16d "
                 "counted back from a death in early June 1917 lands mid-February 1851, not on "
                 "19 April 1851. The YEAR, about 1851, is what both fields support, and that "
                 "NARROWS - does not settle - C067." + COMMON),
        "engine_targets": ["in1917-cert104-identity"],
        "readers": ["cowork-opus", "cowork-fable"],
        "uncontrolled": True,
        "hand": "mixed",
    },
    {
        "reading_id": "E0332-header",
        "image": IMG, "image_sha256": SHA,
        "box_fractional": frac(430, 300, 2620, 320), "scale": 1,
        "text_read": ("County of Randolph | Township of Nettle Creek | Town of [blank] | "
                      "Registered No. 104 | [stamped number 20754]"),
        "note": ("THE FILING HEADER, which fixes the jurisdiction the event is dated to. AGREED by "
                 "cowork-opus (r0494_20260917_211259) and cowork-fable (r0494_20260917_211300); "
                 "both flag the stamped number's middle digits as soft." + COMMON),
        "engine_targets": ["in1917-cert104-header"],
        "readers": ["cowork-opus", "cowork-fable"],
        "uncontrolled": True,
        "hand": "mixed",
    },
    {
        "reading_id": "E0332-dod-disputed",
        "image": IMG, "image_sha256": SHA,
        "box_fractional": frac(1640, 1000, 1120, 200), "scale": 2,
        "text_read": "[DISPUTED - NOTHING CLAIMED]",
        "note": ("THE DATE OF DEATH, REGISTERED AS A DISPUTE SO IT CANNOT BE QUIETLY RE-USED. "
                 "cowork-fable (r0495_20260917_211300) reads 'June [blotted] 3'; cowork-opus "
                 "(r0495_20260917_211259) calls it unresolvable - the month an ink-blotted cursive "
                 "word, the day readable only as 3[?] or 7[?]. NO DATE OF DEATH IS REGISTERED "
                 "ANYWHERE FROM THIS DOCUMENT. "
                 "BOTH BLIND REVIEWERS afterwards observed, independently, that the physician's own "
                 "dated lines lower on the sheet ('attended deceased from April 1 1917 to June 2 "
                 "1917', 'last saw her alive June 2 1917', signed 'June 3, 1917', burial 'June 5') "
                 "corroborate 3 June 1917, and that calling the month unresolvable understates the "
                 "sheet. THAT BAND WAS NEVER READ BLIND. A review is not a reading, so the date "
                 "stays unclaimed; reading that band is cheap and is owed." + COMMON),
        "engine_targets": ["in1917-cert104-dod"],
        "readers": ["cowork-opus", "cowork-fable"],
        "uncontrolled": True,
        "hand": "handwritten",
        "disputed": True,
    },
]

P = "record/readings.json"
R = json.load(open(P, encoding="utf-8"))
have = {str(x.get("reading_id")) for x in R}
added = [r for r in READINGS if r["reading_id"] not in have]
R.extend(added)
write_atomic(P, R)
print(f"registered {len(added)} reading(s); readings.json {len(R) - len(added)} -> {len(R)}")

# point the event at the parents reading, which is the one that fills the slots
PE = "record/events.json"
E = json.load(open(PE, encoding="utf-8"))
e = next(x for x in E if x.get("event_id") == "E0332")
e["reading_id"] = "E0332-parents"
e["reading_ids"] = [r["reading_id"] for r in READINGS]
write_atomic(PE, E)
print(f"E0332 reading_id -> {e['reading_id']}  (+ reading_ids for all four bands)")
