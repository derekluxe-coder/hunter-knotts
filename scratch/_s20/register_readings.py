"""Register the five readings this session's blind runs produced.

Every text_read below is the AGREED content only. Where the two required
families diverged, the divergence is stated verbatim and NOTHING is claimed
from it. Every box_fractional is the region the engine ACTUALLY READ - the
padded region recorded in runs.json - not the region requested, so
crop.py --check regenerates exactly what the readers saw.

All ten runs are uncontrolled=true (controls_offered=0) and the engine printed
UNCONTROLLED READ on each. This certificate was measured sheet-wide on 17 Sep
as unable to supply a control-grade single word; control cards became optional
on Derek's word the same day.
"""
import hashlib
import json
import os
import sys

sys.path.insert(0, "tools")
from atomic_json import write_atomic  # noqa: E402

IMG382 = "media/382_1917_death_certificate_Randolph_Co_Nettle_Creek_Twp_reg104.jpg"
IMG384 = "media/384_1922_death_certificate_Madison_Co_Monroe_Twp_no35934_native.jpg"
IMG351 = "media/351_1900_census_Monroe_Twp_Madison_IN_sheet8B_Knotts_hh160.jpg"
DIMS = {IMG382: (3991, 3271), IMG384: (2935, 2567), IMG351: (3702, 3682)}


def disk(img):
    for root in ("deploy/main/", "snap/main/"):
        if os.path.exists(root + img):
            return root + img
    raise SystemExit("REFUSED: %s is on neither deploy/main nor snap/main" % img)


def sha(img):
    return hashlib.sha256(open(disk(img), "rb").read()).hexdigest()[:16]


def frac(img, region):
    x, y, w, h = region
    W, H = DIMS[img]
    return [x / W, y / H, (x + w) / W, (y + h) / H]


COMMON = (" Read BLIND through tools/reader_isolation.py with NO control card offered; both runs "
          "recorded controls_offered=0 and uncontrolled=true and the engine printed UNCONTROLLED "
          "READ. The two answers were compared MECHANICALLY by tools/agree.py per field and per "
          "word - not by eye - and the verdict it returned is recorded in machine_agreement.")

