# -*- coding: utf-8 -*-
"""4 Sep evening registration, batch 3 — 1910/1920 Stephens censuses (C050)."""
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
    return hashlib.sha256(open(os.path.join(WS, "snap", "main", "media", os.path.basename(name)), "rb").read()).hexdigest()[:16]

M319 = "media/319_1920_census_Stephens_Harry_ RebeccaAnn_OliverF_NewAlbany.jpg"
M319 = "media/319_1920_census_Stephens_Harry_RebeccaAnn_OliverF_NewAlbany.jpg"
M320 = "media/320_1910_census_Stephens_Harry_boarder_Farmer_NewAlbany.jpg"
for name, src in {M319: "scratch/browser_shots/fs_1920_zoom_probe.png",
                  M320: "scratch/browser_shots/fs_1910_stephens_boarder2.png"}.items():
    if not os.path.exists(os.path.join(WS, "snap", "main", "media", os.path.basename(name))):
        print("media written:", os.path.basename(name), add_media(src, os.path.basename(name)))
    else:
        print("media exists:", os.path.basename(name), sha_of(name))

S = json.load(open(WS + r"\record\sources.json", encoding="utf-8"))
have = {s["id"] for s in S}

def add_src(sid, **kw):
    if sid not in have:
        S.append(dict(id=sid, **kw)); have.add(sid); print("source:", sid)

add_src(M319, image=M319, thumb="mediacat/319_t.jpg", on_server=True,
 caption=("1920 U.S. census, New Albany Ward 7, Floyd Co., Indiana, ED 82, sheet 15B, dwelling 338, line 54 (T625) "
   "— INDEX-READ with viewer capture: Harry Stephens head 48 b.Indiana (father b. England, mother b. Virginia), "
   "wife Rebecca Ann 42 b.Indiana, son [Harry N.?] 20, son OLIVER F. 3. Engine read confirms the page and the "
   "48/42/20/3 age cluster on the image; column-level transcription unresolvable at delivered zoom (named follow-up)."),
 repository="NARA T625 via FamilySearch ark 1:1:MF79-SNH (viewer screenshot, 4 Sep 2026)",
 citation="1920 U.S. Census, New Albany Ward 7, Floyd, Indiana; ED 82, sh.15B, dw.338 ln.54; FS ark:/61903/1:1:MF79-SNH; captured 4 Sep 2026.",
 transcription=("Harry Stephens head M 48 b.Indiana fa.England mo.Virginia | Rebecca Ann Stephens wife F 42 | "
   "[?] Stephens son M 20 | Oliver F Stephens son M 3"),
 attached_to=["I87BC081AB4", "P0186"],
 verified_against_image="Engine reads fs1920-stephens-household x2 (controls passed both; tier B): page confirmed, age cluster 48/42/20/3 visible, per-column rows need closer crops.")

add_src(M320, image=M320, thumb="mediacat/320_t.jpg", on_server=True,
 caption=("1910 U.S. census, New Albany Ward 6, Floyd Co., Indiana, ED 79, sheet 4A (T624) — INDEX-READ with viewer "
   "capture: Harry Stephens, 39, b. Indiana, MARRIED, RELATIONSHIP: BOARDER in the household of John F. Farmer (25, "
   "Kentucky) and Emma Farmer. No wife present in the household. Engine read confirms the correct film image "
   "(296/950, Harry indexed in sidebar); rows unresolvable at delivered zoom (named follow-up). Father b. England, "
   "mother b. Pennsylvania (index)."),
 repository="NARA T624 via FamilySearch ark 1:1:MKGV-87R (viewer screenshot, 4 Sep 2026)",
 citation="1910 U.S. Census, New Albany Ward 6, Floyd, Indiana; ED 79, sh.4A; FS ark:/61903/1:1:MKGV-87R; captured 4 Sep 2026.",
 transcription=("Harry Stephens boarder M 39 b.Indiana married fa.England mo.Pennsylvania (household of John F. Farmer 25 KY + Emma Farmer)"),
 attached_to=["I87BC081AB4"],
 verified_against_image="Engine read fs1910-stephens-boarder (controls passed; tier SINGLE): correct image confirmed, row-level detail needs closer crops.")

