# -*- coding: utf-8 -*-
"""Update NEXT_SESSION.md after the 5 Sep 2026 afternoon session (Graves line; slots 94/95 filled)."""
import io, os, re
P = r"C:\Users\derek\hunter-knotts\NEXT_SESSION.md"
s = io.open(P, encoding="utf-8").read()

# header line
s = s.replace("(Cowork session, Claude Fable 5.1). This file says HOW to work.",
              "(Cowork session, Claude Fable 5.1); updated 5 Sep 2026, 16:40 PM (afternoon session, the same). This file says HOW to work.", 1)

# section 0: the night shift paragraph - ZCode stopped
old = ("Two sessions editing record/ at once is the one way to corrupt the record.")
new = ("Two sessions editing record/ at once is the one way to corrupt the record.\n"
       "5 Sep 14:45 ET: Derek STOPPED the retired ZCode automation (it had still fired at 08:0x and 14:0x that day and\n"
       "ran publish.py at 14:12 concurrently with this session's gate). Nothing else touches record/ now.")
assert old in s; s = s.replace(old, new, 1)

# section 1, step 4: what is done and what is next
old = ("The C035 open route (§6) is worked only when the\n"
       "   queue reaches slots 660-663 / 1320-1327 (the Brünner-Bäumlein generations).")
new = ("The C035 open route (§6) is worked only when the\n"
       "   queue reaches slots 660-663 / 1320-1327 (the Brünner-Bäumlein generations).\n"
       "   AFTERNOON SESSION 5 SEP (§8) is DONE: slots 94/95 FILLED (Jacob Graves, Perlina P. (Casey) Graves) on\n"
       "   Margaret's own 1935 certificate + 1913 marriage record (index) + the 1860 Davie Co. household; Rebecca's own\n"
       "   1927 certificate registered (media/334); the 1910 page (media/332) and the 1860 Birkinbine household\n"
       "   (media/335) captured; C052 SETTLED (Ohio). Do not redo. Routes (a) and (b) of the list above are CLOSED\n"
       "   as BLOCKED online: every Madison County marriage film 1880-1951 is 'Image Restricted' (N041, N042) -\n"
       "   FamilySearch Center / affiliate library only. NEXT SLOTS: §8 'ROUTES FOR THE NEXT RUN'.")
assert old in s; s = s.replace(old, new, 1)

# section 2: the restriction lesson, after the anc_capture note
old = ("- device_commit_files DELIVERED A STALE COPY once tonight")
new = ("- MADISON COUNTY MARRIAGE RECORDS ARE NOT ONLINE (learned 5 Sep afternoon): FamilySearch's 'Madison County, Indiana\n"
       "  marriages, 1880-1951' films (30 rolls, DGS 4012338-...) are 'Image Restricted' - FamilySearch Center or\n"
       "  affiliate library only (media/336, media/337); the 'Indiana Marriages, 1811-2019' collection has NO Madison\n"
       "  County browse waypoint and returned none of our Madison marriages; Ancestry holds only indexes for them. Do\n"
       "  not spend online time on them again. They are an errand: the Indiana State Library (Indianapolis) and the\n"
       "  Allen County Public Library (Fort Wayne) are affiliate libraries; the Madison County Clerk (Anderson) sells\n"
       "  copies. The index entries (FamilySearch 1780-1992; Ancestry 60281) ARE usable: the 1913 record's index named\n"
       "  Margaret's parents and filled slot 95 with the image logged as debt.\n"
       "- anc_capture.py reads its output name at IMPORT (module constant OUT); a batch caller sets anc_capture.OUT = name\n"
       "  before main() - scratch/anc_batch_n2.py does, and takes a list of (name, viewer URL). Six full-resolution\n"
       "  captures took 4 minutes through the runner. Ancestry SEARCHES run faster in Derek's own Chrome (the\n"
       "  extension): record pages expose the image id (/imageviewer/collections/<db>/images/<id>) to feed the batch.\n"
       "- device_commit_files DELIVERED A STALE COPY once tonight")
assert old in s; s = s.replace(old, new, 1)

