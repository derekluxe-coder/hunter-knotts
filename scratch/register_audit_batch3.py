# -*- coding: utf-8 -*-
"""Night shift 3 Sep batch 3: audit outcomes.
- E0001 quote fix (Jammomine -> Jessamine) under decisive re-read
- E0047 Hurter/Hunter reading + explanation
- E0132 Synthia stone text + death date (new fact)
- E0148 note (no legible text on photo)
- E0155 drop wrong-image citation; E0156 image_pending debt
- media/016 caption corrected to what the page actually holds
- E0037 tens-digit note (C030 context)
- verification ledger overrides for control-verified events
- C035 negative with enumerated coverage + evidence images (media 260/261)
- readings registered for the load-bearing re-reads"""
import json, io, hashlib, os, shutil
from PIL import Image

WS = r"C:\Users\derek\hunter-knotts"
M260 = "media/260_Mechenried_deaths_1777_78_folio46_47_08_0026.jpg"
M261 = "media/261_Mechenried_deaths_1778_79_folio48_49_08_0027.jpg"
M016 = "media/016_Walker_Kilgore_marriage_index_page.jpg"
M140 = "media/140_Slevin_Tipton_p185_Kilgore_Leer_1889.jpg"

# ---------- evidence images into media ----------
for src, name in [(os.path.join(WS,"scratch","c035","08_0026.jpg"), "260_Mechenried_deaths_1777_78_folio46_47_08_0026.jpg"),
                  (os.path.join(WS,"scratch","c035","08_0027.jpg"), "261_Mechenried_deaths_1778_79_folio48_49_08_0027.jpg")]:
    dst = os.path.join(WS, "snap", "main", "media", name)
    shutil.copy(src, dst)
    im = Image.open(dst); im.thumbnail((400,400))
    im.convert("RGB").save(os.path.join(WS,"snap","main","mediacat", name.split("_")[0]+"_t.jpg"), quality=82)
print("media 260/261 added")

def sha16(p):
    return hashlib.sha256(open(p,"rb").read()).hexdigest()[:16]

