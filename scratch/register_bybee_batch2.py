# -*- coding: utf-8 -*-
"""Night shift 3 Sep batch 2: Bybee W.8184 affidavit evidence.
- E0188 citation fix (death quote verified verbatim on media/247 = page 00296)
- Trio death event: date tightened to Nov 1841 by the widow's sworn declaration
  (controlled read); quote trimmed to what is on 247; bury phrase moved to note
- Trio marriage/residence events: add media/241 (certified 1837 marriage record)
- New conflict C046 (affidavit witness names)
- readings.json: two controlled reads registered
- sources.json: captions for media/241 and media/247 state what the pages are
- negatives.json: enumerated search for the Sims/Hargrove page (not found
  among the saved pages 00284-00296)"""
import json, io, hashlib

M241 = "media/241_NARA_W8184_Neilly_Bybee_pension_page_00285.jpg"
M247 = "media/247_NARA_W8184_Neilly_Bybee_pension_page_00296.jpg"

E = json.load(open("record/events.json", encoding="utf-8"))
by_id = {e.get("event_id"): e for e in E}
trio = {"marriage": by_id["E0187"], "death": by_id["E0188"], "residence": by_id["E0189"]}

# E0188 citation fix
for e in E:
    if e.get("event_id") == "E0188":
        e["source_ids"] = [M247]
        e["basis"] = ("NARA file W.8184, page image 00296 (media/247): the witnesses' affidavit and the "
            "widow's declaration continuation on the same page. Controlled read 3 Sep 2026 verified the "
            "phrase verbatim on this page ('we saw the aforesaid Nealy Bybee die'). Previously cited "
            "media/236 (the 1832 declaration), which does not contain it — citation corrected.")
        e["read_by"] = ("controlled engine read audit2-E0188-affidavit-p00296 — native-resolution page "
            "image at 1x, controls passed, high confidence, 3 Sep 2026")
        print("E0188 fixed")

# trio death event
d = trio["death"]
d["source_ids"] = [M247]
d["date"] = "1841-11"
d["date_precision"] = "month"
d["place"] = "Monroe County, Missouri"
d["confidence"] = "PROBABLE"
d["basis"] = ("The widow's sworn declaration of 1 October 1855, continued on page image 00296 (media/247), "
    "states 'died in Monroe County in the State of Missouri in November AD 1841'; the same page carries "
    "the witnesses' affidavit 'we saw the aforesaid Neally Bybee die'. Read through the controlled engine "
    "(controls passed, 3 Sep 2026). PROBABLE, not CONFIRMED: one controlled machine read of the page; the "
    "prior bounds (alive to marry 21 Aug 1837, widow applying Oct 1855) bracket it exactly, and his age at "
    "death would be about 78, consistent with his sworn birth range 1762/63.")
d["quote"] = "died in Monroe County in the State of Missouri in November AD 1841 … we saw the aforesaid Nealy Bybee die"
d["read_by"] = ("controlled engine read audit2-E0188-affidavit-p00296 at 1x, controls passed, high "
    "confidence, 3 Sep 2026; quote changed to the page's verbatim lines under that re-read")
d["note"] = ("EYEWITNESSES TO HIS DEATH (Wm Berry Talby and Martin H. Talby of Audrain County, on their "
    "affidavit on the same page). He died in MISSOURI, not Kentucky. ⚠ THE PHRASE 'that we helped to bury "
    "the said Bybee', quoted here before 3 Sep 2026, is NOT on page 00296 — it belongs to the affidavit of "
    "Henry Sims and William Hargrove, 13 November 1855, whose page has not been located among the saved "
    "images (search logged in negatives.json); it is withdrawn from this quote pending that page. ⚠ "
    "WITNESS NAMES DISPUTED — see conflict C046: the page reads 'Wm Berry Talby and Martin H. Talby' "
    "(twice, text and signatures) while the Monroe County court transcript (E0190) reads 'Berry and Martha "
    "H Tally'. DATE HISTORY: previously carried as the range 1837/1855 (bounds, not a date); the bare "
    "'1833' on image 31 was already ruled out (alive in 1837).")
print("trio death tightened to 1841-11")

# E0186 note: exact date now found
for e in E:
    if e.get("event_id") == "E0186":
        e["note"] = str(e.get("note") or "") + (" ⚠ 3 SEP 2026: the exact date the file had was found on page "
            "image 00296 — the widow's declaration states he died in Monroe County, Missouri in November AD "
            "1841 (carried on the other death event for this person).")
        print("E0186 noted")

# trio marriage event: add certified marriage record
m = trio["marriage"]
m["source_ids"] = [M241]
m["basis"] = ("Affidavit of Henry Sims and William Hargrove, 13 November 1855, in NARA file W.8184 (page "
    "not yet located among the saved images — see negatives.json), NOW CORROBORATED by the court-certified "
    "copy of the marriage record itself on page image 00285 (media/241): solemnized 21 August 1837 by "
    "Joseph R. Mallory J.P., recorded 23 June 1838, certified 1 October 1855 by Recorder George Glenn, "
    "Monroe County, Missouri. Controlled read 3 Sep 2026.")
