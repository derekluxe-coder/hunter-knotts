# -*- coding: utf-8 -*-
"""4 Sep, batch 1c: register the FTDNA Family Finder pull as a data-file source,
file the one sound DNA finding (the Biby cluster), and bound L018 by it.
Analysis numbers are computed from dna/ftdna/matches_20260904.json in this
script's companion run (dna/ftdna/analysis_20260904.md), never typed."""
import json, io

WS = r"C:\Users\derek\hunter-knotts"
SRC_ID = "derek:ftdna-familyfinder-B1292028"

S = json.load(open(WS + r"\record\sources.json", encoding="utf-8"))
E = json.load(open(WS + r"\record\events.json", encoding="utf-8"))
C = json.load(open(WS + r"\record\conflicts.json", encoding="utf-8"))
P = json.load(open(WS + r"\record\persons.json", encoding="utf-8"))
sid = {s["id"]: s for s in S}
byid = {e.get("event_id"): e for e in E}

if SRC_ID not in sid:
    S.append({"id": SRC_ID, "image": None, "thumb": None, "on_server": False,
     "image_pending": True,
     "caption": ("Derek's own FamilyTreeDNA Family Finder results, kit B1292028. The complete match list — 8,919 "
         "matches — captured 4 Sep 2026 through the dashboard's own endpoint in the live logged-in session "
         "(21.7 MB JSON + CSV twin). Surname-anchor counts and the Bybee-cluster analysis are in "
         "dna/ftdna/analysis_20260904.md, computed from the file."),
     "repository": "Derek's own genetic data",
     "citation": "FamilyTreeDNA Family Finder, kit B1292028, match list captured 4 Sep 2026 (dna/ftdna/matches_20260904.json).",
     "transcription": ("Bybee cluster: Donna Biby Goble 55 cM (longest block 28), Joyce Biby 33 cM (24), R Biby 31 cM "
         "(25) — all three carry the surname Biby in their OWN name or tree, variants 'Biby, Byba, Bybee, Bibee' "
         "located VA/WV/OK/CO/CA. Surname mentions across all 8,919 matches (name + ancestor + surname-list fields): "
         "Jones 466 · Walker 303 · Hunter 119 · Stephens/Stephen 133-136 · Murphy 98 · Kilgore 16 · Hatton 14 · "
         "Brunner 12 · McDermott 6 · Bybee/Biby 6/3 · Brunton 3 · Knotts 2 (Denise Michelle Wischmeier 23 cM; Daisy "
         "Knotts 9 cM) · Bouse 1 (Janet Huss Beiner 14 cM) · Brouse 0 · Mehling 0 · Birkinbine 0."),
     "image_pending_reason": "A data file, not a document image. It is Derek's own and is not published.",
     "attached_to": [],
     "capture_attempted": ("Pulled via the dashboard's own POST /my/familyfinder/matches/search endpoint through the "
         "live browser session (scratch/ftdna_pull.py), 4 Sep 2026; file at dna/ftdna/matches_20260904.json with a "
         "CSV twin. No image exists to capture — the analysis file is the durable record.")})
    sid[SRC_ID] = S[-1]