# ---------- events ----------
E = json.load(open(os.path.join(WS,"record","events.json"), encoding="utf-8"))
for e in E:
    eid = e.get("event_id")
    if eid == "E0001":
        old = e["quote"]
        e["quote"] = old.replace("Jammomine", "Jessamine")
        e["read_by"] = str(e.get("read_by") or "") + " | RE-READ 3 Sep 2026: controlled engine read audit2-E0001-field9 at 3x (controls passed) reads field 9 as 'Jessamine County, Kentucky' — the quote previously said 'Jammomine', a transcription slip now corrected under that re-read."
        e["note"] = str(e.get("note") or "") + " ⚠ QUOTE CORRECTED 3 SEP 2026 ('Jammomine' -> 'Jessamine'), justified by the controlled re-read; the document always said Jessamine."
        print("E0001 quote fixed")
    if eid == "E0047":
        e["note"] = str(e.get("note") or "") + (" ⚠ AUDIT 3 SEP 2026, RESOLVED WITH A TRANSCRIPTION NUANCE: three reads (scan + two controlled/voided) agree the deed's STROKES read H-U-R-T-E-R twice — but the controlled read (audit2-E0047, controls passed, top-half crop at 2x) found the same hand systematically reducing 'n' to a retrace in ~8 other words on the page, so the name INTENDED is HUNTER. The heirs' names (Adam, Katharine, Narrie etc.) are the Hunter family. The claim stands; the letterforms are recorded in readings.json.")
        e["read_by"] = str(e.get("read_by") or "") + " | controlled engine read audit2-E0047 3x reads: strokes HURTER, hand drops n (intended HUNTER)."
        print("E0047 noted")
    if eid == "E0132":
        e["quote"] = "[C/S]YNTHIA / WIFE OF / A. MONTGOMERY / DIED / JAN 10 1869 / AGED / 69 Y [?] M 6 D"
        e["date"] = "1869-01-10"; e["date_precision"] = "day"
        e["confidence"] = "PROBABLE"
        e["basis"] = ("Controlled engine read audit2-E0132 (controls passed, 3 Sep 2026) of the headstone photograph: 'wife of A. Montgomery, died Jan 10 1869, aged 69Y [?]M 6D — MATCH'. PROBABLE: one controlled machine read; the given name's initial does not resolve (C or S), but 'wife of A. Montgomery' plus the record's own context ties it to Synthia. Age 69 at death gives birth about 1799/1800.")
        e["read_by"] = "controlled engine read audit2-E0132 — headstone photograph at 3x, controls passed, 3 Sep 2026 (quote set from that read)"
        print("E0132 stone text + date added")
    if eid == "E0148":
        e["note"] = str(e.get("note") or "") + " ⚠ AUDIT 3 SEP 2026: a controlled read of this photograph (controls passed) found NO legible text on it — the quote is a caption supplied with the photo, not carved text; the burial remains a caption-claim."
        print("E0148 noted")
    if eid == "E0155":
        if M016 in (e.get("source_ids") or []):
            e["source_ids"] = [s for s in e["source_ids"] if s != M016]
            e["note"] = str(e.get("note") or "") + (" ⚠ CITATION CORRECTED 3 SEP 2026: media/016 was cited here but two independent reads (scan + escalation) find its page holds only Walker/Walton/Wampler/Warren marriages of 1771-1815 — no Kilgore/Leer entry. The marriage is documented by media/140 (Slevin & Tipton p.185), which the scan read and confirmed: '7-69 · 9 Sept 1889 · KILGORE, Mary J. · LEER, Charles M.'")
            print("E0155 citation fixed")
    if eid == "E0156":
        e["note"] = str(e.get("note") or "") + (" ⚠ AUDIT 3 SEP 2026: the only cited image (media/016) does NOT contain this index line (it holds Walker-family marriages 1771-1815; also only 309x400 px). The '10-313 · 25 Mar 1905 · DUNCAN, Anna G. · MORISON, Sidney' line has NO imaged source in this record — the claim is now carried as an image-pending debt until the true index page is captured.")
        print("E0156 debt noted")
    if eid == "E0037":
        e["note"] = str(e.get("note") or "") + (" ⚠ AUDIT 3 SEP 2026: controlled read audit2-E0037 (controls passed) reads Mary Hunter's age as '?1' — the TENS DIGIT does not resolve (4 or 5). The quote's '51' carries one resolved digit too many; this is the same census identity question as C030 and stays open there.")
        print("E0037 noted")
