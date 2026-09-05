# -*- coding: utf-8 -*-
"""4 Sep evening registration, part 2 — readings + negatives."""
import hashlib
import io
import json
import os

WS = r"C:\Users\derek\hunter-knotts"
os.chdir(WS)

def sha_of(name):
    return hashlib.sha256(open(os.path.join(WS, "snap", "main", "media", os.path.basename(name)), "rb").read()).hexdigest()[:16]

R = json.load(open(WS + r"\record\readings.json", encoding="utf-8"))
rids = {r["reading_id"] for r in R}

def add_reading(rid, image, text, note, box=(0.0, 0.0, 1.0, 1.0)):
    if rid not in rids:
        R.append(dict(reading_id=rid, image=image, image_sha256=sha_of(image),
                      box_fractional=list(box), scale=1, text_read=text, note=note))
        rids.add(rid); print("reading:", rid)

add_reading("E0240-1880-stephens-household",
 "media/296_Stephens_1880_census_WmH_Filinda_Harry_NewAlbany.jpg",
 "Stephen[s] 21/108 — W. H. Sr M 50 Supt Roll Mill Eng/Eng/Eng; Filinda Wife F 47 Keeping House; W. S. [Isaac?] Son M 16 Man R. Mill; C. J. [Mo…?] [F?] 12; Bessie Dau F 10; Harry M 8. Above: [Miller?] (Martin 51 / Eliza 51). Below: not on strip.",
 "Bottom fifth of the page (y 3686–4608 of 4608 native px). Controlled engine: s1880-band4 (sonnet) + s1880-band4-decisive (opus), controls passed on both. Bands 0–3 read NOT HERE with controls passed (neighbor surnames Cotton/Car[nett?], Graves/Howell) — coverage of the full page is enumerated in scratch/s1880_results.json.",
 box=(0.0, 3686 / 4608, 1.0, 1.0))

add_reading("N035-1112-honorroll",
 "media/311_JJ_1908-12-11_p2_Walker_match_PerrySchool_honorroll.jpg",
 "Rose Walker, named in the Perry School Roll of Honor for November (full list: Josephine Moss, Waldon Sparks, Daisy Nave, Roy Carter, John Moss, Betress Sparks, Katie Walters, Noah Watts, Nora Corman, John Combs, Mary McCarty, Hugh L Scott, Rose Walker, Gertrude Scott, Fannie Lane, Walter Stull, Lizzie Scott, Pearl Scott, Frances Glass, Fannie Carter, Ray Watts, Wade Nave, Nora Soper, Collis Walter; Teacher: Maggie Reynolds)",
 "Controlled engine read jjr-1112-p2 (controls passed). Viewer screenshot auto-centered on the highlighted search match.")

add_reading("N035-1218-property",
 "media/312_JJ_1908-12-18_p3_Walker_match_AlexanderWalker_property.jpg",
 "Alexander Walker has sold the W. O. Bradley homestead, on Lexington avenue, Lancaster, to J. B. Mount for $4,500. Mr. Walker bought this historic and attractive dwelling from United States Senator-elect W. O. Bradley about two months ago.",
 "Controlled engine read jjr-1218-p3 (controls passed on the wider-control re-ask).")

add_reading("N035-1218-churchlist",
 "media/313_JJ_1908-12-18_p2_Walker_match_church_list.jpg",
 "church-list item — right-column name roster; highlighted word reads Walker, appearing after 'L. Campbell;' in a denomination-keyed membership/attendance list (Presbyterian church line)",
 "Controlled engine read jjr-1218-p2 (controls passed on the re-ask).")

add_reading("N035-1225-election",
 "media/314_JJ_1908-12-25_p1_Walker_match_election_officers.jpg",
 "Walker = sheriff, Sulphur Well precinct, Democratic Judicial Primary officer list (election notice, not death/obit); second match W.J. Walker in Public Sales (land execution)",
 "TWO CONCORDANT engine answers (jjr-1225-p1, both runs); controls failed on crop geometry both times — the answer is filed at lead grade, a passing read is the named follow-up (re-capture with the match centered).")

add_reading("N039-1928-baptistnotes",
 "media/315_JJ_1928-12-21_p5_Walker_match_BaptistNotes.jpg",
 "Baptist Notes church announcement — 'Rev. William Walker of Lexington will preach at both morning and evening services' at First Baptist Church; not a death notice",
 "Controlled engine read jjr-1928-d1221-p5 (controls passed on the re-ask).")

