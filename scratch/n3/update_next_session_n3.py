# -*- coding: utf-8 -*-
"""Update NEXT_SESSION.md after the 6 Sep 2026 morning session (takeover after the night session stopped; lane B free archives;
the first batch published under the judgement gates). Numbers computed from record/."""
import io, os, json
WS = r"C:\Users\derek\hunter-knotts"
P = os.path.join(WS, "NEXT_SESSION.md")
s = io.open(P, encoding="utf-8").read()
REC = os.path.join(WS, "record")
def J(n): return json.load(open(os.path.join(REC, n), encoding="utf-8"))
ev, ps, src, cf, ng, rd = J("events.json"), J("persons.json"), J("sources.json"), J("conflicts.json"), J("negatives.json"), J("readings.json")
rv = J("reviews.json")
pj = os.path.join(WS, "out", "persons_joined.json")
n_people = len(json.load(open(pj, encoding="utf-8"))) if os.path.exists(pj) else len(ps)
n_ev, n_src, n_img = len(ev), len(src), sum(1 for x in src if x.get("on_server"))
n_cf, n_ng, n_rd, n_rv = len(cf), len(ng), len(rd), len(rv)
led = json.load(open(os.path.join(REC, "verification_ledger.json"), encoding="utf-8")) if os.path.exists(os.path.join(REC, "verification_ledger.json")) else {}
chart = (led.get("summary") or {}).get("chart_persons") or "?"

old = "updated 5 Sep 2026, 18:45 PM (evening, the same). This file says HOW to work."
new = "updated 5 Sep 2026, 18:45 PM (evening, the same); updated 6 Sep 2026, 05:15 AM (morning session, the same Cowork session as the afternoon and evening). This file says HOW to work."
assert old in s; s = s.replace(old, new, 1)

old = "Graves, the LEAD for 188/189) captured (media/339-341). Do not redo. NEXT SLOTS: §9 'ROUTES FOR THE NEXT RUN'."
new = ("Graves, the LEAD for 188/189) captured (media/339-341). Do not redo.\n"
       "   MORNING SESSION 6 SEP (§11) is DONE: the first batch under the judgement gates (§10) - lane B, free archives: the Fairview\n"
       "   Cemetery burial register (SIGS transcription) for William H. Stephens (1910), Felinda (1888) and HARRIET MOORE (1889, her\n"
       "   first record), the 1882 Ohio Falls history sketch of William H. Stephens ('born in Ireland'), N043 (no James W. Moore at\n"
       "   Fairview 1866-1880, STRONG), conflicts on Felinda's birthplace and day of death and on William's birthplace. No slot\n"
       "   filled. The night session's Order Book E frames (342-345, N043 as it had numbered it) were WITHDRAWN unpublished\n"
       "   (check P: captured before the route was written). NEXT SLOTS: §11 'ROUTES FOR THE NEXT RUN'.")
assert old in s; s = s.replace(old, new, 1)