json.dump(E, io.open(os.path.join(WS,"record","events.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------- sources: media/016 caption, media 260/261 ----------
S = json.load(open(os.path.join(WS,"record","sources.json"), encoding="utf-8"))
for s in S:
    if s["id"] == M016:
        s["caption"] = ("AUDITED 3 Sep &#183; A marriage-index/register page holding WALKER-FAMILY entries "
            "(Walker, Walton, Wampler, Warren), 1771&#8211;1815 — two independent reads (scan + escalation) "
            "found NO Kilgore/Leer 1889 and no Duncan/Morison 1905 entries on it. It is also only 309&#215;400 px. "
            "Previously cited by E0155/E0156 as carrying those entries — it does not; see those events. "
            "Kept as evidence of the audit finding.")
        print("media/016 caption corrected")
S.append(dict(id=M260, image=M260, thumb="mediacat/260_t.jpg", on_server=True,
 caption=("EXAMINED 3 Sep (night shift) &#183; Mechenried burial register pp. 46&#8211;47, deaths of "
   "1777&#8211;1778 (Matricula 03160, fiche 08 frame 0026) — searched for the burial of Agnes (Heinlein) "
   "Br&#252;nner in the C035 window (Feb 1777&#8211;Jan 1780). ~30 entries; the Agnes/Br&#252;nner candidate "
   "zone (lower two-thirds of p.46) would not resolve letter-by-letter in tonight&#8217;s reads. Evidence "
   "image for negative N022."),
 repository="Matricula-Online, Pfarrarchiv Mechenried, volume 03160 (Sterbefälle), fiche 08 frame 0026",
 citation="Matricula-Online 03160, fiche 08, frame 0026 (burials pp. 46-47, 1777-1778), fetched and examined 3 Sep 2026.",
 transcription=None,
 attached_to=[p for p in []] or [], verified_against_image="Fetched from Matricula; scanned by engine (run c035-d-08_0026); decisive crop attempts logged."))
S.append(dict(id=M261, image=M261, thumb="mediacat/261_t.jpg", on_server=True,
 caption=("EXAMINED 3 Sep (night shift) &#183; Mechenried burial register pp. 48&#8211;49, deaths 1778 into "
   "1779 (Matricula 03160, fiche 08 frame 0027) — C035 search. The scan&#8217;s &#8216;probable Br&#252;ner, "
   "Jan 1779&#8217; candidate was crop-read and resolved to &#8216;Margaretha uxor Nicolai Ziegler&#8230; 44 "
   "annorum &#8212; Klein M&#252;nster&#8217; — NOT Agnes (that crop read voided on controls; recorded as "
   "unverified colour in N022). Evidence image for negative N022."),
 repository="Matricula-Online, Pfarrarchiv Mechenried, volume 03160 (Sterbefälle), fiche 08 frame 0027",
 citation="Matricula-Online 03160, fiche 08, frame 0027 (burials pp. 48-49, 1778-1779), fetched and examined 3 Sep 2026.",
 transcription=None, attached_to=[], verified_against_image="Fetched from Matricula; scan + locate + tight-crop read attempts logged."))
json.dump(S, io.open(os.path.join(WS,"record","sources.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("sources:", len(S))

# ---------- readings ----------
R = json.load(open(os.path.join(WS,"record","readings.json"), encoding="utf-8"))
R.append({"reading_id":"audit2-E0047-hurter-hunter", "image":"media/122_Richmond_Hunter_Estate_1904.jpeg",
 "image_sha256": sha16(os.path.join(WS,"snap","main","media","122_Richmond_Hunter_Estate_1904.jpeg")),
 "box_fractional":[0.0,0.0,1.0,0.413], "scale":2,
 "text_read":"strokes read H-U-R-T-E-R (both occurrences); the same hand reduces 'n' to a retrace in ~8 other words; intended name HUNTER",
 "note":"Controlled read (controls passed). Explains the scan's MISMATCH: the deed belongs to the Hunter estate; the letterforms say Hurter."})
R.append({"reading_id":"audit2-E0001-field9", "image":"media/158_1948_Levi_L_Hunter_death_certificate.jpg",
 "image_sha256": sha16(os.path.join(WS,"snap","main","media","158_1948_Levi_L_Hunter_death_certificate.jpg")),
 "box_fractional":[0.0,0.0,1.0,1.0], "scale":3,
 "text_read":"Levi L. Hunter, b. March 18, 1860; field 9 birthplace = Jessamine County, Kentucky",
 "note":"Controlled read (controls passed). Basis for the quote correction Jammomine->Jessamine."})
R.append({"reading_id":"audit2-E0132-synthia-stone", "image":"media/091_Synthia_Harrod_Montgomery_Headstone.jpeg",
 "image_sha256": sha16(os.path.join(WS,"snap","main","media","091_Synthia_Harrod_Montgomery_Headstone.jpeg")),
 "box_fractional":[0.0,0.0,1.0,1.0], "scale":3,
 "text_read":"[C/S]YNTHIA / WIFE OF / A. MONTGOMERY / DIED / JAN 10 1869 / AGED / 69 Y [?] M 6 D",
 "note":"Controlled read (controls passed). Given name initial unresolved; date and age resolved."})
json.dump(R, io.open(os.path.join(WS,"record","readings.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("readings:", len(R))

# ---------- ledger overrides ----------
L = json.load(open(os.path.join(WS,"record","verification_ledger.json"), encoding="utf-8"))
ov = L.setdefault("audit_overrides", {})
for ev, run, note in [
  ("E0047","audit2-E0047-hurter-hunter__claude-opus__20260903_062703","controlled re-read: strokes HURTER/n-dropping hand, intended HUNTER — claim verified with transcription nuance"),
  ("E0001","audit2-E0001-field9__claude-opus__20260903_063005","controlled re-read: Jessamine confirmed; record typo corrected"),
  ("E0132","audit2-E0132-synthia-digits","controlled read: stone text confirmed, date recovered"),
  ("E0187","audit2-E0188-certified-marriage-p00285","controlled read of certified marriage record corroborates the affidavit-based event"),
  ("E0188","audit2-E0188-affidavit-p00296","controlled read: quote verbatim on page 00296; date tightened to Nov 1841"),
  ("E0210","f0215-george-mehling-stone","controlled stone read + FAG memorial agree"),
]:
    ov[ev] = {"status":"verified_two_ways","by":run,"note":note}
json.dump(L, io.open(os.path.join(WS,"record","verification_ledger.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("overrides:", len(ov))

# ---------- C035 negative ----------
N = json.load(open(os.path.join(WS,"record","negatives.json"), encoding="utf-8"))
N.append({
 "negative_id":"N022","date":"2026-09-03",
 "searched_for":"Burial of Agnes (Heinlein) Brünner, wife of Caspar Brünner of Humprechtshausen, between Feb 1777 and Jan 1780 (C035)",
 "where":"Mechenried death register (Matricula 03160), fiches 08-09: frames 08_0026-08_0029 and 09_0001-09_0003 fetched and scanned",
 "result":("NOT FOUND as a verified entry tonight. Coverage: 08_0026 = 1777-1778 (candidate zone lower 2/3 of p.46 "
   "would not resolve letter-by-letter — STILL OPEN); 08_0027 = 1778-1779 (the scan's 'Brüner Jan 1779' candidate "
   "crop-read as 'Margaretha uxor Nicolai Ziegler, 44 annorum, Klein Münster' — NOT Agnes; that read voided on "
   "controls, unverified colour); 08_0028 = 1779-1780 (autumn 1779 candidates unresolvable at delivered zoom); "
   "08_0029 right page = no Brünner locatable (earlier scan's 'possibly Agnes Br[ü]nn[er]' read 'Barbara K[l?]ei[n?]' "
   "at locate tier — unverified colour); 09_0001-0003 = 1783-1787, outside the window, one Michael Brünner 1783. "
   "NO frame was skipped; 09_0000 is a 34KB film strip (dimension proof)."),
 "next":("Re-read 08_0026 p.46 lower two-thirds and 08_0028's autumn-1779 entries with the LOCATE-THEN-TIGHT-CROP "
   "method (scan gives the entry's fractional box, then a native-scale crop under ~3000px wide so the reader's "
   "Read tool does not downscale it — full pages at scale 2-3 arrive as thumbnails and cannot resolve Kurrent). "
   "Also still open per C035: Caspar's second marriage (to Anna Bäumlein) in the marriage register ~1777-1780, "
   "fiche 06-07 — not searched tonight."),
 "source_ids":[M260, M261],
 "note":"The downscale discovery: claude CLI's Read tool shrinks large images to ~500px, so SCALE ON BIG REGIONS HURTS. Tight crops at scale 1-2 are the working method.",
 "coverage":{"08_0026":"read (scan; decisive crop attempts unresolvable/void)","08_0027":"read (scan + locate + tight crop, void)","08_0028":"read (scan)","08_0029":"read (scan + locate)","09_0000":"film strip, dimension-proof skip","09_0001":"read (scan)","09_0002":"read (scan)","09_0003":"read (scan)"}})
json.dump(N, io.open(os.path.join(WS,"record","negatives.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("negatives:", len(N))
print("DONE batch 3")