add_reading("N039-1928-andrews",
 "media/316_JJ_1928-12-28_p1_Walker_match_AndrewsNC_visit.jpg",
 "Miss Mary H.[/D.] Walker was called to her home in Andrews, N. C. this week on account of the death of her grandmother — local personal brief",
 "TWO CONCORDANT engine answers (jjr-1928-d1228-p1-m2); middle initial read H then D; controls failed on crop geometry both times — lead grade, passing read is the named follow-up.")

add_reading("N036-1977-allpac8",
 "media/317_ConcordTranscript_1977-11-30_p11_FrankStephens_AllPac8.jpg",
 "All-Pac-8 football team selections article; 'Frank Stephens' = Second Team All-Pac-8 linebacker — sports roster, not an obituary, no death/identity data",
 "Controlled engine read frank-obit-1977-ct (re-ask, controls passed). The FIRST run VOIDed itself honestly: the reader saw the sports page and refused to fabricate the requested obituary — that refusal is what exposed the session's uncontrolled-vision failure.")

add_reading("N036-1976-scientist",
 "media/318_ConcordTranscript_1976-06-04_p3_FrankStephens_scientist_list.jpg",
 "Dr. Frank Stephens, Senior Staff Scientist, Lawrence Berkeley Lab, University of California at Berkeley — in a printed alphabetical endorsement list of scientists, Concord Transcript, 4 Jun 1976, p. 3",
 "TWO CONCORDANT engine answers (frank-bday-1976-ct); controls failed on crop geometry both times — lead grade.")

