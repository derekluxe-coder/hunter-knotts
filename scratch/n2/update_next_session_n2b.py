# -*- coding: utf-8 -*-
"""Update NEXT_SESSION.md after the 5 Sep 2026 evening session (Stephens line: slots 88/89 filled; 44/45 documented;
the Graves-Casey bond). Numbers are computed from record/, not typed."""
import io, os, json
WS = r"C:\Users\derek\hunter-knotts"
P = os.path.join(WS, "NEXT_SESSION.md")
s = io.open(P, encoding="utf-8").read()
REC = os.path.join(WS, "record")
def J(n): return json.load(open(os.path.join(REC, n), encoding="utf-8"))
ev, ps, src, cf, ng, rd = J("events.json"), J("persons.json"), J("sources.json"), J("conflicts.json"), J("negatives.json"), J("readings.json")
pj = os.path.join(WS, "out", "persons_joined.json")
n_people = len(json.load(open(pj, encoding="utf-8"))) if os.path.exists(pj) else len(ps)   # publish.py's 'people' = build.py's joined persons
n_ev, n_src, n_img = len(ev), len(src), sum(1 for x in src if x.get("on_server"))            # 'documents' = imaged sources, as the site counts them
n_cf, n_ng, n_rd = len(cf), len(ng), len(rd)
led = json.load(open(os.path.join(REC, "verification_ledger.json"), encoding="utf-8")) if os.path.exists(os.path.join(REC, "verification_ledger.json")) else {}
chart = (led.get("summary") or {}).get("chart_persons") or "?"

# header line
old = "updated 5 Sep 2026, 16:40 PM (afternoon session, the same). This file says HOW to work."
new = "updated 5 Sep 2026, 16:40 PM (afternoon session, the same); updated 5 Sep 2026, 18:45 PM (evening, the same). This file says HOW to work."
assert old in s; s = s.replace(old, new, 1)

# section 1, step 4
old = "FamilySearch Center / affiliate library only. NEXT SLOTS: §8 'ROUTES FOR THE NEXT RUN'."
new = ("FamilySearch Center / affiliate library only.\n"
       "   EVENING SESSION 5 SEP (§9) is DONE: slots 88/89 FILLED (Thomas Stephens, Elizabeth [James]) on William H.\n"
       "   Stephens's own 1910 certificate (media/338); 44 and 45 documented (his certificate, her 1888 death index, the\n"
       "   1880 lines); the Graves x Casey bond of 7 Sep 1850 and Jacob's 1850 Davie Co. household (George W. + Margaret\n"
       "   Graves, the LEAD for 188/189) captured (media/339-341). Do not redo. NEXT SLOTS: §9 'ROUTES FOR THE NEXT RUN'.")
assert old in s; s = s.replace(old, new, 1)

# section 2: lessons, after the anc_capture bullet
old = "- device_commit_files DELIVERED A STALE COPY once tonight"
new = ("- THE OCR GATE READS PRINT, NOT HAND (learned twice, 5 Sep): a census sheet transcribed as its handwriting alone fails\n"
       "  publish.py's ocrcheck (media/330 at 12%, media/339 at 13%) because tesseract reads the printed headings and none of\n"
       "  the hand. Transcribe the sheet's PRINTED headings with the handwriting - they are on the page - and say so in\n"
       "  transcription_note. Rotated column labels are not read by the machine, so they lower the ratio (339: 27% with them,\n"
       "  34% without); test a candidate transcription against the laptop's tesseract through the runner before the gate\n"
       "  (scratch/n2/ocrtest339.py is the pattern). The Windows tesseract and the Linux VM's differ: the VM called 339\n"
       "  illegible, the laptop legible - only the laptop's verdict counts.\n"
       "- A BLIND ENGINE READ CAN DISSENT ON A DIGIT AND BE WRONG (5 Sep evening, m338-dob): claude-opus, controls passed,\n"
       "  read the birth year as 1819 where two readers read 1829; the certificate's own AGE line (81) and the 1880 census\n"
       "  (50) decided it. The dissent is RECORDED on the event and the source, never silently dropped; the document's\n"
       "  own arithmetic is the tie-breaker, not a third reader's vote.\n"
       "- device_commit_files DELIVERED A STALE COPY once tonight")
assert old in s; s = s.replace(old, new, 1)

# section 5: new debts
old = ("12. The 1850 age '2' for Nathaniel is three weeks inconsistent with 22 Jun 1848 if\n"
       "    reckoned by the census day (noted on E0256, not a conflict).")
