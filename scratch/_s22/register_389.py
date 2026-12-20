"""Register the fifth certificate - DOCUMENT ONLY, nothing claimed from the hand."""
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from atomic_json import write_atomic  # noqa: E402
from PIL import Image  # noqa: E402

SRC = ROOT / "record" / "sources.json"
CAP = ROOT / "scratch" / "_s22" / "cert_1933_delaware.jpg"
NAME = "389_1933_death_certificate_Delaware_Co_Harrison_Twp_reg20238.jpg"
TREES = [ROOT / "deploy" / "main", ROOT / "deploy" / "share", ROOT / "snap" / "main"]

rows = json.loads(SRC.read_text(encoding="utf-8"))
if any(r["id"] == "media/" + NAME for r in rows):
    sys.exit("REFUSE: already registered")

im = Image.open(CAP)
w, h = im.size
captured = __import__("datetime").datetime.fromtimestamp(
    CAP.stat().st_mtime).replace(microsecond=0).isoformat()

for tree in TREES:
    (tree / "media").mkdir(parents=True, exist_ok=True)
    shutil.copy2(CAP, tree / "media" / NAME)
    (tree / "mediacat").mkdir(parents=True, exist_ok=True)
    th = im.copy()
    th.thumbnail((400, 400), Image.LANCZOS)
    th.convert("RGB").save(tree / "mediacat" / "389_t.jpg", quality=88)