s = s.rstrip("\n") + """

## 8. AFTERNOON SESSION - 5 Sep 2026, 14:10-17:00 ET (interactive; the §0 loop, lane A + lane C)

SCORECARD DELTA: people 157 -> 159 (ahn 94 Jacob Graves, ahn 95 Perlina P. (Casey) Graves); chart persons 118 -> 120;
events 266 -> 287; documents 206 -> 216 (media/328-337); conflicts 52 -> 54 (C053 Rebecca's 1927 certificate vs
the 1920 census; C054 Margaret's birth year, EXPLAINED); C052 SETTLED (David Birkinbine born Ohio: 1850 + 1860);
negatives 39 -> 41 (N041, N042: the two restricted marriage films); readings 74 -> 104. Slots: FILLED 2 (94, 95);
BLOCKED 2 (the 1896 and 1913 Madison Co. marriage record images - online); the 46 x 47 -> 23 link is still not on a
primary record (Rebecca's own 1927 certificate names no parents; her 1896 marriage record is the blocked route).
Undocumented chart persons 34 -> 34 (Rebecca (23) now has her own certificate; she was never on that list - she had
E0082).

WHAT WAS FOUND AND HOW (the chain, all lane A in Derek's Chrome for the locating, the research browser for the capture):
- Ancestry 60716 wildcard search 'B*rk*nb*ne' found EMMA MILLER (1874-1929), daughter of 'Nathinal Berkinbine' and
  'MARGARET GRAVES' - Rebecca's sister (Emma J., 6, in 1880). That gave Margaret's maiden name.
- 60716 search Margaret, b. ~1855 North Carolina, died Madison Co.: MARGARET E. WILLIAMS [Gravos], 26 Feb 1855 -
  17 Jul 1935, Alexandria, father Jacob Graves. Ancestry's suggested records tied her to the 1913 Select Marriages
  Index entry: Margaret Elizabeth Birkinbine, WIDOWED, b. 26 Feb 1855 Davie Co., N.C., parents JACOB GRAVES and
  PERLINA P CASEY, m. Henry Simon Williams 18 Dec 1913 Anderson (FHL 2108434 ref. 385; FamilySearch XF7P-D1Y).
- Captured at full resolution (tiles): media/328 her 1935 certificate (typed: father Jacob Graves, mother a ditto
  under 'Unknown'); media/329 Emma's 1929 certificate (typed: MARGARET GRAVES, N.CAROLINA); media/330 1860 Davie
  Co., Chinquepin Dist., p. 52, hh 391: Jacob Graves 32, Perlina P 26, George W 9, Sarah M 7, MARGARET E 5, Martha
  J. S. 2, Baby 2/12; media/331 1870 Pipe Creek Twp. p. 42: Graves [P/E/C]..lina 37 with Margaret 14, Martha 13,
  Emma 10; media/332 1910 Monroe Twp. sheet 11B: Nathaniel 62 + Margaret 55, m. 35 years, 3 children/2 living;
  media/333 1920 Monroe Twp. sheet 4B: [S/L]uman Williams 52 + Margaret E. 65; media/334 Rebecca Ann Stephens'
  1927 certificate (Central State Hospital, Indianapolis; 'widow'; parents Unk; buried I.O.O.F. Alexandria);
  media/335 1860 Lafayett Twp. p. 84: David B[u]rkenb[u]n[e] 35 Ohio, Sarah 32, Nath'n 12, Delila 8, John 4,
  Francis 11/12. media/336-337: the 'Image Restricted' notices for the two marriage films.
- READINGS: 11 blind controlled runs (claude-opus, claude-sonnet through the runner; controls pre-scaled by hand):
  m330 opus PASSED (sonnet VOID), m331 sonnet PASSED (opus VOID), m332 both PASSED (tier B), m333 both PASSED (tier
  B), m334 x2 opus VOID (the 'Pulmonary' control in the doctor's hand), m335 opus VOID. Every unvoted reading agreed
  with the orchestrator's except the 1870 mother's given name (three readings, left open).
- VERIFIER PASS (fresh opus subagent, blind): 20 findings, all folded in. Hard corrections: Emma's birth day is
  APRIL 27 (the orchestrator read 21; the certificate's age is then exact); licence 2885 not 2883; 'Lafayett';
  the 1910 ownership columns; '510' a margin note; hedges on [S]uman / [C/G]ipe / [S/L]uman; the 1870 estate 300.
- POLICY DEPARTURE, STATED (CONFIDENCE_POLICY standing obligations): slot 95 (the mother) is filled on the INDEX of
  Margaret's own 1913 marriage record + the 1860/1870 households, because the record's film is restricted online.
  The image is logged as debt (source image_pending, capture_attempted; N042). The maiden name CASEY is PROBABLE
  (E0287). Slot 94 (the father) is CONFIRMED on her own 1935 certificate image plus the same index and household.

TOOLS TOUCHED (reported, rule 8): none of build/render/publish/integrity/completion/audit/bootstrap. New scratch
scripts only: scratch/anc_batch_n2.py, anc_batch_n2c.py (batch tile capture), scratch/n2/ask_n2.py (engine asks),
scratch/n2/record_n2.py, record_n2_fix.py, fix2_name47.py (the record edits), this file's updater. Two 1860
transcriptions (media/330, 335) carry the sheets' printed column headings - the OCR gate had flagged 330 because
its transcription was almost all handwriting; the headings are on the page and are transcription, not padding.

ROUTES FOR THE NEXT RUN (rule 10b, named before opening anything):
1. ahn 94/95 -> 188-191: Jacob Graves and Perlina P. Casey in Davie County, N.C. - the 1850 census of Davie Co.
   (Jacob ~22, Perlina ~16: with their parents?); the Graves-Casey marriage bond, Davie Co., c. 1849-51 (FamilySearch
   'North Carolina, County Marriages, 1762-1979' has images; NC marriage bonds are indexed and online at the State
   Archives of North Carolina); Jacob's death or estate 1860-1870 (Davie Co. estates on FamilySearch 'North
   Carolina Estate Files, 1663-1979', images, free; or Madison Co., Ind., probate if he died after the move).
   Perlina's own death record (Madison Co., after 1870; Indiana deaths 1882-1920 index). Both routes for each.
2. ahn 47: her remarriage notice in the Anderson paper, Dec 1913 (Newspapers.com marriage index via Ancestry:
   'Margaret Burkenbine', Alexandria) - lane A, Derek's Newspapers.com; her stone at Park View (Find a Grave
   memorial 73027188, photo = document). Her first marriage, to Nathaniel c. 1875: Madison Co. marriage records
   1865-1877 (FamilySearch catalog 'Marriage supplement, Madison County, Indiana, 1865-1877', Zook) - check the
   film's restriction before spending time.
3. ahn 23 -> 46/47 on a primary record: BLOCKED online (N041). Alternatives that are online: the 1935 marriage of
   Frank Stephens (FamilySearch 1410397, image present) names Rebecca as mother - corroboration of 22 x 23 -> Frank,
   not of Rebecca's parents; her Find a Grave stone at the I.O.O.F. cemetery, Alexandria; the Central State Hospital
   admission registers (Indiana Archives) for C053.
4. ahn 22 Harry Stephens -> 44/45 documented: William H. Stephens (b. ~1830 England) and Felinda Johnson have no
   event of their own. Routes: the 1880 census page media/296 already holds their own lines (age, birthplace,
   occupation) - register events for 44 and 45 from it (cheap, one hour); William's death (Floyd Co., 1880-1920:
   FamilySearch 'Indiana Deaths, 1882-1920' index + Ancestry 60716 if after 1899); Felinda's death likewise.
5. ahn 42/43 James W. Moore + Harriet Barnaby (84-87): Harriet's 1889 Floyd Co. death (county health-office
   register 1882-1920, FamilySearch index; the register may name parents); James's 1875 probate (Floyd Co.,
   'Indiana Wills and Probate Records, 1798-1999' on Ancestry, images); their marriage c. 1845-50 (Floyd/Clark Co.,
   or New York/England - check both).
6. Thomas Hunter 128/129 per tools/routes.py (unchanged).
"""
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("NEXT_SESSION.md updated:", len(s), "chars")