json.dump(S, io.open(WS + r"\record\sources.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("sources:", len(S))

# ---------------- events ----------------
E = json.load(open(WS + r"\record\events.json", encoding="utf-8"))
eids = {e["event_id"] for e in E}
nums = [int(x["event_id"][1:]) for x in E if x["event_id"].startswith("E") and x["event_id"][1:].isdigit()]
n = max(nums) + 1

if "E0246" not in eids:
    E.append(dict(event_id="E%04d" % n, type="household",
     person_ahn=22, person_name="Harry Stephens",
     date="1920-01", date_precision="month",
     place="New Albany Ward 7, Floyd County, Indiana (ED 82, sheet 15B, dwelling 338, line 54)",
     source_ids=[M319], confidence="PROBABLE",
     basis=("1920 census index (FS 1:1:MF79-SNH) with the viewer image captured: Harry head 48, wife REBECCA ANN 42, "
       "son 20 (Harry N., b. Feb 1900 — age matches exactly), son OLIVER F. 3. Engine read (tier B, controls passed) "
       "confirms the page and the 48/42/20/3 age cluster. Rebecca is STILL Harry's wife in 1920 with a 3-year-old in "
       "the house — nine years before the 1930 census shows young second wife Anna."),
     quote=("Harry Stephens head M 48 b.Indiana | Rebecca Ann Stephens wife F 42 | [?] Stephens son M 20 | "
       "Oliver F Stephens son M 3"),
     note=("OLIVER F (b. ~1917) is the likely identity of the 'Frank (13)' in the 1930 household (E0239) — Oliver "
       "FRANK — which would make him REBECCA's son, Harry and May's FULL sibling, and the 'Frank Stephens of "
       "Concord, Calif.' named in May's 1974 obit (P0177). This chain is an INFERENCE recorded for testing, NOT a "
       "link: the test is the 1930 household's Frank read at column level, or Oliver's own records (SSDI, CA death "
       "index b.~1917). Mother-birthplace variants across censuses: 1880 Ohio, 1900 Indiana(image)/Pennsylvania(index), "
       "1910 Pennsylvania, 1920 Virginia — informant variance, not forced."),
     read_by="index read 4 Sep evening + engine reads fs1920-stephens-household x2 (controls passed)",
     single_source_reason="Census index read with image captured and page identity engine-confirmed; column-level row verification is the named follow-up."))
    print("event E%04d added (1920 household)" % n); n += 1

if "E0247" not in eids:
    E.append(dict(event_id="E%04d" % n, type="residence",
     person_ahn=22, person_name="Harry Stephens",
     date="1910-04", date_precision="month",
     place="New Albany Ward 6, Floyd County, Indiana (ED 79, sheet 4A — boarding in the John F. Farmer household)",
     source_ids=[M320], confidence="PROBABLE",
     basis=("1910 census index (FS 1:1:MKGV-87R) with viewer image captured: Harry Stephens 39, married, BOARDER in "
       "the household of John F. Farmer (25, KY) + Emma. Wife Rebecca is NOT in this household — a residential "
       "separation a decade before the 1930 second-family census, with the 1920 census (E0246) showing a "
       "reconciliation-or-continuation (Rebecca Ann still wife)."),
     quote="Harry Stephens boarder M 39 b.Indiana married fa.England mo.Pennsylvania",
     note=("C050-relevant: the wives sequence is now Rebecca (m.1896; 1900 together; 1910 he boards alone, still "
       "'married'; 1920 together with a 3-year-old) -> Anna (1930 age 23; 1940) -> Margaret (1957 certificate "
       "informant 'wife'). Whether Anna followed a divorce or Rebecca's death is UNRESOLVED; Rebecca's death record "
       "is a named route (she would be ~46-50 in the mid-1920s)."),
     read_by="index read 4 Sep evening + engine read fs1910-stephens-boarder (controls passed)",
     single_source_reason="Census index read with image captured and page identity engine-confirmed; row-level verification is the named follow-up."))
    print("event E%04d added (1910 boarder)" % n)

json.dump(E, io.open(WS + r"\record\events.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------------- person P0186 Oliver F ----------------
P = json.load(open(WS + r"\record\persons.json", encoding="utf-8"))
if not any((x.get("id") or x.get("person_id")) == "P0186" for x in P):
    P.append(dict(id="P0186", ahn=[], name="Oliver F. Stephens",
      living=False, life_string="b. ~1917 · New Albany, Indiana",
      life_parsed={"birth_year": 1917, "death_year": None},
      father_id="P0022", mother_id="P0023", confidence="PROBABLE",
      source_ids=[M319],
      notes=["4 SEP 2026 (evening) — son 'Oliver F Stephens, 3' in the 1920 census household of Harry x Rebecca Ann "
        "(E0246). INFERENCE, recorded for testing not linking: Oliver FRANK is plausibly the 'Frank (13)' of the "
        "1930 household (E0239) and the 'Frank Stephens of Concord, Calif.' of May's 1974 obit (P0177) — if so he is "
        "Harry + Rebecca's son and May's FULL brother, and P0177's life dates close with his own records (SSDI/CA "
        "index b.~1917). The test: column-level read of the 1930 Frank row, or Oliver's own records."],
      kin_raw=None, page={"id": "ofstephens", "t": "p", "yr": "b. ~1917", "src": "1920 census (media/319)"}))
    print("P0186 Oliver F. Stephens added")
json.dump(P, io.open(WS + r"\record\persons.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

IM = json.load(open(WS + r"\record\idmap.json", encoding="utf-8"))
if IM.get("next", 0) <= 186:
    IM["next"] = 187
json.dump(IM, io.open(WS + r"\record\idmap.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------------- C050 update ----------------
C = json.load(open(WS + r"\record\conflicts.json", encoding="utf-8"))
for x in C:
    if x.get("conflict_id") == "C050":
        x["text"] = (x.get("text") or "") + (" | 4 SEP EVENING: the sequence now has all its data points — "
          "Rebecca (m. 1896; together 1900; 1910 Harry a MARRIED BOARDER in the Farmer household, no wife present, "
          "E0247; 1920 Rebecca Ann still wife with son Oliver F 3, E0246) -> Anna (1930 age 23; 1940 census index "
          "spouse 'Anna' with children William, Ester L, Nettie M, Henry) -> Margaret (1957 death-certificate "
          "informant 'wife'). Open: Rebecca's death/divorce record (would date the Anna union; Frank-of-1930 b.~1917 "
          "while Rebecca was still wife in 1920 is consistent with Oliver F = that child).")
        x["status"] = "open"
        print("C050 updated")
json.dump(C, io.open(WS + r"\record\conflicts.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------------- readings ----------------
R = json.load(open(WS + r"\record\readings.json", encoding="utf-8"))
rids = {r["reading_id"] for r in R}
if "E0246-1920-stephens-household" not in rids:
    R.append(dict(reading_id="E0246-1920-stephens-household", image=M319, image_sha256=sha_of(M319),
                  box_fractional=[0.0, 0.0, 1.0, 1.0], scale=1,
                  text_read="Stephens household PRESENT on sheet (sidebar confirms Harry male ~48 + spouse; census rows show age cluster 48/42/20/3 with Indiana birthplace; per-column transcription unresolvable without a closer crop)",
                  note="Engine reads fs1920-stephens-household x2 (controls passed; tier B). Full-page viewer capture; the column-level crop is the named follow-up."))
if "E0247-1910-boarder" not in rids:
    R.append(dict(reading_id="E0247-1910-boarder", image=M320, image_sha256=sha_of(M320),
                  box_fractional=[0.0, 0.0, 1.0, 1.0], scale=1,
                  text_read="page confirmed correct (Indiana 1910, img 296/950); Harry indexed in sidebar age 3[?] M; full handwritten row transcription unresolvable at this zoom level",
                  note="Engine read fs1910-stephens-boarder (controls passed; tier SINGLE). Column-level crop is the named follow-up."))
json.dump(R, io.open(WS + r"\record\readings.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("readings:", len(R))
