# -*- coding: utf-8 -*-
"""4 Sep evening (Derek-awake interactive session) registration — newspapers.com
clock batch + the 1880 Stephens row re-read.

EVERY quote below comes from engine runs in scratch/vision_test/engine/runs.json
(ids cited per item). Two runs failed controls on crop geometry twice each
(concordant answers) — flagged in their source/readings entries, never silently
upgraded. Nothing from uncontrolled vision channels entered this batch: an
uncontrolled reader fabricated plausible transcripts earlier this session and
the engine controls caught it; those fabrications were discarded whole.
"""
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

MEDIA = {
    "media/311_JJ_1908-12-11_p2_Walker_match_PerrySchool_honorroll.jpg": "scratch/browser_shots/jj_1112_zoom3.png",
    "media/312_JJ_1908-12-18_p3_Walker_match_AlexanderWalker_property.jpg": "scratch/browser_shots/jj_1218_p3_hit1.png",
    "media/313_JJ_1908-12-18_p2_Walker_match_church_list.jpg": "scratch/browser_shots/jj_1218_p2_hit2.png",
    "media/314_JJ_1908-12-25_p1_Walker_match_election_officers.jpg": "scratch/browser_shots/jj_1225_hit1.png",
    "media/315_JJ_1928-12-21_p5_Walker_match_BaptistNotes.jpg": "scratch/browser_shots/pollysw_d1221_p5_m1.png",
    "media/316_JJ_1928-12-28_p1_Walker_match_AndrewsNC_visit.jpg": "scratch/browser_shots/pollysw_d1228_p1_m2.png",
    "media/317_ConcordTranscript_1977-11-30_p11_FrankStephens_AllPac8.jpg": "scratch/browser_shots/frank_obit_mid.png",
    "media/318_ConcordTranscript_1976-06-04_p3_FrankStephens_scientist_list.jpg": "scratch/browser_shots/frank_ct_1976.png",
}
shas = {}
for name, src in MEDIA.items():
    base = os.path.basename(name)
    if not os.path.exists(os.path.join(WS, "snap", "main", "media", base)):
        shas[name] = add_media(src, base)
        print("media written:", base)
    else:
        shas[name] = hashlib.sha256(open(os.path.join(WS, "snap", "main", "media", base), "rb").read()).hexdigest()[:16]
        print("media exists:", base)

M311 = "media/311_JJ_1908-12-11_p2_Walker_match_PerrySchool_honorroll.jpg"
M312 = "media/312_JJ_1908-12-18_p3_Walker_match_AlexanderWalker_property.jpg"
M313 = "media/313_JJ_1908-12-18_p2_Walker_match_church_list.jpg"
M314 = "media/314_JJ_1908-12-25_p1_Walker_match_election_officers.jpg"
M315 = "media/315_JJ_1928-12-21_p5_Walker_match_BaptistNotes.jpg"
M316 = "media/316_JJ_1928-12-28_p1_Walker_match_AndrewsNC_visit.jpg"
M317 = "media/317_ConcordTranscript_1977-11-30_p11_FrankStephens_AllPac8.jpg"
M318 = "media/318_ConcordTranscript_1976-06-04_p3_FrankStephens_scientist_list.jpg"

# ---------------- sources ----------------
S = json.load(open(WS + r"\record\sources.json", encoding="utf-8"))
have = {s["id"] for s in S}

def add_src(sid, **kw):
    if sid not in have:
        S.append(dict(id=sid, **kw)); have.add(sid); print("source:", sid)

add_src(M311, image=M311, thumb="mediacat/311_t.jpg", on_server=True,
 caption=("The Jessamine Journal (Nicholasville, Ky.), Friday 11 Dec 1908, page 2 — the issue's ONLY 'Walker' "
   "match: 'Rose Walker' in the Perry School Roll of Honor for November. NOT a death notice. Third of five "
   "post-death issues swept for a W. W. Walker obituary (N035). Control: 'Nicholasville' returns 4 matches "
   "across pages 1/2/3/5 of the same issue, proving full indexing."),
 repository="Newspapers.com, The Jessamine Journal 21106 (viewer screenshot at zoom, 4 Sep 2026)",
 citation="The Jessamine Journal, 11 Dec 1908, p.2; newspapers.com image 1013081928; search-hit view captured 4 Sep 2026.",
 transcription=None, attached_to=[],
 verified_against_image="Controlled engine read jjr-1112-p2 (controls passed): honor-roll entry with full class list.")

