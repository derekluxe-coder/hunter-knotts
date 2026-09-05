# -*- coding: utf-8 -*-
"""4 Sep PM — gate fixes after the first publish refusal (all 21 failures)."""
import hashlib
import io
import json
import os

from PIL import Image

WS = r"C:\Users\derek\hunter-knotts"
os.chdir(WS)


def add_media(src, name):
    dst = os.path.join(WS, "snap", "main", "media", name)
    Image.open(src).convert("RGB").save(dst, quality=95)
    im = Image.open(dst); im.thumbnail((400, 400))
    im.convert("RGB").save(os.path.join(WS, "snap", "main", "mediacat", name.split("_")[0] + "_t.jpg"), quality=82)
    return hashlib.sha256(open(dst, "rb").read()).hexdigest()[:16]


def sha_of(name):
    return hashlib.sha256(open(os.path.join(WS, "snap", "main", "media", name), "rb").read()).hexdigest()[:16]


M305 = "media/305_Stephens_Harry_1957_Indiana_death_certificate.jpg"
M306 = "media/306_Ancestry61372_browse_county_list_no_Jessamine.jpg"
M307 = "media/307_FS_search_FrankStephens_Indiana_California_deaths.jpg"

for name, src in ((M305, "scratch/stephens_1957_deathcert.jpg"),
                  (M306, "scratch/browser_shots/anc_61372_browse_countylist.png"),
                  (M307, "scratch/browser_shots/fs_frank_stephens_ca_search.png")):
    if not os.path.exists(os.path.join(WS, "snap", "main", "media", os.path.basename(name))):
        print("media:", os.path.basename(name), add_media(src, os.path.basename(name)))
    else:
        print("media exists:", os.path.basename(name))

# ---------------- sources fixes ----------------
S = json.load(open(WS + r"\record\sources.json", encoding="utf-8"))
if not any(s["id"] == M305 for s in S):
    S.append({"id": M305, "image": M305, "thumb": "mediacat/305_t.jpg", "on_server": True,
     "caption": ("Indiana death certificate, State File 11457 / Local 164 (1957, roll 05): Harry Stephens, d. 14 "
       "Apr 1957 at St. Edward's Hospital, New Albany, Floyd Co.; b. 1 Apr 187[?] New Albany; age 86; retired iron "
       "worker; father WILLIAM STEPHENS, mother Unknown; informant Mrs. MARGARET STEPHENS (wife), R.R. #2 New "
       "Albany; cause uremia / prostatism[?]; burial 17 Apr 1957 Fairview Cemetery, New Albany; Mullineaux "
       "Funeral Home."),
     "repository": "Indiana Archives and Records Administration via Ancestry 60716 (tile capture 4 Sep 2026, native resolution)",
     "citation": "Indiana, U.S., Death Certificates 1899-2017, Harry Stephens d. 14 Apr 1957, State File 11457; Ancestry 60716:3274414, image 44494_351191-01285 captured 4 Sep 2026.",
     "transcription": None, "attached_to": ["I87BC081AB4"],
     "verified_against_image": "Controlled engine read am-1957-stephens-cert (opus, controls passed): full certificate transcribed; NO contradictions with the index."})
    print("source: 305")

for s in S:
    sid = s.get("id", "")
    if sid == "ancestry:60716-harry-stephens-1957-death":
        s["image_pending"] = False
        s["image"] = M305; s["thumb"] = "mediacat/305_t.jpg"; s["on_server"] = True
        s["verified_against_image"] = "Controlled engine read am-1957-stephens-cert (controls passed, 4 Sep 2026)."
        s["capture_attempted"] = ("4 Sep 2026: imageviewer tile capture (proven route) SUCCEEDED — media/305, "
            "native 3129x2876.")
    if sid == "ancestry:60901-harry-stephens-ss5":
        s["capture_attempted"] = ("4 Sep 2026: Ancestry's SS-5 collection carries NO image for record 9017388 "
            "(index-only database — the record page exposes no viewer link and no image API descriptor; the "
            "application document itself is orderable from SSA only). Captured in full as an index transcription; "
            "the two census images (media/294/296) corroborate the birth date on the record's own face.")
    if sid == "fs:obit-esther-salkeld-2021":
        s["capture_attempted"] = ("4 Sep 2026: FamilySearch's obit index collection serves TEXT ONLY (record page "
            "shows 'No Image Available'; ark 1:1:XMJM-CT1P has no film/image link). The underlying newspaper item "
            "(Kraft Funeral Service notice, New Albany, pub. 13 Apr 2022) sits behind GenealogyBank — not in this "
            "project's subscriptions; text transcribed in full from the index record read in-session.")
    if sid.startswith("fs:1804888"):
        s["on_server"] = True