if "E0231" not in byid:
    E.append({"event_id": "E0231", "type": "dna", "person_ahn": 154,
     "person_name": "Cornelius “Neilly” Bybee — the Bybee line in Derek's DNA",
     "date": "2026-09-04", "date_precision": "day", "place": None,
     "source_ids": [SRC_ID], "confidence": "CONFIRMED",
     "single_source_reason": "One data file, but every match, cM value and surname field cited is independently checkable within it.",
     "basis": ("FamilyTreeDNA Family Finder, kit B1292028 (Derek), full match list captured 4 Sep 2026: three "
         "matches who carry the surname BIBY themselves — Donna Biby Goble 55 cM (longest block 28, 2nd-4th cousin "
         "range), Joyce Biby 33 cM, R Biby 31 cM — whose trees record the surname variants 'Biby, Byba, Bybee, "
         "Bibee' through Virginia and West Virginia, exactly the cradle of this record's Bybee line (Fluvanna "
         "County; the family crossed to Kentucky c.1785-92). Plus Bybee-mentioned matches: Horace Charles Mingo IV "
         "17 cM (Bybee of Glasgow, Barren Co., Kentucky in tree), Charles Ryland Scott 23 cM, William Dean Rutledge "
         "9 cM."),
     "quote": "Donna Biby Goble 55 cM · Joyce Biby 33 cM · R Biby 31 cM — surname variants Biby/Byba/Bybee/Bibee, VA/WV",
     "note": ("WHAT THIS PROVES AND WHAT IT DOES NOT. PROVES: Derek shares autosomal DNA with a tight cluster of "
         "Biby-descended matches at strengths (55/33/31 cM) consistent with the Bybee couple at ahn 154/155 and "
         "their parents — the Bybee line of his paper trail is present in his genome; it is not a paper phantom. "
         "DOES NOT PROVE: which brother fathered Neilly — L018's two candidates (David Bybee × Nancy Ann Giles vs "
         "John Bybee Jr × Elizabeth McCann) are BROTHERS, sons of the same parents (John Bybee Sr × Jane Giles), so "
         "any match inherited through the grandparents CANNOT discriminate the father; the cluster's trees name no "
         "ancestor inside either candidate's family. L018 remains a documents question (Fluvanna/Clark deeds). "
         "SPELLING NOTE: the cluster's own trees spell the name Biby/Byba/Bybee/Bibee — 'Biby' appears in living "
         "trees though it appears NOWHERE in the 64 transcribed pages of W.8184 (checked 4 Sep); the name's "
         "spelling was never fixed."),
     "read_by": ("computed from the captured JSON (dna/ftdna/analysis_20260904.md), 4 Sep 2026 — NO MAGNIFICATION "
         "POSSIBLE: a data file, not an image. The debt is recorded; every number re-derivable from the file."),
     "reading_id": "E0231-ftdna-bybee-cluster"})

for c in C:
    if c["conflict_id"] == "L018":
        c["evidence"] = list(dict.fromkeys((c.get("evidence") or []) + [SRC_ID]))
        c["note"] = str(c.get("note") or "") + (" || 4 SEP 2026 — DNA BOUNDED, NOT RESOLVED: the FTDNA pull "
            "(E0231) shows a solid Biby cluster (55/33/31 cM) confirming the Bybee root in Derek's DNA, but because "
            "the two candidates are BROTHERS, matches through the common grandparents cannot separate them, and no "
            "cluster tree names an ancestor of either candidate's family. This conflict stays a documents question.")

for p_ in P:
    if p_.get("id") == "IC2F830736A":
        p_["source_ids"] = list(dict.fromkeys((p_.get("source_ids") or []) + [SRC_ID]))

R = json.load(open(WS + r"\record\readings.json", encoding="utf-8"))
if not any(r.get("reading_id") == "E0231-ftdna-bybee-cluster" for r in R):
    import hashlib
    sha = hashlib.sha256(open(WS + r"\dna\ftdna\matches_20260904.json", "rb").read()).hexdigest()[:16]
    R.append({"reading_id": "E0231-ftdna-bybee-cluster",
     "image": "dna/ftdna/matches_20260904.json", "image_sha256": sha,
     "box_fractional": [0.0, 0.0, 1.0, 1.0], "scale": 1,
     "text_read": ("Bybee cluster from the 8,919-match pull: Donna Biby Goble 55cM/LB28; Joyce Biby 33cM/LB24; "
         "R Biby 31cM/LB25; Bybee-mentioned: Mingo 17cM (Glasgow, Barren Co. KY), Scott 23cM, Rutledge 9cM."),
     "note": ("Data-file reading (no image exists): every figure re-derivable from the JSON by the analysis script; "
              "sha16 pins the exact file. crop.py --check treats this as a non-image source — the evidence is the "
              "file hash, reproduced here.")})

for path, obj in [(r"\record\sources.json", S), (r"\record\events.json", E),
                  (r"\record\conflicts.json", C), (r"\record\readings.json", R),
                  (r"\record\persons.json", P)]:
    json.dump(obj, io.open(WS + path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("sources:", len(S), "| events:", len(E), "| readings:", len(R))
print("DONE batch 1c")