add_src(M312, image=M312, thumb="mediacat/312_t.jpg", on_server=True,
 caption=("The Jessamine Journal, 18 Dec 1908, page 3 — Walker match 1 of 2 that issue: Alexander Walker's "
   "purchase-and-resale of the W. O. Bradley homestead in LANCASTER (Garrard Co.). A Garrard County item, not "
   "our Jessamine William W. Walker; not a death notice."),
 repository="Newspapers.com, The Jessamine Journal 21106 (viewer screenshot, 4 Sep 2026)",
 citation="The Jessamine Journal, 18 Dec 1908, p.3; newspapers.com image 1013081935; captured 4 Sep 2026.",
 transcription=None, attached_to=[],
 verified_against_image="Controlled engine read jjr-1218-p3 (controls passed, re-ask with wider control crop).")

add_src(M313, image=M313, thumb="mediacat/313_t.jpg", on_server=True,
 caption=("The Jessamine Journal, 18 Dec 1908, page 2 — Walker match 2 of 2 that issue: a denomination-keyed "
   "church membership/delegate roster ('[L./J.] Walker' after 'L. Campbell'). Not a death notice."),
 repository="Newspapers.com, The Jessamine Journal 21106 (viewer screenshot, 4 Sep 2026)",
 citation="The Jessamine Journal, 18 Dec 1908, p.2; newspapers.com image 1013081934; captured 4 Sep 2026.",
 transcription=None, attached_to=[],
 verified_against_image="Controlled engine read jjr-1218-p2 (controls passed, re-ask with wider control crop).")

add_src(M314, image=M314, thumb="mediacat/314_t.jpg", on_server=True,
 caption=("The Jessamine Journal, 25 Dec 1908, page 1 — the issue's ONLY 'Walker' match: an election-notice "
   "roster naming 'Walker' as SULPHUR WELL precinct sheriff and (per the second concordant read) 'W. J. Walker' "
   "in a Public Sales land-execution notice. Not a death notice. CAVEAT: two concordant engine answers; the "
   "control crop missed the highlighted word in both runs (crop geometry) — verification tier below controls-passed."),
 repository="Newspapers.com, The Jessamine Journal 21106 (viewer screenshot, 4 Sep 2026)",
 citation="The Jessamine Journal, 25 Dec 1908, p.1; newspapers.com image 1013081940; captured 4 Sep 2026.",
 transcription=None, attached_to=[],
 verified_against_image="Engine reads jjr-1225-p1 x2 (answers concordant: election-officer list + public-sales notice; controls failed on crop geometry both times — re-capture with the match centered is the named route to a passing read).")

add_src(M315, image=M315, thumb="mediacat/315_t.jpg", on_server=True,
 caption=("The Jessamine Journal, 21 Dec 1928, page 5 — Walker match in the Polly-death window (Dec 1928): "
   "'BAPTIST NOTES … Rev. William Walker of Lexington will preach at both morning and evening services.' A "
   "Lexington preacher, not a Jessamine death notice."),
 repository="Newspapers.com, The Jessamine Journal 21106 (viewer screenshot, 4 Sep 2026)",
 citation="The Jessamine Journal, 21 Dec 1928, p.5; newspapers.com image 1013063852; captured 4 Sep 2026.",
 transcription=None, attached_to=[],
 verified_against_image="Controlled engine read jjr-1928-d1221-p5 (controls passed, re-ask with wider control crop).")

add_src(M316, image=M316, thumb="mediacat/316_t.jpg", on_server=True,
 caption=("The Jessamine Journal, 28 Dec 1928, page 1 — one of only TWO 'Mary Walker' phrase matches in the "
   "whole Nov 1928–Jan 1930 span: 'Miss Mary H.[/D.] Walker was called to her home in Andrews, N. C. this week "
   "on account of the death of her grandmother.' A visiting schoolteacher, not Mrs. Mary 'Polly' Walker. "
   "CAVEAT: two concordant engine answers (middle initial read H then D); controls failed on crop geometry "
   "both times."),
 repository="Newspapers.com, The Jessamine Journal 21106 (viewer screenshot, 4 Sep 2026)",
 citation="The Jessamine Journal, 28 Dec 1928, p.1; newspapers.com image 1013063854; captured 4 Sep 2026.",
 transcription=None, attached_to=[],
 verified_against_image="Engine reads jjr-1928-d1228-p1-m2 x2 (concordant; controls failed on crop geometry — same named route).")

