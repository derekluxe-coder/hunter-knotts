"""Register the four certificates captured 18 Sep 2026 -- DOCUMENTS ONLY.

WHAT THIS DOES: places each capture in all three media trees, builds a thumbnail,
and appends a sources.json entry carrying its route_id and capture time (check P),
its repository and citation, and an honest statement of what has and has not been
read from it.

WHAT IT DOES NOT DO: it claims no handwritten content, creates no event, links no
person and closes no slot. Three of the four are cursive throughout and go to two
blind reader families before anything on them is quoted. `people` stays EMPTY on
those three for the reason media/382 recorded: the identification of the decedent
rests on the same handwriting, so naming anyone would assert the thing not yet read.

The fourth is different IN KIND and the difference is a policy decision, not a
convenience: every entry on it is TYPEWRITER TYPE, and record/policy.json readers
says typed and printed text is read by the orchestrator at magnification with the
OCR cross-check and needs no engine target. That reading is recorded below with the
cross-check verbatim, INCLUDING the OCR's errors, and it is additionally being sent
to both reader families as corroboration the policy does not require.
"""
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from atomic_json import write_atomic  # noqa: E402

from PIL import Image  # noqa: E402

SRC = ROOT / "record" / "sources.json"
S22 = ROOT / "scratch" / "_s22"
TREES = [ROOT / "deploy" / "main", ROOT / "deploy" / "share", ROOT / "snap" / "main"]

CAP = "2026-09-18T17:2"  # filled per-file from mtime below

