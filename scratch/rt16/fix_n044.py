# -*- coding: utf-8 -*-
"""N044 coverage: log the three settlement units through look.py (the append-only read log the
COVERAGE gate reads) and drop the page-range declaration, which the gate reads as 'every page
from 108 to 329' when the search was two index-cited entries, not a page range."""
import json, os, sys
WS = r"C:\Users\derek\hunter-knotts"
sys.path.insert(0, WS)
import look
REC = os.path.join(WS, "record")
MED = os.path.join(WS, "snap", "main", "media")
UNITS = [
 ("108", "365_1850_settlement_Samuel_Hunter_estate_Jessamine_KY_Will_Book_H_p108_admr_account.jpg", 4200,
  "Will Book H p. 108, the Samuel Hunter interim account (frame 87 = pp. 107-108): the entry's full text block (2100 px wide native) was put in front of two blind readers at scale 2 = 4200 px (engine targets sh1850-h108-heading / -account / -certificates, cowork-opus + cowork-fable, controls passed) and before the orchestrator at 1800-2000 px; RT0016."),
 ("328", "366_1851_final_settlement_Samuel_Hunter_estate_Jessamine_KY_Will_Book_H_p328_distributees.jpg", 4200,
  "Will Book H p. 328, the Samuel Hunter final settlement with the distribution list (frame 204 = pp. 327-328): the entry's full text block (2100 px wide native) shown to two blind readers at scale 2 = 4200 px (engine targets sh1851-h328-heading / -debits / -credits, cowork-opus + cowork-fable, controls passed) and to the orchestrator at 2000 px; RT0016."),
 ("329", "367_1851_settlement_Samuel_Hunter_estate_Jessamine_KY_Will_Book_H_p329_certificate.jpg", 4440,
  "Will Book H p. 329, the conclusion and December Court 1851 certificate of the Samuel Hunter settlement (frame 205 = pp. 329-330): the 2220-px-wide block shown to two blind readers at scale 2 = 4440 px (engine target sh1851-h329-certificate, cowork-opus + cowork-fable, controls passed) and to the orchestrator at 1800 px; RT0016."),
]
for unit, fname, shown, note in UNITS:
    e = look.note(os.path.join(MED, fname), unit, note, shown_px=shown)
    print("logged", unit, e["file"][:40], "native/page", e["native_per_page"], "shown", e["shown_px"], "under_native", e["under_native"])
negs = json.load(open(os.path.join(REC, "negatives.json"), encoding="utf-8"))
n = [x for x in negs if x.get("negative_id") == "N044"][0]
n["coverage"].pop("range_declared", None)
n["coverage"]["unit"] = ("one settlement entry, identified by its Will Book H page number, on a frame of Ancestry 9066 media 004818852 "
                         "(Jessamine will books H-I); roi = the entry's full text block in native pixels. Three entries are "
                         "enumerated - the two the General Index cites (108, 328) and the continuation page (329) - and nothing else is claimed.")
json.dump(negs, open(os.path.join(REC, "negatives.json"), "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
open(os.path.join(REC, "negatives.json"), "a", encoding="utf-8", newline="\n").write("\n")
print("N044 coverage: range_declared removed; units", sorted(n["coverage"]["units"]))