add_src(M317, image=M317, thumb="mediacat/317_t.jpg", on_server=True,
 caption=("Concord Transcript (Concord, California), 30 Nov 1977, page 11 — one of that paper's only two "
   "'Frank Stephens' matches 1974–1977: the All-Pac-8 COLLEGE FOOTBALL selections article; 'Frank Stephens' = "
   "Second Team All-Pac-8 linebacker (UCLA). NOT our Frank Stephens (P0177, brother of May/Harry, b. Indiana, "
   "in Concord by 1974) and NOT an obituary. The Concord Transcript obituary route closes negative."),
 repository="Newspapers.com, Concord Transcript 27623 (viewer screenshot, 4 Sep 2026)",
 citation="Concord Transcript, 30 Nov 1977, p.11; newspapers.com image 745854419; captured 4 Sep 2026.",
 transcription=None, attached_to=["P0177"],
 verified_against_image="Controlled engine reads frank-obit-1977-ct (first run VOIDed by its own control — the reader saw the sports page and refused to invent an obituary; re-ask with wider control crop PASSED).")

add_src(M318, image=M318, thumb="mediacat/318_t.jpg", on_server=True,
 caption=("Concord Transcript, 4 Jun 1976, page 3 — the paper's other 'Frank Stephens' match: 'Dr. Frank "
   "Stephens, Senior Staff Scientist, Lawrence Berkeley Lab' in a printed alphabetical endorsement list of "
   "scientists. A Berkeley scientist, not our Frank. CAVEAT: two concordant engine answers; controls failed on "
   "crop geometry both times."),
 repository="Newspapers.com, Concord Transcript 27623 (viewer screenshot, 4 Sep 2026)",
 citation="Concord Transcript, 4 Jun 1976, p.3; newspapers.com image 745838226; captured 4 Sep 2026.",
 transcription=None, attached_to=["P0177"],
 verified_against_image="Engine reads frank-bday-1976-ct x2 (concordant; controls failed on crop geometry).")