old = "- device_commit_files DELIVERED A STALE COPY once tonight"
new = ("- FILE DELIVERY ADDS A C2PA BLOCK (6 Sep): every image delivered to the laptop through the desktop link arrives 5,771 bytes\n"
       "  larger - a JUMBF/C2PA metadata segment after the JFIF header; the pixels are identical. The byte md5 will never match the\n"
       "  cloud copy; compare the decoded-pixel md5 (PIL tobytes) instead. Scripts (.py, .txt) arrive byte-identical.\n"
       "- VERIFY THE FILE YOU REGISTERED, NOT THE FILE YOU READ (6 Sep, the PKG001 verifier's catch): the orchestrator read the\n"
       "  Stephens sketch on a lane-B subagent's download of page 557, then re-fetched the page by Archive.org JP2 index for the\n"
       "  registration and registered leaf 0652 = page 556. The subagent's 'leaf N' was the JP2 set's N+1. The blind verifier found\n"
       "  the registered page carried no Stephens sketch; the file was replaced (leaf 0653) and the event re-reviewed (RV002). Open\n"
       "  the registered copy at full size before the review package is built.\n"
       "- ENGINE CONTROLS ARE SINGLE WORDS (6 Sep): a control crop that shows 'Money, Priscilla; 6548' with expect=Priscilla is VOID -\n"
       "  the reader answers the first word. Crop the one word, pre-scaled x3, and expect exactly it. Two perfect target reads were\n"
       "  voided that way before the controls were recut (scratch/n3/ask_n3.py, second run).\n"
       "- A ROUTE WRITTEN AFTER THE CAPTURE IS WITHDRAWN, NOT RE-CAPTURED (6 Sep): the night session opened Madison Co. KY Order Book E\n"
       "  at 02:06-02:21 and wrote RT0003 at 02:26; check P refused the four images. Re-capturing them under the same route would have\n"
       "  laundered the sequence, so they were withdrawn unpublished (scratch/n3/withdraw_342_345.py; the frames sit in\n"
       "  out/_tmp/withdrawn_night2 and scratch/madison_ob_EG_img*.jpg). A later session opens them again AFTER a route line, with\n"
       "  two strong readers.\n"
       "- THE REVIEW LOOP COSTS ~12 MINUTES PER PACKAGE (6 Sep): review_pack.py -> stage prompt.txt + package.json + media/ to the\n"
       "  cloud -> a fresh opus subagent given ONLY that folder -> its whole reply saved verbatim -> review_ingest.py. RV001 caught its\n"
       "  decoy and flagged a real error (the wrong page); RV002 caught its decoy and cleared the repair. The decoys were a year\n"
       "  moved by ten (1889 -> 1879; 1829 -> 1839); both reviewers proved the digit against a same-page control glyph unprompted.\n"
       "- device_commit_files DELIVERED A STALE COPY once tonight")
assert old in s; s = s.replace(old, new, 1)

old = ("15. ocrcheck.py rejects a transcription for carrying text the machine cannot read (rotated labels, handwriting);\n"
       "    the ratio should be computed over the tokens the machine COULD have read, or the printed headings should be\n"
       "    a separate field.")
new = (old + "\n"
       "16. check R accepts unit status 'scanned' but integrity's older COVERAGE check (line ~299) refuses it: a negative whose\n"
       "    units are only scanned cannot pass both. Decide one law (6 Sep: the night session's N043 fell into the gap).\n"
       "17. scratch/n3/register_n3_neg.py crashed on its last line (a negative without a 'negative_id' key in the generator) AFTER\n"
       "    writing and stamping N043 - harmless, fixed in fix358.py's rewrite of the result prose; negatives.json holds at least\n"
       "    one entry keyed differently - look before iterating on 'negative_id'.\n"
       "18. The review package copies the cited images but not an index source's page (FS45 in E0303 had image_in_package null);\n"
       "    the reviewer said so. Fine for now; a package could carry the index text instead.")
assert old in s; s = s.replace(old, new, 1)

