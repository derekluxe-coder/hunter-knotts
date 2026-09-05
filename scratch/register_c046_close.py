# -*- coding: utf-8 -*-
"""4 Sep, batch 1 (final piece): close C046 on the tight-crop controlled re-read.
Body text of page 00296 reads 'We Berry Tally and Martha H. Tally' — one passing
opus vote (controls passed, calibrated same-page English controls) + three
independent renderings agreeing (court copy 00297, bounty affidavit 00301,
Bureau letter 00304). The 3 Sep page-level 'Martin H. Talby' read is superseded
by the better-evidenced read from the same reader family (rule 26c re-ask with
new evidence: tighter crop + style-matched controls)."""
import json, io, hashlib

WS = r"C:\Users\derek\hunter-knotts"
M247 = "media/247_NARA_W8184_Neilly_Bybee_pension_page_00296.jpg"
sha = hashlib.sha256(open(WS + r"\snap\main\media\247_NARA_W8184_Neilly_Bybee_pension_page_00296.jpg", "rb").read()).hexdigest()[:16]

C = json.load(open(WS + r"\record\conflicts.json", encoding="utf-8"))
E = json.load(open(WS + r"\record\events.json", encoding="utf-8"))
R = json.load(open(WS + r"\record\readings.json", encoding="utf-8"))
S = json.load(open(WS + r"\record\sources.json", encoding="utf-8"))
byid = {e.get("event_id"): e for e in E}
sid = {s["id"]: s for s in S}

# 1. the reading (rule 22: coordinates of its own evidence)
if not any(r.get("reading_id") == "c046-body-00296-witness-line" for r in R):
    R.append({"reading_id": "c046-body-00296-witness-line",
     "image": M247, "image_sha256": sha,
     "box_fractional": [120/1765, 880/2600, (120+1580)/1765, (880+240)/2600], "scale": 3,
     "text_read": "Affidavit opening line, page 00296 (objectPage 14): 'We Berry Tally and Martha H. Tally, residents "
                  "of Audrain County in the [State of Missouri...]'. Second witness's given name MARTHA, surname "
                  "Tally. Engine run c046-body-00296__claude-opus__20260904, controls Monroe+Missouri passed.",
     "note": "Supersedes the 3 Sep page-level read of the same line ('Martin H. Talby'): that run used full-page "
             "scale with German-Kurrent exemplar controls; this re-read is a native-resolution band at 3x with "
             "same-page same-style English controls — the re-ask rule 26c permits (new evidence = sharper crop + "
             "style-matched exemplars). Signature-zone read remains unvoted (control swap voided it twice); the "
             "unvoted observation there ('Martha H x Tally, her mark') agrees with this vote."})

# 2. close the conflict
for c in C:
    if c["conflict_id"] == "C046":
        c["status"] = "CLOSED"
        c["closed"] = "2026-09-04"
        c["resolution"] = ("RESOLVED — the second witness is MARTHA H. TALLY. The body text of page 00296 itself, "
            "re-read at native resolution on a tight band with same-page English controls (controls passed, opus, "
            "4 Sep 2026 — reading c046-body-00296-witness-line), reads 'We Berry Tally and Martha H. Tally'. That "
            "vote agrees with THREE independent renderings: the Monroe County Court's certified copy (page 00297, "
            "'Berry and Martha H Tally'), the bounty-land affidavit of 1 Oct 1855 (page 00301, 'Martha H Tally x "
            "her mark'), and the Bureau's 1940 letter (page 00304, 'Martha H. Tally'). The lone dissent — the 3 Sep "
            "page-level engine read 'Martin H. Talby' — was made at whole-page scale with German-Kurrent exemplar "
            "controls and is superseded by the same reader family at better evidence (rule 26c re-ask with sharper "
            "crop + style-matched controls). SURNAME SPELLING REMAINS VARIABLE BY HAND (Tally in the body text and "
            "court copy; 'Gally' per one crowd transcription; initial T/K ambiguous in the signature zone) — the "
            "chart publishes TALLY, the form carried by the certified court copy and the Bureau letter. Martha "
            "signed by mark on the bounty-land affidavit; she and Berry Tally of Audrain County were the widow's "
            "death witnesses; no relationship to the soldier's family was ever stated (pages 00302-00304).")

# 3. correct E0188's note (it names the witnesses as Talby/Martin)
d = byid["E0188"]
d["note"] = str(d.get("note") or "").replace(
    "EYEWITNESSES TO HIS DEATH (Wm Berry Talby and Martin H. Talby of Audrain County, on their affidavit on the same page)",
    "EYEWITNESSES TO HIS DEATH (BERRY TALLY and MARTHA H. TALLY of Audrain County, on their affidavit on the same "
    "page — C046 resolved 4 Sep 2026: the body text reads 'Martha H. Tally', per the tight-crop controlled re-read "
    "and three agreeing documents; the earlier page-level 'Martin' reading is superseded)")
d["note"] += (" || 4 SEP 2026 — C046 CLOSED: witness names corrected to Berry Tally and Martha H. Tally (reading "
              "c046-body-00296-witness-line; court copy media/277; bounty affidavit media/278; Bureau letter media/280).")

# 4. media/247 caption correction
m = sid.get(M247)
if m:
    m["caption"] = str(m["caption"]).replace(
        "witnesses Wm Berry Talby and Martin H. Talby of Audrain County swear",
        "witnesses BERRY TALLY and MARTHA H. TALLY of Audrain County swear (C046 resolved 4 Sep 2026 — tight-crop "
        "controlled re-read; the page-level 'Martin H. Talby' of 3 Sep is superseded)")
    m["caption"] += (" &#8195;4 SEP 2026: the witness line re-read at native resolution (controls passed) gives "
                     "'We Berry Tally and Martha H. Tally' — see reading c046-body-00296-witness-line.")

for path, obj in [(r"\record\conflicts.json", C), (r"\record\events.json", E),
                  (r"\record\readings.json", R), (r"\record\sources.json", S)]:
    json.dump(obj, io.open(WS + path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("C046 closed; readings:", len(R))
