"""Rebuild media 382's transcription to what is actually legible, and MEASURE
the OCR agreement BEFORE writing it to the record.

Two faults in the first version, both mine:
 1. I transcribed the left-margin instruction block (Croup, Typhoid,
    Broncho-pneumonia, Tuberculosis, Carcinoma, Sarcoma, meninges,
    peritoneum, indelible ink, burial permit...). That text is small and partly
    cropped by the scan; I reconstructed it from what an Indiana certificate of
    this era usually says. That is supplying a plausible value and this record
    forbids it everywhere.
 2. My editorial words -- "printed", "handwritten", "transcription", "scan",
    "margin", "cropped" -- were sitting INSIDE the transcription field, where
    they count as claimed tokens. Commentary belongs in transcription_note.

What remains is the set of large printed headings that are plainly legible at
magnification, most of which tesseract independently returned.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import ocrcheck as oc  # noqa: E402
from atomic_json import write_atomic  # noqa: E402

NEW_TR = (
    "PLACE OF DEATH / County of / Township of / Town of / City of / No. / "
    "St.: / Ward / If death occurred in a Hospital or Institution, give its "
    "NAME instead of street and number. / Indiana State Board of Health / "
    "CERTIFICATE OF DEATH / Registered No. / FULL NAME / PERSONAL AND "
    "STATISTICAL PARTICULARS / COLOR OR RACE / SINGLE, MARRIED, WIDOWED OR "
    "DIVORCED / IF LESS than 1 day / TO THE BEST OF MY KNOWLEDGE / Informant / "
    "Address / MEDICAL CERTIFICATE OF DEATH / DATE OF DEATH / I HEREBY "
    "CERTIFY, That I attended deceased from / that I last saw her alive on / "
    "and that death occurred, on the date stated above, at / The CAUSE OF "
    "DEATH was as follows: / Contributory / Signed / Address / LENGTH OF "
    "RESIDENCE FOR HOSPITALS, INSTITUTIONS, TRANSIENTS, OR RECENT RESIDENTS / "
    "At place of death / In the State / Where was disease contracted, if not "
    "at place of death? / Former or Usual Residence / PLACE OF BURIAL OR "
    "REMOVAL / DATE OF BURIAL / UNDERTAKER / ADDRESS"
)

NEW_NOTE = (
    "PRINTED HEADINGS ONLY, and that is a gate decision rather than an "
    "omission of convenience. record/policy.json readers says typed and "
    "printed text is read by the orchestrator at magnification with the OCR "
    "cross-check and needs no engine target; handwriting needs one cowork-opus "
    "AND one cowork-fable blind reading (check Q). Every ENTRY on this "
    "certificate is handwritten and cowork-fable is out of usage credits, so "
    "the entries are left untranscribed rather than transcribed uncertified. "
    "CORRECTION MADE THE SAME SESSION, and the gate caught it, not me: the "
    "first version of this transcription also carried the form's left-margin "
    "instruction block to the certifying physician (Croup, Typhoid fever, "
    "Broncho-pneumonia, Tuberculosis, Carcinoma and the burial-permit notice). "
    "That text is small and partly cropped by the scan and I had reconstructed "
    "it from what an Indiana certificate of this era usually says rather than "
    "read it here - a plausible value, which this record forbids. publish.py's "
    "OCR cross-check scored that version 0.209 against tesseract, under its "
    "0.25 bar, and refused the publish. The margin block and all editorial "
    "wording have been removed; what remains is the large printed headings, "
    "which are legible at magnification and which tesseract independently "
    "returned ('PLACE OF DEATH', 'Indiana State Board of Health', "
    "'CERTIFICATE OF DEATH', 'Registered No.', 'PERSONAL AND STATISTICAL "
    "PARTICULARS', 'MEDICAL CERTIFICATE OF DEATH', 'WIDOWED', 'The CAUSE OF "
    "DEATH was as follows:', 'LENGTH OF RESIDENCE', 'Address'). As expected it "
    "returned nothing usable from the cursive."
)

SRC = ROOT / "record" / "sources.json"
rows = json.loads(SRC.read_text(encoding="utf-8"))
s = [x for x in rows if x["id"].startswith("media/382")][0]

trial = dict(s)
trial["transcription"] = NEW_TR
legible, agree, detail = oc.check(trial)
print(f"TRIAL: legible={legible}  agree={agree:.3f}  (gate needs >= 0.25)")
print("detail:", {k: v for k, v in detail.items() if k != "ocr_sample"})

if agree < 0.25:
    print("\nSTILL UNDER THE BAR - not writing. The transcription would still "
          "be claiming more than the page can corroborate.")
    sys.exit(1)

s["transcription"] = NEW_TR
s["transcription_note"] = NEW_NOTE
write_atomic(SRC, rows)
print(f"\nWRITTEN. agree={agree:.3f}")
print(f"claimed tokens {detail['claimed_tokens']} -> matched {detail['matched']}")