ITEMS = [
    {
        "n": "385",
        "src": S22 / "cert_1919_madison.jpg",
        "name": "385_1919_death_certificate_Madison_Co_Monroe_Twp_reg61_no10483.jpg",
        "route": "RT0039",
        "hand": "typed",
        "caption": (
            "INDIANA STATE BOARD OF HEALTH, CERTIFICATE OF DEATH, No. 10483, "
            "Madison County, Monroe Township, Registered No. 61, filed March 1919; "
            "Indiana Archives and Records Administration, Death Certificates "
            "1899-2011, Year 1919, Roll 06, served through Ancestry collection "
            "60716 record 4412431. CAPTURED 18 Sep 2026 at native tile resolution "
            "4189x3131 (13.12 MP) from 63 of 63 tiles via the research browser "
            "signed in to Ancestry (scratch/anc_capture.py), under route RT0039 "
            "written BEFORE the viewer was opened (check P order verified). The "
            "tile descriptor reports the image's own dimensions as 4189x3131, so "
            "that is the holder's ceiling and there is no more to chase. "
            "|| THIS CERTIFICATE IS TYPEWRITTEN, which is why it is treated "
            "differently from the three captured beside it. Every entry -- names, "
            "dates, places, occupation, cause -- is machine type; only the "
            "attending physician's signature, the certifying dates and the cause "
            "of death are pen. record/policy.json readers: typed and printed text "
            "is read by the orchestrator at magnification with the OCR "
            "cross-check and needs no engine target. "
            "|| WHY IT WAS CAPTURED, stated as the route and not as a finding: an "
            "Indiana death certificate carries printed fields for the FATHER and "
            "the MOTHER of the decedent, so it names both parents FOR THE PERSON "
            "THEMSELVES, which is what an empty pair of parent slots requires and "
            "what a census, an index or a memorial site can never give."),
        "transcription": (
            "[printed] PLACE OF DEATH / County of [typed] Madison / Township of "
            "[typed] Monroe / Town of ____ or City of ____ / [printed] Indiana "
            "State Board of Health / CERTIFICATE OF DEATH / [printed no.] 10483 / "
            "Registered No. [typed] 61 / FULL NAME [typed] Eli Hatton / "
            "[printed] PERSONAL AND STATISTICAL PARTICULARS / SEX [typed] Male / "
            "COLOR OR RACE [typed] White / SINGLE, MARRIED, WIDOWED OR DIVORCED "
            "[typed] Married / NAME OF HUSBAND OR WIFE [typed] Mattie Ray Hatton / "
            "DATE OF BIRTH [typed] Oct. 20th. 1855 / AGE [typed] 63 years 4 months "
            "18 days / OCCUPATION [typed] Farmer / BIRTHPLACE OF DECEASED [typed] "
            "Indiana / NAME OF FATHER [typed] Jacob Hatton / BIRTHPLACE OF FATHER "
            "[typed] Ind. / MAIDEN NAME OF MOTHER [typed] Jane Stanley / "
            "BIRTHPLACE OF MOTHER [typed] Ind. / (INFORMANT) [typed] Mrs. Eli "
            "Hatton / (Address) [typed] Alexandria Ind. / "
            "[printed] MEDICAL CERTIFICATE OF DEATH / DATE OF DEATH [typed] March "
            "8th. 19[pen]19 / [pen] I HEREBY CERTIFY, that I attended deceased "
            "from Feb 23 1919 to Mar 6 1919, that I last saw h__ alive on Mar 6 "
            "1919, and that death occurred, on the date stated above, at 3[?] P M. "
            "/ The CAUSE OF DEATH was as follows: [pen] Chronic nephritis "
            "(Duration) 1 [yrs] / (Signed) [pen signature, not resolved] M.D. / "
            "[pen] March 9th., 1919 (Address) [typed] Alexandria Ind. / "
            "PLACE OF BURIAL OR REMOVAL [typed] Park View Cemetery Alexandria Ind. "
            "/ DATE OF BURIAL [typed] Mar. 10-19 / UNDERTAKER [typed] Davis and "
            "Merker / ADDRESS [typed] Alexandria Ind. / WAS THE BODY EMBALMED "
            "[typed] Yes / EMBALMER'S LICENSE NO. [typed] 34"),
        "transcription_note": (
            "TYPED ENTRIES read by the orchestrator at magnification (5x on the "
            "two parent-name cells, 1.6x on the whole parents band) per "
            "record/policy.json readers, and cross-checked against the laptop's "
            "tesseract THROUGH A CONTROL IN THE SAME RUN as rule 24 requires: the "
            "control crop of the printed header returned 'indiana State Board of "
            "Hea', which is correct, so the engine was working on this path before "
            "its output was used. On the target cells tesseract returned 'Jane "
            "Stanley' EXACTLY (psm 6) for the mother, and for the father 'Jaeob "
            "Hatton' (psm 13), 'Jaeob Hatta.' (psm 6) and 'Jaeob Hat tor' (psm 7). "
            "THE OCR ERRORS ARE REPORTED RATHER THAN TIDIED AWAY: tesseract reads "
            "this typeface's c as e where the bowl has inked up, and the final n "
            "of the surname variously as n, x, r or a period. At 5x the third "
            "letter of the given name is an open-sided c and the surname's last "
            "letter is an n whose right leg is partly blotted. The reading is "
            "Jacob Hatton. THE PEN PORTIONS ARE NOT CERTIFIED: the physician's "
            "signature is left unresolved rather than guessed. "
            "|| ADDITIONALLY, AND BEYOND WHAT POLICY REQUIRES, the parents band is "
            "also being sent to both blind reader families, because this reading "
            "is about to extend the chart by two people and the project's own "
            "history is that overstated readings survive when nothing independent "
            "looks at them."),
        "people": [],
    },
    {
        "n": "386",
        "src": S22 / "cert_1906_enos.jpg",
        "name": "386_1906_death_certificate_Delaware_Co_Harrison_Twp_rec268.jpg",
        "route": "RT0037",
        "hand": "mixed",
        "caption": (
            "INDIANA STATE BOARD OF HEALTH, CERTIFICATE OF DEATH, Record Number "
            "268, Delaware County, Harrison Township, filed April 1906; Indiana "
            "Archives and Records Administration, served through Ancestry "
            "collection 60716 record 833527. CAPTURED 18 Sep 2026 at native tile "
            "resolution 4059x3019 (12.25 MP) from 48 of 48 tiles via the research "
            "browser signed in to Ancestry (scratch/anc_capture.py), under route "
            "RT0037 written BEFORE the viewer was opened (check P order verified). "
            "|| NOTHING HANDWRITTEN ON THIS PAGE IS CERTIFIED AND NO SLOT IS "
            "CLOSED BY IT. The form's LABELS are printed; every ENTRY is cursive "
            "pen. Handwriting goes to one cowork-opus AND one cowork-fable blind "
            "reading (check Q), so no handwritten content is quoted here and "
            "`people` is deliberately EMPTY -- the identification of the decedent "
            "rests on those same handwritten fields. "
            "|| THE ANCESTRY INDEX FOR THIS CERTIFICATE IS DEMONSTRABLY GARBLED "
            "and is recorded here as a warning, not as evidence: it gives the age "
            "as 15 where the certificate's age line plainly carries a two-digit "
            "figure beginning with 6, and it gives the birthplace as 'Hinson Ip "
            "Del Colorado', which is its mangling of the place-of-death line. An "
            "index is a finding aid, never the finding. "
            "|| IT IS THE ADJACENT RECORD TO 387, which is registered beside it: "
            "268 and 269 are consecutive entries by the same officer, filed the "
            "same day, for two deaths three days apart in one township."),
        "transcription": (
            "[PRINTED TEXT ONLY] PLACE OF DEATH. / County of ____ / Township of "
            "____ / Town of ____ or / City of ____ / No. ____ St. ____ Ward / "
            "Indiana State Board of Health. / CERTIFICATE OF DEATH. / Record "
            "Number [printed] 268 / (If death occurred in a Hospital or "
            "Institution, give its NAME instead of street and number.) / Full Name "
            "____ / PERSONAL AND STATISTICAL PARTICULARS. / Sex ____ Color ____ / "
            "Single, Married, Widowed or Divorced ____ / Name of Husband or Wife "
            "____ / Date of Birth ____ Month. Day. Year. / Age ____ years ____ "
            "months ____ days. / Occupation ____ / Birthplace ____ (State or "
            "Country.) / Place of Death ____ / Name of Father ____ / Birthplace of "
            "Father ____ (State or Country.) / Maiden Name of Mother ____ / "
            "Birthplace of Mother ____ (State or Country.) / The above stated "
            "personal particulars are true to the best of my knowledge and belief. "
            "/ (INFORMANT) ____ (Address) ____ / MEDICAL CERTIFICATE OF DEATH. / "
            "Date of Death ____ Month. Day. Year. / I HEREBY CERTIFY, That I "
            "attended deceased from ____ to ____, that I last saw h__ alive on "
            "____, and that death occurred, on the date stated above, at ____ "
            "o'clock ____ M. / To the best of my knowledge and belief the cause of "
            "death was as follows: / Chief Cause ____ Duration ____ / Immediate "
            "Cause ____ Duration ____ / (Signed) ____ M.D. / ____ (Address) ____ / "
            "SPECIAL INFORMATION ONLY FOR HOSPITALS, INSTITUTIONS, TRANSIENTS OR "
            "RECENT RESIDENTS. / Former or usual Residence ____ / How long at "
            "Place of death ____ days. / Where was disease contracted if not at "
            "place of death? ____ / Place of Burial or Removal ____ Proposed date "
            "of Burial ____ / Undertaker ____ Address ____ / Filed ____ 190_ ____ "
            "Health Officer or Deputy. (Address) ____ / (IF UNABLE TO ANSWER ANY "
            "OF THE ABOVE QUESTIONS, WRITE 'UNKNOWN.') / [left margin, printed] "
            "SUGGESTIONS TO PHYSICIANS RELATIVE TO STATEMENT OF CAUSES OF DEATH. / "
            "1. Write the name of the disease which caused the death. If the "
            "patient had pulmonary tuberculosis and died from hemorrhage of the "
            "lungs, write pulmonary tuberculosis as the disease causing death and "
            "pulmonary hemorrhage as the immediate cause. / MARGIN RESERVED FOR "
            "BINDING. / Write plainly with unfading ink. This entire original "
            "record, not later than the 4th of each month, must be mailed DIRECT "
            "to State Board of Health, at Indianapolis. / Section 10 of the Health "
            "Law, as Amended by an Act Approved Feb. 7, 1899."),
        "transcription_note": (
            "PRINTED TEXT ONLY, and that is a gate decision rather than an "
            "omission of convenience. Every entry on this certificate is cursive "
            "pen and check Q sends handwriting to two blind reader families, so "
            "the entries are left untranscribed rather than transcribed "
            "uncertified. The blind reads are staged in the same session as this "
            "registration."),
        "people": [],
    },
    {
        "n": "387",
        "src": S22 / "cert_1906_melvina.jpg",
        "name": "387_1906_death_certificate_Delaware_Co_Harrison_Twp_rec269.jpg",
        "route": "RT0038",
        "hand": "mixed",
        "caption": (
            "INDIANA STATE BOARD OF HEALTH, CERTIFICATE OF DEATH, Record Number "
            "269, Delaware County, Harrison Township, filed April 1906; Indiana "
            "Archives and Records Administration, served through Ancestry "
            "collection 60716 record 833528. CAPTURED 18 Sep 2026 at native tile "
            "resolution 4075x3003 (12.24 MP) from 48 of 48 tiles via the research "
            "browser signed in to Ancestry (scratch/anc_capture.py), under route "
            "RT0038 written BEFORE the viewer was opened (check P order verified). "
            "|| NOTHING HANDWRITTEN ON THIS PAGE IS CERTIFIED AND NO SLOT IS "
            "CLOSED BY IT. Labels printed, every entry cursive pen; handwriting "
            "goes to two blind reader families (check Q); `people` is EMPTY. "
            "|| IT IS THE ADJACENT RECORD TO 386: 268 and 269 are consecutive "
            "entries by the same officer, filed the same day. That adjacency is "
            "itself evidence about the pair and is recorded as an observation of "
            "the PRINTED record numbers, which needs no blind read. "
            "|| A TRAP ON THIS PAGE, NAMED IN ADVANCE so no later session walks "
            "into it: the MAIDEN NAME OF MOTHER line appears to end in the same "
            "surname as the NAME OF FATHER line. That is the classic informant "
            "error already documented on media/382, where a mother's maiden-name "
            "blank was filled with her husband's surname. Even a clean two-family "
            "read of that line therefore establishes WHAT IS WRITTEN, not her "
            "birth name."),
        "transcription": (
            "[PRINTED TEXT ONLY -- the form is the same stock as 386; see that "
            "entry's transcription for the full printed text, which is identical "
            "apart from the printed Record Number] Record Number [printed] 269"),
        "transcription_note": (
            "PRINTED TEXT ONLY. Every entry is cursive pen and check Q sends "
            "handwriting to two blind reader families, so the entries are left "
            "untranscribed rather than transcribed uncertified. The blind reads "
            "are staged in the same session as this registration."),
        "people": [],
    },
    {
        "n": "388",
        "src": S22 / "cert_1926_myra.jpg",
        "name": "388_1926_death_certificate_Marion_Co_Indianapolis_reg24395.jpg",
        "route": "RT0040",
        "hand": "mixed",
        "caption": (
            "INDIANA STATE BOARD OF HEALTH, CERTIFICATE OF DEATH, Marion County, "
            "Indianapolis, Registered No. 24395, filed July 1926, death at Robert "
            "W. Long Hospital; Indiana Archives and Records Administration, served "
            "through Ancestry collection 60716 record 3134953. CAPTURED 18 Sep "
            "2026 at native tile resolution 2638x2575 (6.79 MP) from 36 of 36 "
            "tiles via the research browser signed in to Ancestry "
            "(scratch/anc_capture.py), under route RT0040 written BEFORE the "
            "viewer was opened (check P order verified). 6.79 MP is the tile "
            "descriptor's own figure for this image and therefore the holder's "
            "ceiling; it is markedly lower than the other three captured the same "
            "day and that is a property of the filming, not of the capture. "
            "|| NOTHING HANDWRITTEN HERE IS CERTIFIED and `people` is EMPTY. "
            "|| WHY IT IS REGISTERED EVEN THOUGH IT LOOKS LIKE A DEAD END: this "
            "certificate's four PARENTS fields appear to be filled in, in the "
            "clerk's hand, with a word rather than a name. If a blind two-family "
            "read confirms that word, this document does not fill the two parent "
            "slots it was captured for -- it KILLS THIS ROUTE TO THEM, in the "
            "informant's own words, and that is worth registering. A route proved "
            "dead is a result; an unregistered capture is a search nobody can "
            "reproduce. The informant is a hospital employee rather than a family "
            "member, which is the likely reason."),
        "transcription": (
            "[PRINTED TEXT ONLY] PLACE OF DEATH / County of ____ / Township of "
            "____ / Town of ____ or City of ____ / (No. ____ St.; ____ Ward) / (If "
            "death occurred away from USUAL RESIDENCE give facts called for under "
            "'Special Information') / FULL NAME ____ / Indiana State Board of "
            "Health / CERTIFICATE OF DEATH / Registered No. ____ / (If death "
            "occurred in a Hospital or Institution, give its NAME instead of "
            "street and number.) / PERSONAL AND STATISTICAL PARTICULARS / SEX ____ "
            "/ COLOR OR RACE ____ / SINGLE, MARRIED, WIDOWED OR DIVORCED (Write "
            "the word) ____ / NAME OF HUSBAND OR WIFE (of deceased) ____ / DATE OF "
            "BIRTH (of deceased) ____ (Month) (Date) (Year) / AGE ____ years ____ "
            "months ____ ds. / If LESS than 1 day, ____ hrs. or ____ min.? / "
            "OCCUPATION (a) Trade, profession, or particular kind of work ____ (b) "
            "General nature of industry, business, or establishment in which "
            "employed (or employer) ____ / BIRTHPLACE OF DECEASED (State or "
            "country) ____ / PARENTS: NAME OF FATHER ____ / BIRTHPLACE OF FATHER "
            "(State or country) ____ / MAIDEN NAME OF MOTHER ____ / BIRTHPLACE OF "
            "MOTHER (State or country) ____ / THE ABOVE IS TRUE TO THE BEST OF MY "
            "KNOWLEDGE (Informant) ____ (Address) ____ / Filed ____ 19__ ____ Name "
            "and Address of Health Officer or Deputy / MEDICAL CERTIFICATE OF "
            "DEATH / DATE OF DEATH ____ (Month) (Day) (Year) / I HEREBY CERTIFY, "
            "that I attended deceased from ____ to ____, that I last saw h__ alive "
            "on ____, and that death occurred, on the date stated above, at ____ M. "
            "/ The CAUSE OF DEATH was as follows: ____ (Duration) ____ yrs. ____ "
            "mos. ____ ds. / Contributory (Secondary) ____ (Duration) ____ / "
            "(Signed) ____ M.D. / ____ 19__ (Address) ____ / *State the DISEASE "
            "CAUSING DEATH, or, in deaths from VIOLENT CAUSES state (1) MEANS OF "
            "INJURY, and (2) whether ACCIDENTAL, SUICIDAL, or HOMICIDAL / LENGTH "
            "OF RESIDENCE (For Hospitals, Institutions, Transients, or Recent "
            "Residents) At place of death ____ yrs. ____ mos. ____ ds. In the "
            "State ____ / Where was disease contracted, if not at place of death? "
            "____ / Former or Usual Residence ____ / PLACE OF BURIAL OR REMOVAL "
            "____ DATE OF BURIAL ____ / UNDERTAKER ____ WAS THE BODY EMBALMED? "
            "____ / ADDRESS ____ EMBALMER'S LICENSE NO. ____ / [left margin, "
            "printed] CAUSE OF DEATH in plain terms, so that it may be properly "
            "classified. The 'Special Information' for persons dying away from "
            "home should be given in every instance. / CAUSE OF DEATH should be "
            "stated EXACTLY. PHYSICIANS should state"),
        "transcription_note": (
            "PRINTED TEXT ONLY. Every entry is cursive pen and check Q sends "
            "handwriting to two blind reader families, so the entries -- including "
            "the four PARENTS fields this document was captured for -- are left "
            "untranscribed rather than transcribed uncertified. The blind reads "
            "are staged in the same session as this registration."),
        "people": [],
    },
]