rows.append({
    "id": "media/" + NAME,
    "image": "media/" + NAME,
    "thumb": "mediacat/389_t.jpg",
    "on_server": True,
    "route_id": "RT0041",
    "captured": captured,
    "hand": "mixed",
    "caption": (
        "INDIANA STATE BOARD OF HEALTH, CERTIFICATE OF DEATH (CORONER'S), Delaware "
        "County, Harrison Township, Local No. 100289, Registered No. 20238, filed "
        "August 1933; Indiana Archives and Records Administration, served through "
        "Ancestry collection 60716 record 4209541. CAPTURED 18 Sep 2026 at native "
        "tile resolution %dx%d (%.2f MP) from 30 of 30 tiles via the research "
        "browser signed in to Ancestry (scratch/anc_capture.py), under route RT0041 "
        "written BEFORE the viewer was opened (check P order verified). The tile "
        "descriptor reports these dimensions as the image's own, so that is the "
        "holder's ceiling. "
        "|| THE FIFTH OF FIVE. Four certificates were captured earlier the same day "
        "on the same search key - people already on the chart, both parents missing, "
        "who died in Indiana after the state began requiring certificates in 1899. "
        "This one was MISSED on the first pass, and the reason is worth recording: "
        "the first search read only the top three rows of a twenty-row result page "
        "and concluded 'not found'. She was further down it. Stopping at the first "
        "plausible stopping point is a failure this project has logged before. "
        "|| WHY SHE WAS HARD TO NAME: she was widowed in 1919 and remarried, so by "
        "1933 she is indexed under a married surname the record had never written "
        "down. She was found by searching for the SHAPE instead of the name - that "
        "surname with a birth year near the chart's, then reading every row. "
        "|| THE FORM'S ENTRIES ARE MIXED: the full name and residence lines are "
        "TYPEWRITTEN; everything else - sex, colour, marital status, husband, date of "
        "birth, age, both parent rows, informant, burial - is cursive pen. The pen "
        "portions go to two blind reader families (check Q) and nothing from them is "
        "quoted here. `people` is deliberately EMPTY pending those reads."
        % (w, h, w * h / 1e6)),
    "transcription": (
        "[TYPEWRITTEN ENTRIES AND PRINTED TEXT ONLY] [printed] PLACE OF DEATH / "
        "County of [typed] Delaware / Township of [typed] Harrison / Town of ____ or "
        "City of ____ / No. [typed] R.R. #3 Gaston, Indiana / [printed] INDIANA "
        "STATE BOARD OF HEALTH / CERTIFICATE OF DEATH / (CORONER'S) / PUNCHED 1 / "
        "Local No. [printed] 100289 / Registered No. [printed] 20238 / [printed] "
        "Length of residence in city or town where death occurred ____ yrs. ____ "
        "mos. ____ ds. How long in U.S. if of foreign birth? ____ / FULL NAME "
        "[typed] Mattie Chapman / Residence: No. [typed] R.R. #3 Gaston, Indiana "
        "(Usual place of abode) / [printed] PERSONAL AND STATISTICAL PARTICULARS / "
        "SEX / COLOR OR RACE / Single, Married, Widowed or Divorced (write the word) "
        "/ NAME OF HUSBAND OR WIFE (of deceased) / DATE OF BIRTH (of deceased) / AGE "
        "____ years ____ months ____ days / If LESS than 1 day, ____ hrs. or ____ "
        "min. / OCCUPATION: Trade, profession, or particular kind of work done, as "
        "spinner, sawyer, bookkeeper, etc. / Industry or business in which work was "
        "done, as silk mill, saw mill, bank, etc. / Date deceased last worked at this "
        "occupation / Total time (years) spent / BIRTHPLACE (State or country) / "
        "FATHER: NAME / BIRTHPLACE (State or country) / MOTHER: MAIDEN NAME / "
        "BIRTHPLACE (State or country) / INFORMANT / (Address) / PLACE OF BURIAL OR "
        "REMOVAL / Date / UNDERTAKER / ADDRESS / WAS THE BODY EMBALMED? / EMBALMER'S "
        "LICENSE NO. / [printed, left margin] N.B. - Every item of information "
        "should be carefully supplied. AGE should be stated EXACTLY. PHYSICIANS "
        "should state CAUSE OF DEATH in plain terms, so that it may be properly "
        "classified. The 'Special Information' for persons dying away from home "
        "should be given in every instance. PLACE OF DEATH MEANS WHERE PERSON "
        "ACTUALLY DIED, NOT WHERE HE LIVED. / [printed, right column] CORONER'S "
        "CERTIFICATE OF DEATH / DATE OF DEATH (Month) (Day) (Year) / I HEREBY "
        "CERTIFY, that I took charge of the remains described above, held an "
        "(inquest, autopsy or inquiry) thereon and from the evidence obtained by said "
        "____ find that said deceased came to ____ death on the day stated above, at "
        "____ M. The principal cause of death and related causes of importance were "
        "as follows: / Other contributory causes of importance / Name of operation "
        "____ Date of ____ / What test confirmed diagnosis? ____ Was there an "
        "autopsy? ____ / If death was due to external causes (violence) fill in also "
        "the following: Accident, suicide, or homicide? ____ Date of injury ____ / "
        "Where did injury occur? (Specify city or town, county and State) / Specify "
        "whether injury occurred in industry, in home, or in public place. / Manner "
        "of injury ____ Nature of injury ____ / Was disease or injury in any way "
        "related to occupation of deceased? ____ / (Signed) ____ Coroner or "
        "Coroner's Physician ____ (Address) ____ / S. G. JUMP, M.D. Health "
        "Commissioner, Health Officer or Deputy / [stamped] AUG 4 1933"),
    "transcription_note": (
        "TYPEWRITTEN AND PRINTED TEXT ONLY, which record/policy.json readers permits "
        "the orchestrator to read at magnification with an OCR cross-check. Every "
        "OTHER entry on this certificate is cursive pen - including both parent rows, "
        "the husband's name, the date of birth, the age and the informant - and check "
        "Q sends handwriting to two blind reader families. Those reads are staged in "
        "the same session as this registration; until they are filed, no handwritten "
        "content is quoted and `people` stays empty."),
    "people": [],
})

write_atomic(SRC, rows)
print("registered media/%s" % NAME)
print("  route=RT0041 captured=%s dims=%dx%d sha16=%s"
      % (captured, w, h, hashlib.sha256(CAP.read_bytes()).hexdigest()[:16]))
print("  placed in all three media trees with a catalogue thumbnail")
print("  sources.json now holds", len(rows))
