"""Register media 382 in record/sources.json -- DOCUMENT ONLY, no reading claimed.

WHAT THIS DOES AND DOES NOT DO, because the distinction is the whole point.
It registers a captured IMAGE with its route and capture time (check P), its
repository and citation, and a transcription of the form's PRINTED text, which
record/policy.json lets the orchestrator read at magnification with the OCR
cross-check and which needs no engine target.

It claims NOTHING from the handwriting. Every entry on this certificate --
every name, date and place -- is cursive pen; only the field labels are
printed. Check Q sends handwriting to two blind reader families, and
cowork-fable is out of usage credits tonight, so no handwritten content here is
certified, no event is created, no person is linked, and `people` is empty. The
identification of the decedent itself rests on those handwritten fields, so
asserting `people` would be asserting the very thing that is not yet read.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from atomic_json import write_atomic  # noqa: E402

SRC = ROOT / "record" / "sources.json"
NAME = "382_1917_death_certificate_Randolph_Co_Nettle_Creek_Twp_reg104.jpg"

entry = {
    "id": f"media/{NAME}",
    "image": f"media/{NAME}",
    "thumb": "mediacat/382_t.jpg",
    "on_server": True,
    "route_id": "RT0033",
    "captured": "2026-09-17T01:45:10",
    "hand": "mixed",
    "caption": (
        "CAPTURED 17 Sep 2026 01:45 ET at native resolution 3991x3271 from 56 "
        "of 56 tiles (research browser signed in to Ancestry; "
        "scratch/anc_capture.py) under route RT0033, written 17 Sep 2026 "
        "01:44:04 ET, BEFORE the viewer was opened (check P). INDIANA STATE "
        "BOARD OF HEALTH, CERTIFICATE OF DEATH, Randolph County, Nettle Creek "
        "Township, Registered No. 104, sheet 213, filed 1917. "
        "|| NOTHING ON THIS PAGE IS CERTIFIED AND NO SLOT IS CLOSED BY IT. The "
        "form's LABELS are printed; every ENTRY on it -- names, dates, places, "
        "cause of death, informant -- is cursive pen. record/policy.json sends "
        "handwriting to two blind reader families and cowork-fable is out of "
        "usage credits, so the handwritten content has NOT been read through "
        "the gate, is not transcribed below, and supports no event, no "
        "identity block and no link. `people` is deliberately EMPTY: the "
        "identification of the decedent rests on those same handwritten "
        "fields, so naming anyone here would assert the thing that has not "
        "been read. "
        "|| WHY IT WAS CAPTURED, stated as the route and not as a finding: "
        "Indiana has required statewide death certificates since 1899 and this "
        "form carries printed fields for the FATHER and the MOTHER of the "
        "decedent, so a certificate names both parents FOR THE PERSON "
        "THEMSELVES -- which is what slots 98 and 99 require and what a census "
        "or an index can never give. The Ancestry INDEX entry for this "
        "certificate (a finding aid, never the finding) lists relatives David, "
        "Eliza and Joseph. "
        "|| LEAD ONLY, MUST NOT MOVE THE CHART: at magnification the "
        "orchestrator reads the parentage block as a father and a mother "
        "sharing one surname, with 'dont know' entered for both of their "
        "birthplaces, and the decedent's own birthplace as an Indiana county. "
        "That is an UNCERTIFIED orchestrator read of handwriting, recorded so "
        "the next session knows what it is looking at; it is not evidence and "
        "it is not quotable. The blind two-family read is owed and is the only "
        "thing that can turn it into evidence. "
        "|| IT BEARS ON C067, which is why it was worth capturing tonight even "
        "unread. C067 turns on whether the 1880 Union Township, Rush County "
        "household on image 381 is this family: that sheet gives the wife as "
        "28 in June 1880, i.e. born about 1851-52, while the 1900 Monroe "
        "Township sheet (image 351) was read as April 1842. This certificate's "
        "handwritten birth-date field, once certified, speaks directly to that "
        "disagreement. Nothing is concluded here."),
    "repository": (
        "Indiana Archives and Records Administration, Indiana death "
        "certificates; accessed through Ancestry collection 60716 'Indiana, "
        "U.S., Death Certificates, 1899-2017', image 44494_350761-01501. "
        "Captured by tile assembly at native resolution (56 of 56 tiles, "
        "3991x3271) through the research browser's signed-in Ancestry "
        "session, scratch/anc_capture.py."),
    "citation": (
        "Indiana State Board of Health, certificate of death, Randolph County, "
        "Nettle Creek Township, registered no. 104, sheet 213 (1917); Indiana "
        "Archives and Records Administration; digital image, Ancestry "
        "collection 60716, image 44494_350761-01501."),
    "transcription": (
        "[printed form text only; the handwritten entries are NOT transcribed "
        "-- see transcription_note] PLACE OF DEATH / County of / Township of / "
        "Town of / City of / No. ... St.: ... Ward / (If death occurred in a "
        "Hospital or Institution, give its NAME instead of street and number.) "
        "/ Indiana State Board of Health / CERTIFICATE OF DEATH / Registered "
        "No. / FULL NAME / PERSONAL AND STATISTICAL PARTICULARS / COLOR OR "
        "RACE / SINGLE, MARRIED, WIDOWED OR DIVORCED / IF LESS than 1 day, "
        "... hrs. or ... min.? / TO THE BEST OF MY KNOWLEDGE / Informant / "
        "Address / MEDICAL CERTIFICATE OF DEATH / DATE OF DEATH / Month ... "
        "Day ... Year / I HEREBY CERTIFY, That I attended deceased from ... "
        "to ... that I last saw h... alive on ... and that death occurred, on "
        "the date stated above, at ... M. / The CAUSE OF DEATH was as follows: "
        "/ Contributory (SECONDARY) / Duration ... yrs. ... mos. ... ds. / "
        "Signed ... M.D. ... Address / *State the DISEASE CAUSING DEATH, or, "
        "in deaths from VIOLENT CAUSES, state (1) MEANS OF INJURY, and (2) "
        "whether ACCIDENTAL, SUICIDAL or HOMICIDAL. / LENGTH OF RESIDENCE "
        "(FOR HOSPITALS, INSTITUTIONS, TRANSIENTS, OR RECENT RESIDENTS) / At "
        "place of death ... yrs. ... mos. ... ds. / In the State ... yrs. ... "
        "mos. ... ds. / Where was disease contracted, if not at place of "
        "death? / Former or Usual Residence / PLACE OF BURIAL OR REMOVAL / "
        "DATE OF BURIAL / UNDERTAKER / WAS THE BODY EMBALMED? / ADDRESS / "
        "EMBALMER'S LICENSE No. / [left margin, printed instructions to the "
        "certifying physician, partly cropped by the scan] ... spinal "
        "meningitis; Diphtheria (avoid use of 'Croup'); Typhoid fever (never "
        "report 'Typho-malarial fever'); Lobar pneumonia, Broncho-pneumonia "
        "('Pneumonia,' unqualified, is indefinite); Tuberculosis of lungs, "
        "meninges, peritoneum, etc.; Carcinoma, Sarcoma, etc., of ... / [and "
        "the printed notice that no human body may be buried or removed until "
        "a permit has been received from a health officer, and that the "
        "certificate must be completely and accurately filled out in unfading "
        "ink or indelible pencil] / [sheet number, printed] 213"),
    "transcription_note": (
        "PRINTED TEXT ONLY, and that is a gate decision rather than an "
        "omission of convenience. record/policy.json readers says typed and "
        "printed text is read by the orchestrator at magnification with the "
        "OCR cross-check and needs no engine target; handwriting needs one "
        "cowork-opus AND one cowork-fable blind reading (check Q). Every "
        "entry on this certificate is handwritten and cowork-fable is out of "
        "usage credits, so the entries are left untranscribed rather than "
        "transcribed uncertified. The printed text above was read at "
        "magnification and cross-checked against the laptop's tesseract on "
        "the registered file, which returned 'PLACE OF DEATH', 'Indiana State "
        "Board of Health', 'CERTIFICATE OF DEATH', 'Registered No.', "
        "'PERSONAL AND STATISTICAL PARTICULARS', 'MEDICAL CERTIFICATE OF "
        "DEATH', 'WIDOWED OR DIVORCED', 'The CAUSE OF DEATH was as follows:', "
        "'Address' and the sheet number 213, and -- as expected -- returned "
        "nothing usable from the cursive."),
    "transcription_omitted_reason": (
        "The handwritten entries are omitted pending a blind two-family "
        "reading. cowork-fable returned HTTP 429 'You're out of usage "
        "credits' on the reader's exact flag set at 01:36 ET on 17 Sep 2026, "
        "routing verified anthropic-direct on env and file first, so check Q "
        "cannot be satisfied and no handwritten content may be quoted from "
        "this page."),
    "people": [],
}

rows = json.loads(SRC.read_text(encoding="utf-8"))
if any(r["id"] == entry["id"] for r in rows):
    sys.exit("REFUSE: media 382 is already registered; not duplicating it.")
before = len(rows)
rows.append(entry)
write_atomic(SRC, rows)
print(f"sources.json: {before} -> {len(rows)}")
print("registered:", entry["id"])
print("route_id:", entry["route_id"], " captured:", entry["captured"],
      " hand:", entry["hand"], " people:", entry["people"])
