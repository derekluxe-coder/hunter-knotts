"""Register media/384 — the native re-capture of ahn 21's death certificate.

The read is NOT done and the reason is measured, not asserted: see the caption.
"""
import hashlib
import json
import os
import shutil
import sys

from PIL import Image

sys.path.insert(0, "tools")
from atomic_json import write_atomic  # noqa: E402

SRC = "scratch/s18_mattie_native.jpg"
NAME = "384_1922_death_certificate_Madison_Co_Monroe_Twp_no35934_native.jpg"
REL = "media/" + NAME

im = Image.open(SRC)
im.load()
print("source", im.size, f"{os.path.getsize(SRC)/1e6:.2f} MB")

for tree in ("deploy/main", "deploy/share", "snap/main"):
    shutil.copy2(SRC, f"{tree}/media/{NAME}")
    t = im.copy()
    t.thumbnail((400, 400), Image.LANCZOS)
    t.convert("RGB").save(f"{tree}/mediacat/384_t.jpg", quality=88)

a = hashlib.md5(im.convert("RGB").tobytes()).hexdigest()
for tree in ("deploy/main", "deploy/share", "snap/main"):
    b = hashlib.md5(Image.open(f"{tree}/media/{NAME}").convert("RGB").tobytes()).hexdigest()
    print(f"  decoded-pixel md5 {tree}: {'MATCH' if a == b else 'DIFFER'}")

P = "record/sources.json"
S = json.load(open(P, encoding="utf-8"))
assert not any(isinstance(s, dict) and s.get("image") == REL for s in S)