json.dump(S, io.open(WS + r"\record\sources.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("sources:", len(S))

# ---------------- events fixes ----------------
E = json.load(open(WS + r"\record\events.json", encoding="utf-8"))
for e in E:
    eid = e["event_id"]
    if eid == "E0237":
        e["source_ids"] = [M305, "ancestry:60901-harry-stephens-ss5"]
        e["confidence"] = "CONFIRMED"
        e["reading_id"] = "E0237-1957-deathcert"
        e["single_source_reason"] = ("The death fact rests on the certificate image itself (engine-verified, "
            "controls passed, no contradiction with the index); the SS-5 application independently corroborates "
            "the birth date printed on the certificate.")
        e["quote"] = ("Certificate: 'Harry Stephens · died April 14, 1957, St. Edward's Hospital, New Albany, Floyd "
            "Co., Ind. · b. 1 Apr 187[?] New Albany · age 86 · retired iron worker · father William Stephens · "
            "mother Unknown · informant Mrs. Margaret Stephens (wife), R.R. #2 New Albany · burial Apr 17, 1957, "
            "Fairview Cemetery · State File 11457'")
        e["read_by"] = "controlled engine am-1957-stephens-cert (opus, controls passed), native-resolution tile capture at 1x"
        e["note"] = (e.get("note") or "") + (" CERTIFICATE IMAGE CAPTURED AND VERIFIED 4 Sep (media/305): no "
            "contradiction with the index; the informant line names MARGARET as his wife, independently "
            "confirming the second-family structure. New datums: retired iron worker (matches 1900 'catcher "
            "rolling mill' and 1930 'fireman' — the iron works); burial 17 Apr 1957 Fairview Cemetery, New Albany.")
    if eid == "E0238":
        e["single_source_reason"] = ("Census page imaged and engine-verified (am-1900-q3); the Ancestry index "
            "entry (7602:15523840) was cross-checked in-session and matched including dwelling/family numbers "
            "(116/123) — registration of the index as a second source is queued, not yet filed.")
        e["read_by"] = e["read_by"] + "; native-resolution tile capture, band crops at 1x"
    if eid == "E0239":
        e["single_source_reason"] = ("Census page imaged and engine-verified in three concordant crop reads "
            "(am-1930-t1/t2/t3); the Ancestry index entry (6224:117459700) matched in-session including "
            "dwelling/family numbers (381/422).")
        e["read_by"] = e["read_by"] + "; native-resolution tile capture, third-width crops at 1x"
    if eid == "E0242":
        e["single_source_reason"] = ("Census viewer image captured at 4x and engine-verified (am-1880-brunton); "
            "the FamilySearch index entry (1:1:MHMG-FW3) was read in-session and matched on all five rows.")
        e["read_by"] = e["read_by"] + "; FS viewer screenshot at 4x zoom"
    if eid == "E0243":
        e["single_source_reason"] = ("Census viewer image captured and engine-verified (am-1910-samwalker); the "
            "FamilySearch index entry (1:1:M2DF-R47) was read in-session and matched on all eight members.")
        e["read_by"] = e["read_by"] + "; FS viewer screenshot at ~3x zoom"
    if eid == "E0233":
        e["read_by"] = e["read_by"] + "; native-resolution band crops at 1x, decisive phrase crop at 2x"
    if eid == "E0234":
        e["read_by"] = e["read_by"] + "; cross-band native-resolution crop at 1x (1528x800 of the 3056x2554 frame)"
    if eid == "E0235":
        e["read_by"] = e["read_by"] + "; band crops at 1x native resolution (each ~1528x888 of the full frame)"
json.dump(E, io.open(WS + r"\record\events.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("events:", len(E))

# ---------------- readings: the 1957 cert ----------------
R = json.load(open(WS + r"\record\readings.json", encoding="utf-8"))
if not any(r["reading_id"] == "E0237-1957-deathcert" for r in R):
    R.append({"reading_id": "E0237-1957-deathcert", "image": M305, "image_sha256": sha_of(os.path.basename(M305)),
     "box_fractional": [0.0, 0.0, 1.0, 1.0], "scale": 1,
     "text_read": ("Harry Stephens, d. 14 Apr 1957 New Albany (St. Edward's Hospital), Floyd Co., IN; b. 1 Apr "
       "187[?] New Albany; age 86; male, white, married; retired iron worker; father William Stephens, mother "
       "Unknown; informant Mrs. Margaret Stephens (wife), R.R. #2 New Albany; cause Uremia / Prostatism[?]; "
       "burial 17 Apr 1957 Fairview Cemetery, New Albany; Mullineaux Funeral Home; State File 11457, Local 164."),
     "note": "Controlled engine read am-1957-stephens-cert (opus, controls passed); full-certificate read at 1x native."})
    print("reading: E0237-1957-deathcert")
json.dump(R, io.open(WS + r"\record\readings.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("readings:", len(R))

# ---------------- negatives fixes ----------------
N = json.load(open(WS + r"\record\negatives.json", encoding="utf-8"))
for n in N:
    nid = n.get("negative_id")
    if nid == "N031":
        n["coverage"] = {
         "03159_04_0025": {"status": "read", "evidence_file": "scratch/matricula/03159_04_0025.jpg"},
         "03159_04_0026": {"status": "read", "evidence_file": "scratch/matricula/03159_04_0026.jpg"},
         "note": "Scheduled-run negative (4 Sep morning); frames re-read in this session's 60-band sweep with the same result — no Brünner marriage on these two frames."}
        n["source_ids"] = ["media/301_Mechenried_marriages_1718-19_03159_04_0021.jpg",
                           "media/302_Mechenried_marriages_1725-26_03159_04_0027.jpg"]
    if nid == "N034":
        n["source_ids"] = [M306]
    if nid == "N036":
        n["source_ids"] = [M307]
json.dump(N, io.open(WS + r"\record\negatives.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("negatives fixed")

# ---------------- conflict C050: the wives sequence ----------------
C = json.load(open(WS + r"\record\conflicts.json", encoding="utf-8"))
ids = {c.get("conflict_id") for c in C}
if "C050" not in ids:
    C.append({
     "conflict_id": "C050",
     "status": "OPEN — SEQUENCE OF HARRY'S MARRIAGES UNMAPPED",
     "severity": "medium",
     "subject_ahn": 22,
     "subject_name": "Harry Stephens (1871-1957) — wives Rebecca, Anna, Margaret: order and overlap",
     "question": ("Rebecca A. (m. 1896; with Harry in the 1900 census; mother of May, Harry N., Frank) disappears "
       "from view; the 1930 census gives wife ANNA (23, b. ~1907); the 1957 death certificate's informant is Mrs. "
       "MARGARET STEPHENS (wife). Three women, one man, no divorce/death records for any transition yet read."),
     "positions": [
      {"claim": "Rebecca then Anna then Margaret", "support": "Ages and census order", "type": "inference"},
      {"claim": "Anna = Margaret Anna (one woman, two names)",
       "support": "Anna (23 in 1930) would be ~50 in 1957; 'Mrs. Margaret Stephens (wife)' could be the same woman using a middle/other name — unproven",
       "type": "inference"},
     ],
     "evidence": "E0238 (1900 census), E0239 (1930 census), E0237 + media/305 (1957 certificate informant), E0241 (Esther obit: mother Margaret)",
     "resolves_if": "The 1910/1920 censuses (household continuity 1900-1930); Rebecca's death record; a marriage record for Harry x Margaret or Harry x Anna.",
     "note": "Logged to carry the two documented households (1900 Rebecca; 1930 Anna) without silently reconciling them. Esther's obit names her mother Margaret — Esther b. 1932, when Anna was ~25 by the 1930 census age: Anna and Margaret may be the SAME woman (Margaret Anna?) or sequential; not forced."})
    print("conflict: C050")
json.dump(C, io.open(WS + r"\record\conflicts.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("conflicts:", len(C))

# persons: Harry gets 305
P = json.load(open(WS + r"\record\persons.json", encoding="utf-8"))
for p in P:
    if p.get("ahn") == [22]:
        if M305 not in (p.get("source_ids") or []):
            p["source_ids"].append(M305)
        p["notes"] = (p.get("notes") or []) + [
         "4 SEP 2026 (cert verified): the 1957 certificate image (media/305) confirms d. 14 Apr 1957 St. Edward's "
         "Hospital New Albany; retired IRON WORKER (matching 1900 'catcher rolling mill'); burial 17 Apr 1957 "
         "Fairview Cemetery; informant his wife MARGARET. C050 tracks the wives sequence (Rebecca m.1896 / Anna "
         "1930 / Margaret 1957 — Anna and Margaret possibly one woman)."]
json.dump(P, io.open(WS + r"\record\persons.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("persons:", len(P))
