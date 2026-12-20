"""Register the six single-field readings and open the conflict they raise.

WHAT RESOLVED, WHAT DID NOT, AND WHY NO SLOT CLOSES.

Derek asked for sharper crops of each parent-name field, read by both families,
with whatever resolves registered - and for a disagreement to stay a dispute.
Both happened, and the honest result is that NO SLOT CLOSES from either 1906
certificate. Two things did resolve, and one of them corrects the chart.

RESOLVED (1): the surname on 387's NAME OF FATHER line begins **G-o-m-e**.
Four independent blind reads say so - two reader families, at two different
magnifications, on two differently-framed crops. NOT ONE of the four offers an
'a' in second position or an 'rn' cluster. **The chart carries "Garner" for that
person, and no reading supports it.** That is why conflict C068 is opened below.
The FINAL LETTER of the surname does not resolve: r, s, z and y are all offered.

RESOLVED (2): the given name on 386's NAME OF FATHER line is **John**. All four
reads agree, across both families and both scales.

NOT RESOLVED, and left as a dispute rather than forced:
  * 386's father's SURNAME. Across four reads the first letter is offered as W,
    H, N, K or F, and the whole word as Watson / Hutson / Kelton / Fulton. There
    is no majority and no two-family agreement. Nothing is claimed.
  * 386's mother's surname (Cross / Co-r-o-d / T-o-...-ad - no agreement).
  * 387's father's GIVEN name: the two whole-band reads lean Vincent or Vicente,
    the two single-cell reads both say Vivian. The scales disagree with each
    other, which is exactly the finding below.
  * 387's mother's given name and surname.

THE METHOD FINDING, WHICH IS WORTH MORE THAN THE SIX READINGS.
**Magnifying this scan made the readers LESS certain, not more.** The 2x
whole-band crops produced fewer bracketed alternatives than the 4x single-cell
crops of the very same ink. Two explanations, and they compound: past a scan's
real detail, enlargement magnifies film grain rather than adding information;
and an isolated cell strips away the context - the neighbouring rows, the ruled
lines, the same hand elsewhere on the form - that a reader uses to settle a
letter. **So "read it bigger" is not a general remedy on microfilm, and a future
session should not assume a sharper crop is a better one.** Where the ink itself
has dropped out of the scan, the answer is another COPY of the document, not
another look at this one.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from atomic_json import write_atomic  # noqa: E402

REC = ROOT / "record"
ENG = ROOT / "scratch" / "vision_test" / "engine" / "runs.json"

M386 = "media/386_1906_death_certificate_Delaware_Co_Harrison_Twp_rec268.jpg"
M387 = "media/387_1906_death_certificate_Delaware_Co_Harrison_Twp_rec269.jpg"
SHA = {M386: "9d90c9b2a49d1bc7", M387: "807ccf6d22c49f8d"}
DIM = {M386: (4059, 3019), M387: (4075, 3003)}

runs = json.loads(ENG.read_text(encoding="utf-8"))
runs = runs["runs"] if isinstance(runs, dict) and "runs" in runs else runs


def reads(tid):
    out = []
    for r in runs:
        if (r.get("target_id") or r.get("id")) == tid and r.get("status") == "OK":
            out.append((r.get("reader"), r.get("answer") or "", r.get("run_id"),
                        (r.get("target_spec") or {}).get("region"),
                        (r.get("target_spec") or {}).get("scale")))
    return out


CELLS = [
    ("HUT386-father-cell", M386,
     "NAME OF FATHER, single field at 4x. GIVEN NAME RESOLVES AS 'John' (all four "
     "reads of this field across both crops and both families). SURNAME DOES NOT "
     "RESOLVE and nothing is claimed from it."),
    ("HUT386-mother-cell", M386,
     "MAIDEN NAME OF MOTHER, single field at 4x. Given name approximately 'Anne' "
     "or 'Anna'; SURNAME DOES NOT RESOLVE. Nothing is claimed."),
    ("HUT386-informant-cell", M386,
     "INFORMANT signature, single field at 4x. Staged as a same-page, same-hand "
     "exemplar of the surname in dispute. It did not deliver: one family could not "
     "resolve it at all and the other offers a form that does not match the "
     "father's line. The exemplar idea is recorded as TRIED AND UNHELPFUL here."),
    ("GAR387-father-cell", M387,
     "NAME OF FATHER, single field at 4x. SURNAME STEM RESOLVES AS 'Gome' and the "
     "final letter does not (r, s, z, y all offered). THE CHART'S 'Garner' IS NOT "
     "SUPPORTED BY ANY READING - see conflict C068. Given name does not resolve: "
     "this crop reads Vivian while the whole-band crop read Vincent/Vicente."),
    ("GAR387-mother-cell", M387,
     "MAIDEN NAME OF MOTHER, single field at 4x. Does not resolve. Nothing claimed."),
    ("GAR387-informant-cell", M387,
     "INFORMANT signature, single field at 4x, staged as a same-hand exemplar. Both "
     "families read a form ending -man (Gosman / Gorman / Go?man) which does NOT "
     "match the father's line stem 'Gome'. So the informant may not share the "
     "surname at all, and the exemplar cannot be used to settle it. Recorded "
     "because a tried-and-failed technique saves the next session the attempt."),
]

readings = json.loads((REC / "readings.json").read_text(encoding="utf-8"))
have = {r["reading_id"] for r in readings}
added = 0

for tid, mid, note in CELLS:
    rid = tid
    if rid in have:
        print("SKIP (already registered):", rid)
        continue
    rr = reads(tid)
    if len(rr) < 2:
        print("REFUSE %s: only %d passing read(s); not registering a one-family reading" % (tid, len(rr)))
        continue
    region = rr[0][3]
    scale = rr[0][4]
    w, h = DIM[mid]
    x, y, rw, rh = region
    verbatim = " || ".join("[%s, run %s] %s" % (rd, run, ans.strip()) for rd, ans, run, _, _ in rr)
    readings.append({
        "reading_id": rid,
        "image": mid,
        "image_sha256": SHA[mid],
        "box_fractional": [x / w, y / h, (x + rw) / w, (y + rh) / h],
        "scale": scale,
        "hand": "handwritten",
        "text_read": note,
        "note": (
            "BOTH REQUIRED READER FAMILIES, blind, one vote each, UNCONTROLLED "
            "(the control-delivery defect was not yet repaired when these ran, and a "
            "staged control would only have voided them as it voided eight earlier "
            "the same day). THE TWO ANSWERS VERBATIM, hedges included and nothing "
            "dropped: " + verbatim +
            " || WHY THIS CROP EXISTS: it is a rule-26c re-ask of an earlier "
            "whole-band reading of the same field, on NEW EVIDENCE - a single field "
            "at 4x where the first pass showed five rows at 2x. It is not a re-roll: "
            "no answer is being replaced and the earlier band readings stand "
            "unaltered beside this one. "
            "|| AND THE RESULT CONTRADICTS THE PREMISE OF THE RE-ASK. The sharper "
            "crop produced MORE bracketed alternatives than the wider one, not "
            "fewer. Enlargement past a scan's real detail magnifies film grain, and "
            "an isolated cell removes the surrounding rows and ruled lines a reader "
            "uses to settle a letter. Where the ink has dropped out of the film, the "
            "remedy is another COPY of the document, not another look at this one."),
    })
    added += 1
    print("registered reading:", rid)

if added:
    write_atomic(REC / "readings.json", readings)
print("readings.json now holds", len(readings))

# ------------------------------------------------------------------ conflict
conflicts = json.loads((REC / "conflicts.json").read_text(encoding="utf-8"))
if any(c.get("conflict_id") == "C068" for c in conflicts):
    print("SKIP: C068 already exists")
else:
    conflicts.append({
        "conflict_id": "C068",
        "severity": "high",
        "subject_ahn": 55,
        "subject_name": "Malvina Garner (the surname is the question)",
        "question": ("Is the surname of ahn 55's father - and therefore her own maiden "
                     "name - GARNER, as the chart has always carried it, or something "
                     "beginning Gome-, as her own death certificate appears to read?"),
        "positions": [
            {"claim": "Garner",
             "type": "contributor-built memorial site, never a record",
             "support": ("The chart carries 'Malvina Garner' and her person note says a "
                         "memorial site links her father as Vincent R. Garner with six "
                         "named siblings. That note itself calls the attribution "
                         "'contributor-built, one record short of real'. No registered "
                         "document has ever supported the surname.")},
            {"claim": "a surname beginning Gome-",
             "type": "her own death certificate, read blind by both required reader families at two magnifications",
             "support": ("The NAME OF FATHER line of %s was read four times: cowork-opus "
                         "and cowork-fable on the whole parents band at 2x, and both "
                         "again on the single field at 4x. All four give the stem "
                         "G-o-m-e. NOT ONE offers an 'a' in second position or an 'rn' "
                         "cluster, which is what 'Garner' would require. The FINAL "
                         "letter does not resolve - r, s, z and y are each offered - so "
                         "no replacement surname is proposed here." % M387)},
        ],
        "evidence": [M387],
        "note": ("NOTHING IS WRITTEN TO THE CHART FROM THIS. The chart still reads "
                 "Garner and this conflict is the record of why that is now doubted, "
                 "not an instruction to change it. What the readings establish is "
                 "NEGATIVE - that the document does not say Garner - and a negative "
                 "about a surname cannot supply the right one. "
                 "|| A SEPARATE CAUTION ON THE SAME LINE: the MAIDEN NAME OF MOTHER "
                 "field of this certificate appears to end in the same stem as the "
                 "father's, which is the classic informant error already documented on "
                 "media/382. So even a resolved surname here would describe what the "
                 "informant wrote, not necessarily her birth name. "
                 "|| The informant-signature exemplar was tried as a tie-breaker and "
                 "failed: both families read it ending -man (Gosman / Gorman), which "
                 "does not match the father's line, so the informant may not share the "
                 "surname."),
        "resolves_if": ("A second document naming her father or naming her with a "
                        "maiden name: her 1868 Delaware County marriage record (the "
                        "record already cites the index - book C5 p.175 - but the "
                        "RETURN has never been captured, and an Indiana marriage return "
                        "of 1868 may name a parent); a census household of the family "
                        "before her marriage; or her father's own estate or death "
                        "record once his name is known. The Muncie and Delaware County "
                        "newspapers of 17-25 March 1906 are also untried and would name "
                        "her in an obituary."),
        "opened": "2026-09-18",
        "status": "OPEN",
    })
    write_atomic(REC / "conflicts.json", conflicts)
    print("conflicts.json: added C068; now", len(conflicts))