entry = {
    "id": REL,
    "image": REL,
    "thumb": "mediacat/384_t.jpg",
    "on_server": True,
    "route_id": "RT0034",
    "captured": "2026-09-17T11:50:00",
    "hand": "mixed",
    "caption": (
        "CAPTURED 17 Sep 2026 at native tile resolution 2935x2567 (7.53 MP) from 36 of 36 tiles "
        "via the research browser signed in to Ancestry (scratch/anc_capture.py), under route "
        "RT0034 written 17 Sep 2026 11:48:38 ET, BEFORE the capture (check P order verified). "
        "INDIANA STATE BOARD OF HEALTH, CERTIFICATE OF DEATH, Madison County, Monroe Township, "
        "Alexandria, Registered No. 35934, filed Dec 1922, roll 15. "
        "|| THIS IS A RE-CAPTURE, NOT A NEW DOCUMENT. It is the SAME certificate already "
        "registered as media/321, which is a 1115x981 viewer screenshot (1.09 MP) carrying no "
        "route_id and no captured timestamp. This copy has 6.89x the pixels. media/321 is NOT "
        "overwritten and is NOT superseded in the record until a certified read replaces its "
        "transcription; both copies stand, and this one is the one to read from. The tile "
        "descriptor reports the image's own dimensions as 2935x2567, so 7.53 MP is Ancestry's "
        "native ceiling for it and no larger capture exists to be had. "
        "|| WHY IT WAS RE-CAPTURED: media/321's registered transcription leaves BOTH parent "
        "fields unresolved -- 'NAME OF FATHER James Mo[?]' and 'MAIDEN NAME OF MOTHER Hen[?]t "
        "B[a/o]rn[e/a][?]y' -- and both required reader families had passed their controls on it "
        "and still could not resolve them. This certificate is the only document in the record "
        "that names ahn 42 and ahn 43, and their own names are the prerequisite for ever "
        "searching slots 84, 85, 86 and 87: a parent cannot be sought for a person whose name "
        "the record cannot state. "
        "|| NOTHING HERE IS CERTIFIED AND NO SLOT MOVES BY IT. The form's LABELS are printed; "
        "every ENTRY is cursive. The blind two-family read is OWED and was deliberately NOT run, "
        "because this sheet cannot supply a valid control card and that is now measured rather "
        "than argued -- six candidates were cut and all six rejected: "
        "(1) a whole-page clearance sweep returned 36 tokens and EVERY high-clearance one is "
        "PRINTED FORM TYPE ('Registered', 'CAUSE', 'DEATH', 'Town', 'Township', 'follows:') -- "
        "printed type calibrates nothing about a clerk's cursive, so the candidate pool is wrong "
        "even though the metric is working. On a printed form the sweep SELECTS the typography, "
        "because the form's type is well spaced while the handwriting is crammed between ruled "
        "lines. "
        "(2) the one clean handwritten token with real clearance ('Endo-carditis', clearance "
        "39/60/201/104, 0.00% foreign ink) sits on the MEDICAL CERTIFICATE half of the form, "
        "which the attending physician completes, while the parents block is on the PERSONAL AND "
        "STATISTICAL PARTICULARS half, which the registrar completes from the informant. "
        "Same-hand is therefore unproven and structurally unlikely, and a control from a "
        "different hand calibrates nothing. "
        "(3) the registrar's own entries -- the county, township and city values, the decedent's "
        "full name, the marital status -- are written in a large, rapid, interconnected hand "
        "whose flourishes and descenders cross word boundaries, so every window tested either "
        "clipped the word or reached its own edge on all four sides. "
        "THIS IS THE SECOND Indiana death certificate to fail this way: the same conclusion was "
        "reached sheet-wide on media/382, a 1917 Randolph County certificate in a DIFFERENT "
        "registrar's hand (scratch/RT0033_STAGING.md). Two independent certificates, two "
        "registrars, one structural failure -- that is evidence about the method, not bad luck. "
        "|| LEAD ONLY, MUST NOT MOVE THE CHART AND IS NOT QUOTABLE: at native resolution the "
        "orchestrator reads the father's field as a given name followed by a surname beginning "
        "'Mo' whose terminal strokes do not resolve, his birthplace as England, the mother's "
        "field as an abbreviated given name followed by a surname of the shape 'B-rn-y', and her "
        "birthplace as N.Y. That is an UNCERTIFIED orchestrator read recorded so the next "
        "session knows what it is looking at, exactly as media/382's caption records its own. "
        "It is not evidence. `people` is carried over from media/321 unchanged because the "
        "identification of the decedent herself rests on the printed header and the full-name "
        "line, which are not in dispute; NO new person and NO new event is asserted from this "
        "capture."
    ),
    "repository": (
        "Indiana Archives and Records Administration via Ancestry collection 60716 ('Indiana, "
        "U.S., Death Certificates, 1899-2017'), image 44494_350177-02150, roll 15; native tile "
        "capture, 36 of 36 tiles at level 12, tilesize 512"
    ),
    "citation": (
        "Indiana State Board of Health, certificate of death no. 35934, Madison County, Monroe "
        "Township, Alexandria, filed Dec 1922; Indiana Archives and Records Administration, "
        "Death Certificates 1922, roll 15; Ancestry collection 60716, image 44494_350177-02150; "
        "captured at native resolution 17 Sep 2026."
    ),
    "transcription": None,
    "transcription_omitted_reason": (
        "Every entry on the form is cursive and the blind two-family read is owed. It was NOT "
        "run because this sheet cannot supply a valid control card, measured across six rejected "
        "candidates (see caption). The blocker is NOT reader availability: both required families "
        "answered real dispatches on this same day, and Fable's credits are restored. WHAT "
        "UNBLOCKS IT, in order of cost: (a) Derek's eye naming one handwritten word on the "
        "registrar's half of this sheet, which would supply the control directly; (b) a Lane A "
        "index search inside collection 60716 for another 1922 Monroe Township, Madison County "
        "certificate completed by the SAME local registrar, from which a same-hand control can "
        "be cut -- note the roll is ordered by surname, so a neighbouring image is NOT the same "
        "registrar and capturing one would waste the capture, which is the lesson media/382 "
        "already paid for; (c) a control-free protocol for printed forms, which is a GATE change "
        "and therefore Derek's call, not a session's."
    ),
    "verified_against_image": (
        "Capture verified on the artifact, not on the request: 36 of 36 tiles fetched, 2935x2567 "
        "decoded clean in PIL, and the decoded-pixel md5 (not the byte md5, which a delivered "
        "copy's C2PA block would change) is identical across all three trees. NO reading has "
        "been performed through the gate."
    ),
    "people": [
        {"id": "P0021", "basis": "context"},
    ],
}
S.append(entry)
write_atomic(P, S)
print("registered", REL, "| sources now:", len(S))