new = (old + "\n"
       "13. arith.py reads ANY four-digit number in a quote as a year: '1742 Shelby St.' in E0288's quote became a\n"
       "    168-year lifespan (job_061). It passed only because the verifier found the digit ambiguous (17[2/4]2). A legible\n"
       "    four-digit house number will break the gate until arith.py learns to skip 'No.', 'St.' and street contexts.\n"
       "14. The type 'marriage_bond' (E0299, E0300 - the Davie Co. register gives DATE ISSUED only) is shown as a generic\n"
       "    event: generate.py/build.py put only type 'marriage' on the card's Married line and completion.py counts only\n"
       "    'marriage'/'marital_status'. A bond is not a marriage date; decide whether the card should say 'bond 7 Sep 1850'.\n"
       "15. ocrcheck.py rejects a transcription for carrying text the machine cannot read (rotated labels, handwriting);\n"
       "    the ratio should be computed over the tokens the machine COULD have read, or the printed headings should be\n"
       "    a separate field.")
assert old in s; s = s.replace(old, new, 1)

s = s.rstrip("\n") + f"""

## 9. EVENING SESSION - 5 Sep 2026, 17:00-18:45 ET (interactive; the §0 loop, lane A + lane C, Stephens line)

SCORECARD (computed at the time of this update, publish.py's own counts): people {n_people}; events {n_ev}; documents {n_img}
(imaged sources; {n_src} sources in all); conflicts {n_cf}; negatives {n_ng}; readings {n_rd}; chart persons {chart}. DELTA from §8: people +2 (ahn 88 Thomas
Stephens, ahn 89 Elizabeth [James]); events +14 (E0288-E0301); documents +4 images (media/338-341) + 1 index source
(FamilySearch VZ7V-MCJ, image_pending); conflicts +2 (C055 Patience vs Perlina P.; C056 4 vs 5 Oct 1910); readings +16.
Slots: FILLED 2 (88, 89 - CONFIRMED on the son's own certificate naming both parents, CONFIDENCE_POLICY); DOCUMENTED 2
(44, 45 - both had no event of their own); LEAD 2 (188/189: George W. Graves 50 and Margaret 56, the 1850 household Jacob,
22, lived in - a census names no relationship, so a lead, not a fill).

WHAT WAS FOUND AND HOW:
- media/338 WILLIAM H. STEPHENS'S OWN 1910 CERTIFICATE (Ancestry 60716, tile capture 4417x2953): b. 11 Jan 1829 England,
  aged 81 y 8 m 23 d, widowed, wife Phelinda Stephens, father THOMAS STEPHENS (England), mother ELIZABETH [surname
  illegible; Ancestry's index: James] (England), informant Grant Stephens (his son, 16 in 1880), buried Fairview 7 Oct 1910.
  The day of death is a faded stroke: Ancestry's index 5, the WPA index of the city register 4, the age arithmetic exact for the 4th -
  carried to the MONTH, C056 holds the day. Identity chain: 1880 household (image 296: W. H. Sr 50 England, Supt Roll
  Mill, wife Filinda 47, son Harry 8 = ahn 22 whose SS-5 names William G Stephens and Felinda Johnson) + this
  certificate's name, birthplace, wife, trade, city and son-informant.
- FamilySearch Indiana Death Index 1882-1920, VZ7V-MCJ: Felinda Stephens, 55, d. 15 Jan 1888 New Albany (book CH-15 p.
  90) - ahn 45's death, index only (No Image Available; the register is at the Floyd Co. health office / Indiana
  Archives); registered image_pending with capture_attempted; E0296 PROBABLE.
- media/339 1850 census Davie Co., N.C., p. 82 / stamped 411, hh 555: George W. Graves 50 Farmer 250 Davie County,
  Margaret 56, JACOB 22 - the household Jacob Graves (ahn 94) lived in two days before his bond (7 Sep 1850).
- media/340-341 Davie County's typed Cott marriage-register indexes (male sheet, female sheet): '9 7 1850 Graves Jacob /
  Casey PATIENCE', witnesses Nathan Graves (X) and C Harbin. The date is on the DATE ISSUED line; DATE MARRIED is blank:
  recorded as marriage-bond events (E0299, E0300), not a marriage date. The bride's given name PATIENCE against Perlina P.
  (1860, 1913 index) is C055 ('Perlina Patience' would reconcile the P; not assumed).
- READINGS: engine blind reads of media/338 (job_060; claude-opus controls passed on all six targets, claude-sonnet VOID on
  both it attempted): father 'Thomas H. Stephens' (the H is the clerk's disjoined S - verifier), mother 'Elizabeth
  [unresolvable]', full name 'William H. S[tephens?]', DOB 'January 11, 1819' (DISSENT - ruled out by the AGE line 81 and
  the 1880 census 50; recorded on E0289 and the source), wife 'Melinda S[...]' (partial; two readers 'Phelinda Stephens'),
  occupation 'unresolvable' (adopted for the second word: 'Iron [illegible]').
- VERIFIER PASS (fresh opus subagent, blind, 4x-14x): 13 findings, all folded in (scratch/n2/record_n2c_fix.py): the day
  digit unreadable; cause '[C/K]atarrhal Pneumonia' not Lobar; last seen Oct 2 not 3; registered number, hour, stamp
  middle digit, mother's surname, occupation's second word, physician's initial, undertaker, licence's last digit
  illegible; street number 17[2/4]2; DATE ISSUED vs DATE MARRIED on the Davie sheets; 'No. 96' is the Cott key-table
  number; Margaret Graves's line marked in col. 13 as well as 12; the female sheet's neighbouring second-line dates.
  THE ORCHESTRATOR'S ERRORS, NAMED: 'Lobar Pneumonia' (wrong word), 'Oct 3' (wrong digit), '11:20' (not on the page),
  'Registered No. 5157' and 'stamp 456' (over-read), 'Elizabeth [J]ames' (letters that are not there), 'Iron
  [W/R]o[rk/ll]er' (a guess), 'married 7 Sep 1850' (the bond date), 'sheet 96' (the key-table number), 'Oct 5' to the day.
  Every one is withdrawn on the record with the correction named on the event (note 'Quote corrected ... re-verified').
- GATE FAILURES AND FIXES (job_061 -> job_063): ocrcheck on media/339 at 13% (headings added, tested 27% on the laptop,
  job_062); arith.py read '1742 Shelby St.' as a year (the verifier's 17[2/4]2 removed it - debt §5.13).

POLICY NOTES: (1) the mother's card is 'Elizabeth [James]' - an index reading of an illegible word carried in brackets,
PROBABLE at best; the LINK 88/89 -> 44 is CONFIRMED on the certificate (it names 'Thomas Stephens' and 'Elizabeth'),
the SURNAME is not. (2) E0291 (widowed) carries no spouse_ahn: check M forbids a link to a person dead since 1888.
(3) All certificate-drawn events are dated to the month 1910-10; the burial (E0293) keeps its day, Oct 7.

TOOLS TOUCHED (rule 8): none of build/render/publish/integrity/completion/audit/bootstrap. Scratch only:
scratch/anc_batch_n2d.py, scratch/n2/ask_n2b.py, record_n2c.py, record_n2c_fix.py, ocrtest339.py, this updater.

ROUTES FOR THE NEXT RUN (rule 10b; §8's list stands, these are added or reordered):
1. ahn 88/89 -> 176-179 (William H. Stephens's parents' parents): first William's own origin - a baptism c. 1829 in
   England naming Thomas and Elizabeth (FreeREG; FamilySearch 'England Births and Christenings 1538-1975' - search
   William Stephens b. 1829 father Thomas mother Elizabeth; needs the county); the 1851 England census if the family
   was still there; the 1850/1860 census of New Albany for a Thomas Stephens household (was the father here?); his
   marriage to Felinda Johnson c. 1855-60 (Ancestry's West Virginia / Ohio / Kentucky / Indiana marriage indexes - check
   all four; Felinda was born Ohio ~1833 by the 1880 census and the 1888 index age).
2. ahn 45 Felinda (Johnson) Stephens -> 90/91: her 1888 death register entry (the Floyd Co. health office register
   1882-1920 - FamilySearch has the INDEX only; the register image is an errand); the 1860/1870 census of New Albany
   for the Stephens household (Ancestry 7667 / 7163 - tile capture) giving her age and birthplace twice more; a Johnson
   household in Ohio c. 1850 with a Felinda ~17 (1850 census, Ancestry 8054 - search by given name, it is rare).
3. ahn 94/95 -> 188-191 (Graves and Casey in Davie Co.): the George W. Graves household of 1850 (media/339) is the lead
   - his estate (FamilySearch 'North Carolina Estate Files 1663-1979', Davie County, Graves; free, images) or a deed
   naming Jacob as son; the Casey side: Patience/Perlina Casey ~16 in 1850 in a Casey household of Davie Co. (the 1850
   sheets near p. 82; an Emeline Casey took out a bond in Aug 1851 on the same register sheet - a sister? not assumed);
   the bond itself (the State Archives of North Carolina holds the county marriage bonds; check Ancestry's 'North
   Carolina, Marriage Records, 1741-2011' and FamilySearch's 'North Carolina, County Marriages, 1762-1979' for an image
   of the Graves-Casey bond of 7 Sep 1850 - a bond names its bondsman, who is often kin; capture it if it is there).
4. ahn 47's 1913 remarriage notice and Park View stone; Rebecca's 1896 record (BLOCKED online) - unchanged from §8.
5. ahn 42/43 James W. Moore + Harriet Barnaby (84-87) - unchanged from §8.
6. Thomas Hunter 128/129 per tools/routes.py (unchanged).
"""
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("NEXT_SESSION.md updated:", len(s), "chars")