def sha16(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]


rows = json.loads(SRC.read_text(encoding="utf-8"))
existing = {r["id"] for r in rows}
added = []

for it in ITEMS:
    mid = "media/" + it["name"]
    if mid in existing:
        print("SKIP (already registered):", mid)
        continue
    if not it["src"].exists():
        sys.exit("REFUSE: capture missing on disk: %s" % it["src"])
    im = Image.open(it["src"])
    w, h = im.size
    captured = __import__("datetime").datetime.fromtimestamp(
        it["src"].stat().st_mtime).replace(microsecond=0).isoformat()

    for tree in TREES:
        (tree / "media").mkdir(parents=True, exist_ok=True)
        shutil.copy2(it["src"], tree / "media" / it["name"])
        (tree / "mediacat").mkdir(parents=True, exist_ok=True)
        th = im.copy()
        th.thumbnail((400, 400), Image.LANCZOS)
        th.convert("RGB").save(tree / "mediacat" / ("%s_t.jpg" % it["n"]), quality=88)

    entry = {
        "id": mid,
        "image": mid,
        "thumb": "mediacat/%s_t.jpg" % it["n"],
        "on_server": True,
        "route_id": it["route"],
        "captured": captured,
        "hand": it["hand"],
        "caption": it["caption"],
        "transcription": it["transcription"],
        "transcription_note": it["transcription_note"],
        "people": it["people"],
    }
    rows.append(entry)
    added.append((mid, it["route"], captured, "%dx%d" % (w, h), sha16(it["src"])))

if added:
    write_atomic(SRC, rows)

print("sources.json now holds", len(rows), "entries")
for mid, route, cap, dims, sh in added:
    print("  registered %-78s route=%s captured=%s dims=%s sha16=%s"
          % (mid, route, cap, dims, sh))