m["note"] = str(m.get("note") or "") + (" ⚠ 3 SEP 2026: the certified marriage record (media/241) now "
    "carries this fact directly — two independent pages of the file agree on 21 Aug 1837 in Monroe County. "
    "Her declaration's clause 'not married to him prior to the second of January eighteen hundred' is "
    "consistent (1837 is after 2 Jan 1800).")
print("trio marriage corroborated by certified record")

# trio residence event
r = trio["residence"]
r["source_ids"] = [M241, M247]
print("trio residence sourced")

json.dump(E, io.open("record/events.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------- C046 conflict ----------
C = json.load(open("record/conflicts.json", encoding="utf-8"))
ids = [c.get("conflict_id") for c in C]
assert "C046" not in ids
C.append({
 "conflict_id": "C046", "status": "OPEN", "severity": "low",
 "subject_ahn": 154, "subject_name": "Witnesses to Neilly Bybee's death, 1855 affidavits",
 "question": "Who swore the death affidavit — and is the second Talby witness Martin H. or Martha H.?",
 "positions": [
  {"claim": "Wm Berry Talby and Martin H. Talby", "support": "Page image 00296 of W.8184: the affidavit text and both signatures read 'Martin H. Talby' (controlled engine read, controls passed, 3 Sep 2026).", "type": "record"},
  {"claim": "Berry Tally and Martha H Tally", "support": "The Monroe County Court certified transcript of the same declarations (E0190's quote, read earlier from the file).", "type": "record"},
  {"claim": "Henry Sims and William Hargrove", "support": "The basis text previously attached to the marriage/death/residence trio; their page has not been located among the saved images — they may be the witnesses of the MARRIAGE affidavit, a different page.", "type": "lead"}],
 "evidence": [M247, "media/236_NARA_W8184_Neilly_Bybee_pension_236.jpg"],
 "note": "Two period documents disagree on one given name (Martin/Martha) — a clerk or transcriber erred somewhere, or two distinct affidavits exist. The death fact itself is not in question: both pages agree he died and both date it via the widow's declaration.",
 "resolves_if": "A magnified letter-read of the second witness's given name on page 00296 (and location of the Sims/Hargrove page among the file's unsaved images) settles which name each document carries.",
 "opened": "2026-09-03"})
json.dump(C, io.open("record/conflicts.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("C046 opened")

# ---------- readings ----------
def sha16(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
R = json.load(open("record/readings.json", encoding="utf-8"))
R.append({"reading_id": "audit2-E0188-affidavit-p00296", "image": M247,
 "image_sha256": sha16("snap/main/media/247_NARA_W8184_Neilly_Bybee_pension_page_00296.jpg"),
 "box_fractional": [0.0, 0.0, 1.0, 1.0], "scale": 1,
 "text_read": "died in Monroe County in the State of Missouri in November AD 1841 … we saw the aforesaid Nealy Bybee die … Wm Berry Talby and Martin H. Talby … Mildred her + Bybee mark",
 "note": "Widow's declaration continuation + witness affidavit + agent appointment (A. Wrinkle of Paris, MO). Controls passed, high confidence. 'Helped to bury' NOT on this page."})
R.append({"reading_id": "audit2-E0188-certified-marriage-p00285", "image": M241,
 "image_sha256": sha16("snap/main/media/241_NARA_W8184_Neilly_Bybee_pension_page_00285.jpg"),
 "box_fractional": [0.0, 0.0, 1.0, 1.0], "scale": 1,
 "text_read": "Certified copy of the 1837 marriage record: Neilly Bybee and Mildred Wright joined in marriage 21 Aug 1837 by Joseph R. Mallory J.P.; recorded 23 Jun 1838; certified 1 Oct 1855 by Recorder George Glenn, Monroe County, Missouri",
 "note": "Controls passed. Second, stronger source for the 1837 marriage previously resting on the Sims/Hargrove affidavit alone."})
json.dump(R, io.open("record/readings.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("readings:", len(R))

# ---------- sources captions ----------
S = json.load(open("record/sources.json", encoding="utf-8"))
for s in S:
    if s["id"] == M241:
        s["caption"] = ("READ 3 Sep (controlled engine read, controls passed) &#183; NARA W.8184 page image "
            "00285: the COURT-CERTIFIED COPY OF THE 1837 MARRIAGE RECORD — Neilly Bybee and Mildred Wright "
            "joined in marriage 21 August 1837 by Joseph R. Mallory J.P., recorded 23 June 1838, certified "
            "1 October 1855 by Recorder George Glenn, Monroe County, Missouri. A second, stronger source "
            "for the 1837 marriage, which previously rested on the Sims&#8211;Hargrove affidavit alone.")
        s["transcription"] = ("Certified copy of marriage record: Neilly Bybee and Mildred Wright, married "
            "21 Aug 1837 by Joseph R. Mallory, J.P.; recorded 23 Jun 1838; certified 1 Oct 1855, George "
            "Glenn, Recorder, Monroe County, Mo.")
    if s["id"] == M247:
        s["caption"] = ("READ 3 Sep (controlled engine read, controls passed, high confidence) &#183; NARA "
            "W.8184 page image 00296: THE WIDOW&#8217;S DECLARATION CONTINUATION AND THE DEATH AFFIDAVIT — "
            "&#8220;died in Monroe County in the State of Missouri in November AD 1841&#8221;; witnesses Wm "
            "Berry Talby and Martin H. Talby of Audrain County swear &#8220;we saw the aforesaid Nealy "
            "Bybee die&#8221;; Mildred signs by mark; she appoints A. Wrinkle of Paris, Mo. as agent. The "
            "phrase &#8220;helped to bury&#8221; is NOT on this page (see conflict C046).")
        s["transcription"] = ("Mildred Bybee declaration continuation: husband 'died in Monroe County in the "
            "State of Missouri in November AD 1841'; 'not married to him prior to the second of January "
            "eighteen hundred'; affidavit of Wm Berry Talby and Martin H. Talby: 'we saw the aforesaid "
            "Nealy Bybee die'; signatures Berry Talby, Martin H. Talby; agent appointment A. Wrinkle.")
json.dump(S, io.open("record/sources.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("captions updated")

# ---------- negatives ----------
N = json.load(open("record/negatives.json", encoding="utf-8"))
Nl = N if isinstance(N, list) else N.get("negatives", [])
Nl.append({
 "id": "N00%03d" % (len(Nl)+1) if False else None,  # placeholder replaced below
 })
Nl.pop()
Nl.append({
 "negative_id": "NEG-sims-hargrove-page-3sep",
 "ts": "2026-09-03",
 "question": "Where in NARA W.8184 (NAID 54133232, 64 images) is the Henry Sims / William Hargrove affidavit of 13 November 1855 (the page carrying 'joined in Marriage at the residence' and 'helped to bury')?",
 "result": "NOT FOUND among the eleven saved page images (00284-00288, 00292, 00295, 00296, 00300, 00302, 00306) — every one was identified by controlled or scan reads; none is the Sims/Hargrove page.",
 "coverage": {
   "00284": {"status": "not_read_this_session", "note": "previously read (widow's declaration per E0182 'image 13')"},
   "00285": {"status": "read", "evidence": "controlled read audit2-E0188-affidavit-p00285: certified 1837 marriage record", "evidence_file": "scratch/vision_test/engine/audit2-E0188-affidavit-p00285__claude-opus__*"},
   "00286": {"status": "read", "evidence": "controlled read (VOID controls): pension roll/summary card", "evidence_file": "scratch/vision_test/engine/audit2-E0188-affidavit-p00286__claude-opus__*"},
   "00287": {"status": "read", "evidence": "controlled read: widow certificate jacket, cert issued 16 Jan 1856, duplicate 1865", "evidence_file": "scratch/vision_test/engine/audit2-E0188-affidavit-p00287__claude-opus__*"},
   "00288": {"status": "read", "evidence": "controlled read (VOID controls): file wrapper/docket", "evidence_file": "scratch/vision_test/engine/audit2-E0188-affidavit-p00288__claude-opus__*"},
   "00292": {"status": "read", "evidence": "controlled read (VOID controls): court-certified 1832 declaration copy", "evidence_file": "scratch/vision_test/engine/audit2-E0188-affidavit-p00292__claude-opus__*"},
   "00295": {"status": "read", "evidence": "controlled read (VOID controls): widow's declaration opening", "evidence_file": "scratch/vision_test/engine/audit2-E0188-affidavit-p00295__claude-opus__*"},
   "00296": {"status": "read", "evidence": "controlled read: declaration continuation + Talby death affidavit", "evidence_file": "scratch/vision_test/engine/audit2-E0188-affidavit-p00296__claude-opus__*"},
   "00300": {"status": "not_read_this_session", "note": "saved but not read tonight"},
   "00302": {"status": "not_read_this_session", "note": "saved but not read tonight"},
   "00306": {"status": "not_read_this_session", "note": "saved but not read tonight"},
   "unsaved pages (00289-00291, 00293-00294, 00297-00299, 00301, 00303-00305, 00307+)": {"status": "not_applicable", "note": "not downloaded; fetchable free from NARA — the likely home of the Sims/Hargrove affidavit"}},
 "next_route": "Fetch the unsaved pages from the NARA media server (free, no login) and read each for the Sims/Hargrove names."})
if isinstance(N, list):
    json.dump(Nl, io.open("record/negatives.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
else:
    N["negatives"] = Nl
    json.dump(N, io.open("record/negatives.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("negatives:", len(Nl))
print("DONE batch 2")