s = s.rstrip("\n") + f"""

## 11. MORNING SESSION - 6 Sep 2026, 04:10-05:30 ET (the same Cowork session; takeover after the night session stopped)

TAKEOVER: the night session's last runner job started 03:05 ET and no close-out came; at 04:10 (65 minutes idle, no job queued or
running, night_owner QUIET) this session took the laptop. The record as left FAILED the gate: media/342-345 (Madison Co. KY Order
Book E title card and index H frames) were captured 02:06-02:21 and their route RT0003 written 02:26 (check P), and its N043 had
units 'scanned' with no computed verdict (COVERAGE / check R). Withdrawn unpublished (see §2). Everything else it registered
(346-352: the Jessamine general-index H pages and the two Knotts documents, routes RT0001/2/4/5) stands and is published in this
batch; its Knotts reads (kn1900-rel/name, refused by rule 26a for a control word in the question) are NOT re-asked - the next
session's first item on the Knotts line.

SCORECARD (computed at this update, publish.py's counts): people {n_people}; events {n_ev}; documents {n_img} (imaged; {n_src} sources in
all); conflicts {n_cf}; negatives {n_ng}; readings {n_rd}; reviews {n_rv}; chart persons {chart}. DELTA from §9 (4311a75: events 301,
imaged documents 220, conflicts 56, negatives 42, readings 120): events +{n_ev-301} (E0302-E0305); imaged documents +{n_img-220}
(346-352 the night session's, 353-359 this session's; 342-345 withdrawn); conflicts +{n_cf-56} (C057/C058 the audit's, C059-C061
this session's); negatives +{n_ng-42} (N043, STRONG); readings +{n_rd-120}; identity blocks 0 (no CONFIRMED event after the cutoff);
reviews {n_rv} (RV001, RV002, both valid). Slots FILLED 0. DOCUMENTED 1: ahn 43 Harriet (Barnaby) Moore, her first record of her
own. CLOSED 0; a computed negative (N043) that closes nothing.

WHAT WAS FOUND AND HOW (lane B, free archives, all located by four research subagents in the cloud while the night session held
the laptop; every route line written before the capture, RT0006-RT0010, 04:15:35 ET):
- FAIRVIEW CEMETERY BURIAL REGISTER, New Albany - the Southern Indiana Genealogical Society's typed transcription volumes, digitized
  by the New Albany-Floyd County Public Library on Archive.org (free, per-page JP2 at native ~1000 px): media/353 vol. 6 p. 112
  'STEPHENS, Wm. H.; 14917; 81 yrs; bur 7 Oct 1910; p 7 r 6 lot 6 grave 1; ...; Catarrhal pneumonia; Dr. Wm. Moore; Lottich Bros.'
  (E0302) - it named the physician and the undertaker the certificate's hand had defeated: re-read with the register as the key,
  the certificate's signature is 'Wm. Moore M.D.' (first read '[?]ilgore') and the undertaker '[L]ottich Bros' (first read
  '[S]ellick'); both first readings withdrawn on the image, keyed readings recorded as keyed. media/354 vol. III p. 83 'Stephens,
  Felindia/Filindea; 9457; born Penn.; 55; 24 May 1888; P7 R6 L6 (William H. Stephens); Consumption; Dr. Cook ** died 16 Jan
  1888' (E0303): born PENNSYLVANIA against Ohio (1880) - C059; died 16 Jan against the index's 15 Jan - C060; buried 24 May 1888.
  media/355 vol. III p. 59 'Moore, Harriet; 9770; born New York; 63; 24 Jul 1889; P10 R2 N1/2 of L15 G2 (Henry O. Moore); Typhoid
  Fever; Needham' (E0304) - ahn 43's first document; lot owner HENRY O. MOORE (bur 1907, 55) is the lead for the Moore family.
  media/356-357 vol. 2 pp. 66-67, the thirteen Moore burials of 1866-1880: NO James W. Moore (N043, STRONG: both pages read whole
  by claude-opus under single-word controls, regions on the ledger, look.py lines at native width).
- HISTORY OF THE OHIO FALLS CITIES AND THEIR COUNTIES, vol. II (1882), Internet Archive: p. 557 (media/358) 'William H. Stephens
  was born in Ireland January 11, 1829, and located in New Albany ... January 2, 1865 ... general superintendent of the New Albany
  Rail-mill'; p. 159 (media/359) city council, Sixth Ward, 'William H. Stephens, Sr 1878-81' (E0305, published_account,
  PROBABLE). IRELAND against ENGLAND (1880 census; his certificate, both parents England) - C061 OPEN. The origin route (176-179)
  now has two countries.
- READINGS: 2 engine runs (claude-opus, controls passed, targets n3-moore-p66/p67) for N043; 13 crop readings, all 'printed'
  except the two keyed re-reads of the certificate under the pre-cutoff ids E0293/E0288.
- REVIEWS (check O): RV001 (opus, PKG001, 4 items + decoy): decoy caught; E0302/E0303/E0304 AGREES; E0305 DISAGREES - the
  registered image 358 was PAGE 556 (the orchestrator's error, §2). Repaired (leaf 0653 = p. 557) and re-reviewed: RV002 (opus,
  PKG002, 1 item + decoy): decoy caught; E0305 AGREES.
- THE ORCHESTRATOR'S ERRORS, NAMED: image 358 registered as the wrong page (caught by the verifier); two engine runs voided by
  multi-word control crops (recut, re-run); a crash on the last line of register_n3_neg.py after its work was done; the first
  ask_n3.py used --scale 1.5 (the engine takes an int).
- LANE B, ENUMERATED NEGATIVES OF THE MORNING (not registered as N-entries; leads and coverage only, in scratchpad/laneB/):
  FreeREG and FreeCEN cannot be driven from the cloud (POST + CSRF) - drive them through the research browser; Dorset OPC Bradford
  Abbas has a Thomas & Elizabeth Stephens family 1828-1835 with NO William (noise); no New Albany newspaper for 1875-77 or 1889
  exists on Hoosier State Chronicles or Chronicling America (confirms N040); the NC State Archives has no free online marriage-bond
  index; the NCGS index to NC Estate Files lists Davie County estates for George W. Graves (1882), Jacob Graves (1852), George
  (1837), Henry F. (1847), John (1843/46/47), Daniel (1864), Wilson (1883) and Caseys Daniel (1867), David (1884), John (1843) -
  images on FamilySearch (lane A); Davie guardian accounts 1854-55 name a MINOR Jacob Graves (ward of D./Jesse D. Click) - a second
  Jacob Graves in the county, not ours (ours was 22 in 1850).

ROUTES FOR THE NEXT RUN (rule 10b; §9's list stands, these are added or reordered):
1. KNOTTS (Derek's maternal line, slots 96-99): finish what the night session began - the 1900 Monroe Twp. sheet (media/351) cell
   'P. Knotts, MOTHER or Daughter?' read blind by cowork-opus AND cowork-fable (rephrase the question without 'Head'); Lelia
   (Knotts) Vannatter's 1900 certificate (media/352) events; the later certificates of Joseph and Susan(n)a Knotts's children
   (Cora Fanny, Flora Cona, Pearl W., Susan) for the MAIDEN NAME line - Ancestry 60716, lane A.
2. ahn 84/85 James W. Moore: Fairview holds no James W. Moore 1866-1880 (N043). Routes: the Floyd County probate index for 1875
   (Ancestry 'Indiana, Wills and Probate Records' images; FamilySearch 'Indiana Probate Records'); New Albany's other 1875 burial
   grounds; Henry O. Moore (Fairview lot owner, d. 1907) - his death certificate (Ancestry 60716, 1907) names HIS parents, which may
   be James W. and Harriet: a route to documenting 42 x 43, lane A.
3. ahn 176/177 Thomas Stephens and Elizabeth: two countries now. England: FreeREG baptisms 1828-30 William s. of Thomas and
   Elizabeth (through the research browser); Ireland: Irish Catholic parish registers need a parish (registers.nli.ie, free
   images, unindexed) - first find his marriage (c. 1855-60) or a naturalization (Floyd Co. court, Ancestry 'Indiana, Naturalization
   Records'), which name the birthplace more exactly than a county history.
4. ahn 90/91 Felinda: her birthplace is now Ohio (1880) vs Pennsylvania (1888 register; the 1900 census of her son) - C059; her
   1888 city health office register page (Floyd Co. Health Dept / Indiana Archives; FamilySearch index only) and the 1860/1870
   New Albany censuses (Ancestry, tile capture) are the routes.
5. ahn 94/95 -> 188-191: the George W. Graves (1882) estate file, Davie Co., on FamilySearch 'North Carolina Estate Files' (lane A,
   Derek's Chrome); the Graves x Casey bond image (Ancestry 'North Carolina, Marriage Records, 1741-2011').
6. Thomas Hunter 128/129: the night session's Jessamine general-index readings (media/346-350) name the will-book captures: Samuel
   Hunter's will (Will Book G 526) and the John Hunter settlements (F 290, G 217) - captured to scratch/jess_*.jpg by its batches
   087-093 but NOT registered; write the route line first, then register from those files only if a fresh capture is not needed
   (they were captured after RT0002, 02:00:39 - check their mtimes against the route before registering).
"""
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("NEXT_SESSION.md updated:", len(s), "chars")