json.dump(S, io.open(WS + r"\record\sources.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("sources:", len(S))

# ---------------- events ----------------
E = json.load(open(WS + r"\record\events.json", encoding="utf-8"))
for x in E:
    if x["event_id"] == "E0240":
        x.update(
         confidence="CONFIRMED",
         reading_id="E0240-1880-stephens-household",
         basis=("1880 census page re-sliced as FIVE full-width horizontal bands (the vertical-strip geometry had "
           "failed); the household sits in the bottom band and was read by a CONTROLS-PASSED sonnet band read "
           "(s1880-band4) plus a decisive opus re-read (s1880-band4-decisive, controls passed): dwelling 21 "
           "[index said 91] family 108, W. H. Stephens Sr (50, Supt Roll Mill, b. England, parents England/England), "
           "wife Filinda (47, Keeping House, b. Ohio), sons 16 and 12, daughter Bessie (10), and Harry (8) as son. "
           "The parents' names are INDEPENDENTLY stated by Harry's own SS-5 (father William G Stephens, mother "
           "Felinda Johnson). Two records agreeing -> CONFIRMED; ahn slots 44/45 may now be set (see P0185/P0181)."),
         quote=("Stephen[s] 21/108 — W. H. Sr M 50 Supt Roll Mill Eng/Eng/Eng; Filinda Wife F 47 Keeping House; "
           "W. S. [Isaac?] Son M 16 Man R. Mill; C. J. [Mo…?] [F?] 12; Bessie Dau F 10; Harry M 8. "
           "Above: [Miller?] (Martin 51 / Eliza 51). Below: not on strip."),
         note=("VARIANCES recorded, not forced: dwelling reads 21 vs index 91; the 16-year-old son reads 'W. S. "
           "[Isaac?]' vs index 'U. S. Grant'; the 12-year-old 'C. J.' vs index 'C. P. Morten 13'. The load-bearing "
           "rows — head b. England, wife Filinda b. Ohio, Harry son age 8 — are unambiguous in both the band read "
           "and the decisive re-read. Replaces the failed vertical-strip attempt of the prior session."),
         read_by="controlled engine: s1880-band4 (sonnet, controls passed) + s1880-band4-decisive (opus, controls passed); full-width horizontal bands at native resolution",
         single_source_reason=None)
        x.pop("single_source_reason", None)
        print("event E0240 upgraded")

def next_eid():
    nums = [int(x["event_id"][1:]) for x in E if x["event_id"].startswith("E") and x["event_id"][1:].isdigit()]
    return "E%04d" % (max(nums) + 1)

EID = next_eid()
E.append(dict(event_id=EID,
 type="parentage", person_ahn=22, person_name="Harry Stephens",
 date="1880-06-01", date_precision="month",
 place="New Albany, Floyd County, Indiana (dwelling 21[/91], family 108, Lower Seventh St)",
 source_ids=["media/296_Stephens_1880_census_WmH_Filinda_Harry_NewAlbany.jpg", "ancestry:60901-harry-stephens-ss5"],
 confidence="CONFIRMED", reading_id="E0240-1880-stephens-household",
 basis=("Harry Stephens (ahn 22) is the 8-year-old SON in the 1880 New Albany household of W. H. Stephens Sr "
   "(50, b. England) and wife Filinda (47, b. Ohio) — engine-verified census rows (E0240). His OWN SS-5 "
   "application names father 'William G Stephens' and mother 'Felinda Johnson'. Two independent records, one "
   "made by the man himself: the parent links are CONFIRMED. Chart slots 44/45 set on P0185/P0181."),
 quote=("1880 census: 'W. H. Sr M 50 … Eng/Eng/Eng; Filinda Wife F 47 Keeping House; … Harry M 8' (son) | "
   "SS-5: 'Father: William G Stephens | Mother: Felinda Johnson'"),
 note=("The initial variant (census 'Wm. H. Stephen' vs SS-5 'William G Stephens') is recorded, not forced. "
   "E0238's mother-birthplace variance (1900 image Indiana / index Pennsylvania / 1880 Ohio) remains an "
   "informant-variance note on E0238."),
 read_by="E0240 band reads (controls passed) + SS-5 index read 4 Sep (prior session)"))
print("event added:", EID)
json.dump(E, io.open(WS + r"\record\events.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------------- persons ----------------
P = json.load(open(WS + r"\record\persons.json", encoding="utf-8"))
for x in P:
    if x["id"] == "P0185":
        x["ahn"] = [44]
        x["confidence"] = "CONFIRMED"
        x["source_ids"] = list(dict.fromkeys(x.get("source_ids", []) + ["media/296_Stephens_1880_census_WmH_Filinda_Harry_NewAlbany.jpg", "ancestry:60901-harry-stephens-ss5"]))
        x["notes"] = x.get("notes", []) + [
         "4 SEP 2026 (evening) — LINK RAISED TO CONFIRMED, AHN 44 SET: the 1880 census rows were engine-verified "
         "by the full-width horizontal band re-read (E0240, controls passed on both the sonnet band and the opus "
         "decisive): head 'W. H. Sr M 50 Supt Roll Mill b. England', with our Harry (8) as son; Harry's own SS-5 "
         "names 'William G Stephens'. Two records, one his own application — the strongest parent proof available "
         "short of a birth register."]
        print("P0185 raised CONFIRMED ahn 44")
    if x["id"] == "P0181":
        x["ahn"] = [45]
        x["confidence"] = "CONFIRMED"
        x["source_ids"] = list(dict.fromkeys(x.get("source_ids", []) + ["media/296_Stephens_1880_census_WmH_Filinda_Harry_NewAlbany.jpg", "ancestry:60901-harry-stephens-ss5"]))
        x["notes"] = x.get("notes", []) + [
         "4 SEP 2026 (evening) — LINK RAISED TO CONFIRMED, AHN 45 SET: 'Filinda Wife F 47 Keeping House b. Ohio' "
         "engine-verified in the 1880 household beside our Harry (8) as son (E0240, controls passed), and Harry's "
         "own SS-5 names 'Felinda Johnson'. The 1900 mother-birthplace variance (Indiana/Pennsylvania) stays "
         "recorded on E0238 as informant variance."]
        print("P0181 raised CONFIRMED ahn 45")
json.dump(P, io.open(WS + r"\record\persons.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

IM = json.load(open(WS + r"\record\idmap.json", encoding="utf-8"))
IM["by_ahn"]["44"] = "P0185"
IM["by_ahn"]["45"] = "P0181"
json.dump(IM, io.open(WS + r"\record\idmap.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("idmap 44/45 set")