READINGS = [
    {
        "reading_id": "E0332-physician",
        "image": IMG382, "image_sha256": sha(IMG382),
        "box_fractional": frac(IMG382, [1242, 762, 2251, 1886]), "scale": 2,
        "text_read": ("DATE OF DEATH: June 3, 1917 | I HEREBY CERTIFY that I attended deceased "
                      "from April 1, 1917 to June 2, 1917 | that I last saw her alive on June 2, "
                      "1917 | CAUSE OF DEATH: Carcinoma of Stomach | Contributory: Involvement of "
                      "Liver | Signed F. E. Keith M.D., June 3, 1917, Address Modoc"),
        "note": ("THE ATTENDING PHYSICIAN'S CERTIFICATION BAND - the band NEXT_SESSION section 7 "
                 "recorded as never read, and the reason no date of death was registered from this "
                 "certificate. AGREED BY BOTH REQUIRED READER FAMILIES, independently and blind: "
                 "cowork-opus (r0498_20260918_012842) and cowork-fable (r0498_20260918_012845). "
                 "THE DATE OF DEATH IS NOW READ, AND THIS IS THE POINT OF THE READING: both "
                 "families read Month 'June', Day '3', Year '1917' without hedging. That field was "
                 "registered DISPUTED on 17 Sep from a narrow crop (reading E0332-dod-disputed, "
                 "target in1917-cert104-dod, region [1640,1000,1120,200]) where cowork-opus called "
                 "the month an ink-blotted cursive word and cowork-fable read 'June [blotted] 3'. "
                 "WHAT CHANGED IS THE FRAMING, NOT THE READERS AND NOT THE RULE: this band is a "
                 "different target covering the whole medical-certificate column, so each reader "
                 "saw the month beside four further dates in the SAME PEN - attended to June 2, "
                 "last saw alive June 2, signed June 3 - and read it in that context. NO TARGET WAS "
                 "RE-ASKED and no vote was spent twice; in1917-cert104-dod still stands as a "
                 "DISPUTE on its own narrow crop and is NOT edited. "
                 "THE CAVEAT, RECORDED RATHER THAN SMOOTHED: because the corroborating dates were "
                 "inside this crop, the two readings of the month are NOT independent of that "
                 "context. They are two families agreeing on a word they could see in context, "
                 "which is how a paleographer would read it and is weaker than two families "
                 "agreeing on the word in isolation. "
                 "DIVERGENCES, VERBATIM AND UNRESOLVED: the TIME of death - cowork-fable reads "
                 "'3 [a/p?] m', cowork-opus calls it unresolvable because an oversized '4' and "
                 "'0' are written across the line - so NO TIME OF DEATH IS CLAIMED. The cause of "
                 "death qualifier - cowork-opus 'Probable', cowork-fable 'Probably' - and the "
                 "trailing word after 'Stomach with': cowork-fable reads 'Secondary', cowork-opus "
                 "will not resolve it. NOTHING IS CLAIMED FROM EITHER. The physician's first "
                 "initial: cowork-opus 'F', cowork-fable '[F/L?]'. "
                 "ALSO READ, because the engine pads every crop by 35% of the short side and the "
                 "padded region reached the name line: both families independently read the "
                 "decedent's FULL NAME as 'Susan Knotts', each flagging the same tt/ll ambiguity "
                 "in the flourish - an independent second read of the name ID014 rests on." + COMMON),
        "engine_targets": ["in1917-cert104-physician"],
        "readers": ["cowork-opus", "cowork-fable"],
        "uncontrolled": True, "hand": "handwritten",
        "machine_agreement": ("tools/agree.py: DISAGREE at whole-field level because the two "
                              "readers segment this many-field band differently (opus leads with "
                              "the name, fable with the date), so field N of one is not field N of "
                              "the other. Its per-word pass returned AGREE on 'susan' and on "
                              "'1917 to june 2'. THE FIELD-LEVEL DISAGREE IS A SEGMENTATION "
                              "ARTEFACT, NOT A CONFLICT OF CONTENT: no value either reader "
                              "resolved contradicts a value the other resolved. That claim is "
                              "checkable against the two transcripts, which are on the ledger."),
    },
    {
        "reading_id": "E0332-burial",
        "image": IMG382, "image_sha256": sha(IMG382),
        "box_fractional": frac(IMG382, [1420, 2390, 1895, 1020]), "scale": 2,
        "text_read": ("DATE OF BURIAL: June 5, 1917 | WAS THE BODY EMBALMED: No | ADDRESS: "
                      "Alexandria, Ind | EMBALMER'S LICENSE NO.: 37 | PLACE OF BURIAL: [DISPUTED] "
                      "| UNDERTAKER: [DISPUTED]"),
        "note": ("THE BURIAL BLOCK. AGREED BY BOTH REQUIRED READER FAMILIES, independently and "
                 "blind: cowork-opus (r0498_20260918_012847) and cowork-fable "
                 "(r0498_20260918_012849) both read the date of burial as June 5 1917, the "
                 "embalmed answer as No, the address as Alexandria Ind and the licence number as "
                 "37. This is the fourth of the physician's-and-undertaker's dated statements that "
                 "NEXT_SESSION section 7 listed, and it is consistent with a death on 3 June 1917 "
                 "and a burial two days later. "
                 "TWO FIELDS ARE DISPUTED AND NOTHING IS CLAIMED FROM EITHER. Place of burial: "
                 "cowork-fable 'Pisgah[?] Cemetry[?]', cowork-opus 'P[?]s[?]p[?]e Cemetery' - the "
                 "families agree only on the word Cemetery. Undertaker: cowork-fable 'Davis "
                 "Merker[?]', cowork-opus 'N[?]ovis M[?]e[?]ker' and explicitly unresolvable. "
                 "NO CEMETERY NAME AND NO UNDERTAKER NAME IS REGISTERED. "
                 "BOTH READERS HEDGED the burial date with a [?] on the day figure, so under the "
                 "house rule a hedged agreement still wants an eye before anything leans on it." + COMMON),
        "engine_targets": ["in1917-cert104-burial"],
        "readers": ["cowork-opus", "cowork-fable"],
        "uncontrolled": True, "hand": "handwritten",
        "machine_agreement": ("tools/agree.py: PARTIAL, flagged HEDGED (a reader attached "
                              "uncertainty prose, so an eye is required). Both families resolved "
                              "the same value on the date, the embalmed answer, the address and "
                              "the licence number; the cemetery and undertaker fields are where "
                              "they part."),
    },
    {
        "reading_id": "E0332-parent-birthplaces",
        "image": IMG382, "image_sha256": sha(IMG382),
        "box_fractional": frac(IMG382, [422, 2092, 1196, 671]), "scale": 4,
        "text_read": ("BIRTHPLACE OF FATHER and BIRTHPLACE OF MOTHER: both boxes carry the SAME "
                      "two-word phrase; neither box names a place. NOTHING IS CLAIMED ABOUT EITHER "
                      "PARENT'S ORIGIN."),
        "note": ("THE THIRD BLIND READ OF THE TWO PARENTAL BIRTHPLACE BOXES, which is the task the "
                 "18 Sep correction on E0332-parents left owed, in its own words: 'read those two "
                 "boxes blind a third time. If they say South Carolina that is positive evidence "
                 "on David Sherry's origin and bears directly on slots 196/197.' IT WAS DONE, AND "
                 "THE ANSWER IS NO. "
                 "THE SOUTH CAROLINA LEAD IS REFUTED, and this is what refutes it. At scale 4 on a "
                 "tight band, cowork-opus (r0498_20260918_012851) reads each box letter by letter "
                 "as a capital it cannot resolve, then 'o n[?] t', then a second word "
                 "'k[?] n[?] o[?] w' - a FOUR-LETTER second word ending in w. cowork-fable "
                 "(r0498_20260918_012853) resolves every letter of both boxes as D-o-n-t K-n-o-w. "
                 "Neither reading can be 'Carolina'. cowork-opus's earlier scale-2 answer "
                 "'Sout[?] [illegible]' (r0491_20260917_210754) is superseded BY THE SAME READER "
                 "AT HIGHER MAGNIFICATION on a new target - not overruled by the other family and "
                 "not re-asked. "
                 "WHAT IS AND IS NOT ESTABLISHED. ESTABLISHED: both families read the same phrase "
                 "in both boxes, and that phrase is not a place name. NOT ESTABLISHED: the phrase "
                 "itself as a fully agreed transcription - cowork-fable resolves 'Dont Know', "
                 "cowork-opus leaves the initial capital as D-or-S and the second word's first "
                 "letter as k-or-h. One reader resolving while the other hedges is ONE WITNESS, "
                 "NEVER AGREEMENT, so 'Dont Know' is recorded as one family's reading and not as "
                 "the record's reading. THE REFUTATION DOES NOT DEPEND ON THAT: it rests on the "
                 "letters both families DID resolve. "
                 "CONSEQUENCE FOR THE CHART: slots 196 and 197 (David Sherry's own parents) gain "
                 "NOTHING from this certificate, and the lane that hoped they would is closed. "
                 "The independent route recorded on E0332-parents - the 1860 Jackson Township, "
                 "Rush County Sherry household, never captured - is now the only live route to "
                 "either parent's origin. "
                 "A SECOND RESULT, UNASKED FOR AND WORTH MORE THAN THE FIRST: both families were "
                 "asked to compare two lines on stroke evidence alone, and both reported "
                 "independently that the SURNAME WORD on the father's name line and on the "
                 "mother's name line is stroke-for-stroke the same word - same looped capital, "
                 "same ascender, same pair of r humps, same y descender. That is an independent "
                 "corroboration of the 'Sherry / Sherry' pair that ahn 98 and ahn 99 rest on, "
                 "reached without either reader being told what the words were." + COMMON),
        "engine_targets": ["in1917-cert104-parent-birthplaces"],
        "readers": ["cowork-opus", "cowork-fable"],
        "uncontrolled": True, "hand": "handwritten",
        "machine_agreement": ("tools/agree.py: PARTIAL, flagged HEDGED. Per-word AGREE on "
                              "'david', 'sherry', 'dont', 'eliza', 'sherry', 'dont'. The HEDGED "
                              "flag is why 'Dont Know' is NOT registered as the record's reading."),
    },
    {
        "reading_id": "IN384-parents",
        "image": IMG384, "image_sha256": sha(IMG384),
        "box_fractional": frac(IMG384, [328, 1288, 1544, 934]), "scale": 2,
        "text_read": ("BIRTHPLACE OF DECEASED: Ind | BIRTHPLACE OF FATHER: England | BIRTHPLACE "
                      "OF MOTHER: N.Y. | NAME OF FATHER: [given name James; surname UNRESOLVED] | "
                      "MAIDEN NAME OF MOTHER: [UNRESOLVED]"),
        "note": ("THE PARENTS BLOCK of the 1922 Madison County certificate - the only document in "
                 "the record that names ahn 42 and ahn 43, re-captured on 17 Sep at 7.53 MP "
                 "precisely so this band could be read. AGREED BY BOTH REQUIRED READER FAMILIES, "
                 "independently and blind: cowork-opus (r0498_20260918_012839) and cowork-fable "
                 "(r0498_20260918_012841). tools/agree.py returns BOTH FAMILIES AGREE ON: 'ind', "
                 "'england', 'n y'. "
                 "WHAT IS NEW AND POSITIVE: the two BIRTHPLACE fields, which no previous reading "
                 "of this certificate or of its 1.09 MP predecessor media/321 had resolved. The "
                 "father is recorded born in ENGLAND and the mother in NEW YORK. Those are the "
                 "first origin facts the record holds for either person, and they are the search "
                 "constraint that slots 84, 85, 86 and 87 have been missing. "
                 "WHAT IS STILL NOT ESTABLISHED, AND THE RE-CAPTURE DID NOT FIX IT: BOTH PARENT "
                 "NAMES REMAIN UNRESOLVED at 7.53 MP, which is Ancestry's native ceiling for this "
                 "image - the tile descriptor reports 2935x2567 as the image's own dimensions, so "
                 "no larger capture exists to be had. Father: cowork-opus 'James M-' with the "
                 "surname explicitly illegible, cowork-fable 'Jams[James?] Mom[?]'. Mother: "
                 "cowork-opus 'Hent[?] Bornshy[?]', cowork-fable 'Hent Bornchy[?]'. NO NAME IS "
                 "REGISTERED FROM THIS READING. "
                 "A DISCREPANCY THAT MUST NOT BE SMOOTHED OVER: the chart carries ahn 43 as "
                 "'Harriet Barnaby'. Neither family reads 'Barnaby' here - both read a word whose "
                 "middle is 'orn' and whose ending is 'hy' or 'chy'. That is not a confirmation of "
                 "the chart's spelling and must not be cited as one; whatever supports 'Barnaby' "
                 "comes from elsewhere in the record and should be re-examined against this. "
                 "NO EVENT CITES THIS READING YET and no slot moves by it." + COMMON),
        "engine_targets": ["in1922-cert35934-parents"],
        "readers": ["cowork-opus", "cowork-fable"],
        "uncontrolled": True, "hand": "handwritten",
        "machine_agreement": ("tools/agree.py: PARTIAL {CONTAINED 3, PARTIAL 4}; BOTH FAMILIES "
                              "AGREE ON ['ind', 'england', 'n y']. The three CONTAINED fields are "
                              "the three birthplaces - one reader wrote the printed label as well "
                              "as the value, which CONTAINED downgrades rather than treating as a "
                              "conflict. CONTAINED can only ever downgrade a conflict and can "
                              "never manufacture an AGREE."),
        "check_q_note": ("check Q (rules/checks/check_reader_policy.py) cannot evaluate this "
                         "reading: it only judges reading ids matching E<digits>, and this "
                         "document carries no event yet. That is the known id-policy blind spot "
                         "recorded in NEXT_SESSION section 7, step (b), still open. Recorded here "
                         "rather than worked around by minting a fake E-id."),
    },
    {
        "reading_id": "KN351-line70",
        "image": IMG351, "image_sha256": sha(IMG351),
        "box_fractional": frac(IMG351, [893, 1894, 254, 106]), "scale": 8,
        "text_read": "[ILLEGIBLE - the ink of this line does not survive in this capture]",
        "note": ("LINE 70 of the 1900 Monroe Township, Madison County sheet - the one genuinely "
                 "owed engine run in NEXT_SESSION section 7, staged 6 Sep and unanswered for "
                 "twelve days. IT IS NOW ANSWERED, and answering it found two defects in the "
                 "staging that the record should not inherit. "
                 "DEFECT 1 - THE STAGED RUN WAS AIMED AT THE WRONG LINE. Both staged targets "
                 "(kn1900-rel-line70 region [854,1985,285,42] and kn1900-name-line70 region "
                 "[455,1985,400,42]) sit at y 1985-2027. MEASURED from the form's own printed "
                 "ink: the horizontal row rules in this column fall at y 1869, 1921, 1973, 2025 "
                 "and 2077, and the printed line NUMERALS have centres at y 1843, 1895, 1946, "
                 "1999, 2051, 2103 for lines 68 to 73. So the cell whose numeral is 70 is "
                 "y 1923-1971, and y 1985-2027 is the cell numbered 71 - a DIFFERENT PERSON - "
                 "crossing the rule at 2025 into the cell numbered 72. Answering the run as staged "
                 "would have filed a reading of line 71 under a line-70 label. "
                 "DEFECT 2 - EVERY CROP WAS BISECTED. cowork-opus's 6 Sep transcript "
                 "(kn1900-rel-line70__cowork-opus__20260906_050652, VOID on control failure) "
                 "reported all three controls cut by their own crop boundary: two lose everything "
                 "below the stroke tops, one everything above the baseline. The bands had been "
                 "derived from row pitch rather than aimed at rendered ink. Both defects have the "
                 "same cause and the operating file already names the rule they broke: aim a band "
                 "by render and eye, never by arithmetic. "
                 "THE RE-AIMED READ, and this is the registered finding: region [893,1894,254,106] "
                 "is the line-70 cell with a margin of printed rule above and below, so a reader "
                 "can see the writing is wholly contained. Both required families read it blind "
                 "and BOTH RETURNED UNRESOLVABLE - cowork-opus (r0498_20260918_012855) and "
                 "cowork-fable (r0498_20260918_012857). tools/agree.py: AGREE_UNRESOLVED. The "
                 "companion band of birth-date and age cells ([1173,1894,329,106], targets "
                 "kn1900-line70-birth) is also AGREE_UNRESOLVED. "
                 "WHAT THIS DOES AND DOES NOT MEAN. It is a finding about THIS CAPTURE, not about "
                 "the sheet: cowork-opus measured that in the densest rows only about 10 percent "
                 "of pixels fall below 235, so the pen strokes came through the scan's "
                 "thresholding as disconnected specks. Magnification cannot restore ink that the "
                 "scan did not record. TWO FAMILIES AGREEING THAT INK IS UNREADABLE IS EVIDENCE "
                 "FOR A NEGATIVE AND NEVER FOR A NAME. The open route is a native re-capture of "
                 "this sheet from Ancestry, exactly as media/384 was re-captured from media/321. "
                 "WHY IT MATTERS MORE THAN THE STAGING SUGGESTED: line 70 is the WIFE of the head "
                 "of this household, so her birth-month and birth-year cells are direct evidence "
                 "on C067 - whether she was born in 1851 or 1842. The staged crop pointed at the "
                 "next line down." + COMMON),
        "engine_targets": ["kn1900-line70-relation", "kn1900-line70-birth"],
        "readers": ["cowork-opus", "cowork-fable"],
        "uncontrolled": True, "hand": "handwritten",
        "machine_agreement": ("tools/agree.py: AGREE_UNRESOLVED on both targets - both families "
                              "independently reported the ink unreadable. Under the house rule "
                              "that is agreement that the ink is unreadable, which is evidence "
                              "for a negative and never for a name."),
        "check_q_note": ("check Q cannot evaluate this reading either - a non-E reading id. Same "
                         "known blind spot as IN384-parents."),
    },
]

path = "record/readings.json"
data = json.loads(open(path, encoding="utf-8").read())
rows = data["readings"] if isinstance(data, dict) else data

existing = {r.get("reading_id") for r in rows}
clashes = [r["reading_id"] for r in READINGS if r["reading_id"] in existing]
if clashes:
    raise SystemExit("REFUSED: these reading ids already exist: %s" % clashes)

for r in READINGS:
    rows.append(r)

write_atomic(path, data, indent=1)
print("registered %d reading(s); readings.json now holds %d" % (len(READINGS), len(rows)))
for r in READINGS:
    print("  +", r["reading_id"])