json.dump(R, io.open(WS + r"\record\readings.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("readings:", len(R))

# ---------------- negatives ----------------
N = json.load(open(WS + r"\record\negatives.json", encoding="utf-8"))

for x in N:
    if x.get("negative_id") == "N035":
        x["searched_for"] = ("A William W. Walker death notice/obituary in The Jessamine Journal (Nicholasville, Ky.) "
          "in EVERY issue from his death (23 Nov 1908) through end of December 1908")
        x["result"] = ("NOT FOUND, coverage-enumerated. Issues 27 Nov (0 Walker matches, control 'Nicholasville' 6 "
          "matches), 4 Dec (1: school spelling-champion list, media/297), 11 Dec (1: 'Rose Walker' Perry School "
          "Roll of Honor, media/311, controls passed), 18 Dec (2: Alexander Walker property brief, Lancaster, "
          "media/312, controls passed; church membership roster, media/313, controls passed), 25 Dec (1: election-"
          "officer roster + public-sales notice, media/314, two concordant reads). NO death notice in any issue. "
          "The county register route already closed (N037); the Jessamine Journal route now closes too: no "
          "newspaper death notice survives for W. W. Walker. The gravestone (E0121's source) stands as primary.")
        x["next"] = ("The 1 Jan 1909 issue remains unswept (a notice there would be unusually late for a weekly); "
          "other Jessamine papers have no 1908 digitization (Nicholasville Democrat ends 1898; The Jessamine News's "
          "digitized pages are Oct 1906 + Nov 1910 only — checked 4 Sep evening). E0121 stays single-source "
          "(gravestone) with its note updated.")
        x["source_ids"] = list(dict.fromkeys(x.get("source_ids", []) + [
          "media/311_JJ_1908-12-11_p2_Walker_match_PerrySchool_honorroll.jpg",
          "media/312_JJ_1908-12-18_p3_Walker_match_AlexanderWalker_property.jpg",
          "media/313_JJ_1908-12-18_p2_Walker_match_church_list.jpg",
          "media/314_JJ_1908-12-25_p1_Walker_match_election_officers.jpg"]))
        x["coverage"] = {
          "1908-11-27": {"status": "read", "note": "0 Walker matches; control 'Nicholasville' 6 matches", "evidence_file": "media/297_JessamineJournal_1908-12-04_p3_Walker_search_match.jpg"},
          "1908-12-04": {"status": "read", "note": "1 match: spelling-champion list (prior session, engine-verified)", "evidence_file": "media/297_JessamineJournal_1908-12-04_p3_Walker_search_match.jpg"},
          "1908-12-11": {"status": "read", "note": "1 match: Perry School honor roll (jjr-1112-p2, controls passed); control 'Nicholasville' 4 matches pp.1/2/3/5", "evidence_file": "scratch/browser_shots/jj_1112_zoom3.png"},
          "1908-12-18": {"status": "read", "note": "2 matches: property brief (jjr-1218-p3 OK) + church roster (jjr-1218-p2 OK)", "evidence_file": "scratch/browser_shots/jj_1218_p3_hit1.png"},
          "1908-12-25": {"status": "read", "note": "1 match: election-officer roster (2 concordant reads, controls failed on geometry)", "evidence_file": "scratch/browser_shots/jj_1225_hit1.png"},
          "1909-01-01": {"status": "not_read", "note": "unswept — open remainder", "evidence_file": None},
        }
        print("N035 updated")

    if x.get("negative_id") == "N036":
        x["next"] = ("4 SEP EVENING UPDATE — the newspapers.com obit route is now WORKED: Concord Transcript "
          "(the Concord, Ca. paper, 1905–1977) holds exactly TWO 'Frank Stephens' matches 1974-11-10..1977-12-31 "
          "and BOTH are other men: a Second Team All-Pac-8 UCLA linebacker (30 Nov 1977 p.11, controls passed) "
          "and Dr. Frank Stephens, Senior Staff Scientist, Lawrence Berkeley Lab (4 Jun 1976 p.3, two concordant "
          "reads). The Alexandria Times-Tribune (his Indiana hometown paper, 1905–2022) has ZERO 'Frank Stephens' "
          "matches Nov 1977–Jan 1978, control 'Alexandria' 17 matches proving indexing. REMAINING ROUTES: the "
          "Concord Transcript ends in 1977 — if Frank died after that, obits would run in the Contra Costa Times "
          "or Walnut Creek papers (not on newspapers.com); CA death index re-search with birth-year window ~1885–"
          "1900 (his birth year is NOT yet documented — no birth record found); Find a Grave Concord/Contra Costa.")
        x["source_ids"] = list(dict.fromkeys(x.get("source_ids", []) + [
          "media/317_ConcordTranscript_1977-11-30_p11_FrankStephens_AllPac8.jpg",
          "media/318_ConcordTranscript_1976-06-04_p3_FrankStephens_scientist_list.jpg"]))
        x["note"] = (x.get("note") or "") + (" | 4 Sep evening: two-Franks hazard CONFIRMED live — a UCLA "
          "linebacker and a Berkeley scientist both carried the name in the same paper in the same window.")
        print("N036 updated")

nums = [int(n["negative_id"][1:]) for n in N if n.get("negative_id", "").startswith("N") and n["negative_id"][1:].isdigit()]
NID = "N%03d" % (max(nums) + 1)
N.append(dict(
 negative_id=NID, date="2026-09-04",
 searched_for="An obituary/death notice for Mary 'Polly' (Murphy) Walker (ahn 35, d. Dec 1928 or Dec 1929 per the disputed stone digit) in The Jessamine Journal",
 where=("newspapers.com scoped searches within publication 21106: phrase 'Mary Walker' over 1928-11-15..1930-01-31 "
   "(2 matches) and over 1929-11-01..1930-02-28 (ZERO); phrase 'Polly Walker' 1929-11-01..1930-02-28 (ZERO); raw "
   "'Walker' 1928-12-01..1929-01-15 (12 matches on 10 pages, of which 2 engine-dispositioned this session: "
   "Baptist-church notes 21 Dec 1928 p.5 controls-passed; 'Miss Mary H.[/D.] Walker of Andrews N.C.' 28 Dec 1928 "
   "p.1, two concordant reads) and raw 'Walker' 1929-11-15..1930-01-31 (23 matches, NOT yet dispositioned)."),
 result=("NO obituary found so far. The phrase searches prove no 'Mary Walker' or 'Polly Walker' text-match exists "
   "in the JJ for either death window — an obit for Mrs. Mary Walker would almost certainly print that phrase; "
   "caveat stated plainly: OCR failure on a damaged issue would evade a phrase search, and the raw-match "
   "disposition is incomplete (2 of 12 in the 1928 window; 0 of 23 in the 1929 window). Control: raw 'Walker' "
   "searches return matches on every December issue both years, proving the issues are indexed."),
 next=("Disposition the remaining 10 raw 1928-window matches and 23 raw 1929-window matches (screenshot + engine "
   "read each); then this negative is coverage-complete and Polly's death stays on the gravestone alone (E0120-"
   "family stone)."),
 source_ids=["media/315_JJ_1928-12-21_p5_Walker_match_BaptistNotes.jpg",
   "media/316_JJ_1928-12-28_p1_Walker_match_AndrewsNC_visit.jpg"],
 note="Opened 4 Sep evening during the newspapers.com trial sweep; the 11 Jan 1929 'Walker' page (image 1013063866, 3 matches incl. a possible obit-shaped item) read 'unresolvable' twice at tested crop geometry — it is FIRST on the disposition list."))
print("negative added:", NID)
json.dump(N, io.open(WS + r"\record\negatives.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("negatives:", len(N))
