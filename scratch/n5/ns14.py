# -*- coding: utf-8 -*-
import io, os
WS = r"C:\Users\derek\hunter-knotts"
S = """
## 14. NIGHT RUN - 7/8 SEP 2026, 18:22-21:40 ET (Cowork, Claude Opus 5; Derek-started, "run the nightly")

BASE PROVEN FIRST: night_owner QUIET, verify_all.py ALL PASS at HEAD 0737275, tree clean.
CLOSED AT: commit c77f76d, deployed, live-verified on both sites, verify_all.py ALL PASS
(398 attribution placements). Scorecard: people 161 (unchanged), events 311 -> 315,
documents 236 -> 239, conflicts 61 (unchanged), negatives 42 (unchanged). 0 new chart persons.

WHAT MOVED, and it is not the person count: ahn 6 CECIL DUANE KNOTTS and ahn 7 CAROLYN SUE
KILGORE had no document of any kind - both their events (E0140, E0157) cited prose:card-narrative
and nothing else. They are now on a federal census. ahn 15 MARGARET HATTON likewise had no
document. That is three people on Derek's direct maternal line moved off family prose and onto a
primary record, plus ahn 14 in his own household.

### THE TOOLING FIX, done first and fixture-proven (rule 14: first hour only)
reading_engine.py cut every crop EXACTLY on the region given, so a control cropped to a word's
ink box clipped its ascenders and capitals and the reader failed a control it could not read.
That voided four runs on 6 Sep and one on 7 Sep - VOID BY CONSTRUCTION, not by bad reading.
PADDING IS NOW APPLIED IN THE ENGINE, not by whoever remembers: pad_region() grows every crop
by max(14 px, 35% of the region's short side) on all four sides, local_crop clamps at the image
edge, the PADDED region is what goes on the ledger (check R coverage is only helped), and --pad
overrides it (--pad 0 disables, which is almost always wrong). Fixture scratch/n5/test_pad.py,
13 assertions, ALL PASS on the laptop. No run voided on a clipped control tonight.

### REGISTERED
  362  1950 U.S. census, Monroe Twp, Madison Co., Ind., E.D. 48-84, sheet 32, lines 10-11:
       serial 294, "Knotts, Duane C." HEAD and "Carolyn S" WIFE            route RT0011
  363  1950 U.S. census, Alexandria, Madison Co., Ind., E.D. 48-77, sheet 22, lines 20-24:
       720 W. Adams, serial 187, "Kilgore, Frederick E." HEAD, Margaret WIFE, Jerry L. SON,
       Sandra A. DAUGHTER, William D. SON                                   route RT0012
  364  WILL OF SAMUEL HUNTER SENIOR, Jessamine Co., Ky., Will Book G p. 526, 29 Nov 1848 -
       RESEARCH CONTEXT on ahn 64, the first product of the standing dig to reach the record.
                                                                            route RT0002
  Events E0312 (ahn 6), E0313 (ahn 7), E0314 (ahn 14), E0315 (ahn 15). Identity blocks
  ID003-ID006, none thin. Readings E0312-line10, E0313-line11, E0314-line20, E0314-household,
  E0315-household-line21, SH1848-testator, SH1848-daughters, SH1848-relword.

### THE WILL DOES NOT SAY "SON", AND THAT IS THE FINDING
The orchestrator's own unblind read of Will Book G p. 526 was "I wish my son Saml Hunter to
Remain here with the girls". FOUR independent strong readers over two rounds - cowork-opus and
cowork-fable on the full line, then both again on a dedicated high-magnification crop of the word
alone - read that word as "Law" or "saw" and EVERY ONE OF THEM AFFIRMATIVELY EXCLUDED "son", each
by the same route: this hand's n turns broad at the top and points at the foot, and the letter on
the page does the opposite, turning at the baseline and ending in a terminal that stops at
x-height, which is this writer's w. The word is registered UNRESOLVED. No parent-child link is
taken from that page. This is the gate doing exactly what it was built for: the orchestrator's
plausible reading was the wrong one, and it never reached the record.
  What the will DOES name, both readers agreed and both passed controls: MARY HUNTER, HANNAH
  HUNTER, and a NANCY whose married surname begins Gib- (cowork-fable resolves GIBONY letter by
  letter; cowork-opus gets "Gib" plus a vowel plus a nasal and refuses to pick, and rules out a
  terminal y because the word carries no descender where this hand's y always does). NO THOMAS
  appears in any blind-read region. The testator's own surname is DISPUTED on the opening line
  (opus Hunter, fable Hunten) and reads HUNTER twice lower on the same page where both agree.
  NO NEGATIVE IS CLAIMED: four line-regions of about fifteen were read under controls. Coverage
  is partial and is stated as partial.

### THE ROUTE THAT COMES OUT OF IT - this is the standing dig's next move, and it needs no search
The will leaves the place to be sold at the death of the three women and "Equally divided amongst
all my Children or their heirs" WITHOUT NAMING ONE OF THEM. So the will can never answer the
Thomas question; the SETTLEMENT must, because a settlement has to name the distributees to pay
them. The General Index to Wills 1799-1865, letter H, is ALREADY IN THE RECORD as media/348, and
its "Hunter, Sam'l" row reads, column by column:
      WILLS " 526 | APPRAISEMENTS " 529 | SALE BILLS " 544 | SETTLEMENTS OF EX'ORS & AD'RS  H 108-328
Read by the orchestrator at magnification and then again by an independent reader who mapped the
value to its column by measuring the table's vertical rules in pixels rather than by eye. The
ditto in the WILLS column carries G, which the will page itself confirms (media/364 IS G 526).
  ** SAMUEL HUNTER'S ESTATE SETTLEMENTS ARE AT JESSAMINE COUNTY WILL BOOK H, PAGES 108 AND 328. **
  Route RT0016 is written for them. Route RT0017 is written for the John Hunter settlements at
  F 290 and G 217 (administered de bonis non by Moses Hunter, who also appraised Samuel Hunter's
  estate in Jan 1849 - the same man stands in both Hunter estates).
  WHERE THE PAGES ARE: Ancestry collection 9066 browse, Jessamine County will books, the same tree
  the index images 38-42 came from. On the H-I film already sampled on the laptop
  (scratch/jess_pr_HI_img030-180), the frame arithmetic measured from those six probes is
  page = 2F - 67 for frames up to 90 and page = 2F - 81 from frame 120 on (about 7 slip frames
  between), so H 108 falls near FRAME 87-88 and H 328 near FRAME 204-205. Book H page 1 is near
  frame 34; frames 1-33 are the index. Treat the frame numbers as a bracket to sample, not a
  location - the page numbers on the captured frames are what settle it.
  THE RISK, named: the will made the sale contingent on three deaths, so a final DISTRIBUTION
  naming the children could postdate the executors' settlement by many years and fall outside
  Books H-I entirely. H 108 and H 328 are what the index actually gives; if they turn out to be
  interim accounts that name no heirs, the index's later volumes are the next place, not a sweep.

### THE REVIEWS, and what they took out
RV007 (verifier, opus) and RV008 (second opinion, fable), both VALID, both decoys caught
(E0316 "Kaotts", E0321 "Corolyn"). Neither disputed a transcription. Both attacked the write-up
and both were right; all of this is WITHDRAWN and named on the events:
  - the 363 caption said the two sheets "corroborate each other" and "independently confirm the
    sibling set (Jerry Lee, Sandra Ann, William Dale)". They do not. Neither sheet names the
    other's people, the census gives middle INITIALS only, and Carolyn is not on sheet 22 at all.
  - the 363 caption named ahn 15 as MARGARET HATTON as though the sheet said so. It does not:
    no maiden name, no initial, and a second Margaret (Magee, "Mother") sits on the same sheet.
  - E0312's basis called the inversion Cecil Duane -> Duane C. "ordinary". That is a claim about
    naming habits, not about this document, and the page never writes Cecil.
  - E0313's basis did not say, as E0315's did, that "Kilgore" and "Sue" appear nowhere on it.
  - the reading id "E0315-line21" implied a tighter crop than the readers saw; renamed
    E0315-household-line21 rather than given an invented box.
  The withdrawn strings were then scanned for across the whole record (the 5 Sep lesson); the one
  hit was in the regenerated build artifact and is gone.
  Both reviewers also SUPPLIED facts the orchestrator did not have, now on the events as
  reviewer-read: the enumerators (Gladys H. Edgell, Madonna Florence Smock) and dates (19 and
  11 April 1950), the ages (Duane 19, Carolyn 18, Frederick 42, Margaret 38, Jerry 16, Sandra 13,
  William 12) and the occupations (he a farmer on his own farm, 48 hours; she office work at a
  tire and accessory store).

### THE READS
24 blind engine runs, every one with padded controls. 8 census runs, all controls passed, all
agreed. 16 will runs across two rounds: the FIRST round of 8 lost 6 to a single bad control - the
orchestrator used the flourished folio numeral "526" as a figure control, and six of eight readers
could not resolve it (J26, 126, $26, unresolved). That is the orchestrator's error and it cost a
whole cycle; re-asked with three word controls in the same hand (God, Amen, Witnesses) and 8 of
10 then passed. LESSON, worth hard-coding next: a figure control must be a plain numeral in the
document's body, never a flourished folio or paraph.

### STILL OWED FROM TONIGHT
  1. sh1848-will-son and sh1848-will-date have ONE passing strong reader each (cowork-fable);
     cowork-opus voided on a control both times. They owe an opus re-ask before either can be
     registered as a reading. The date (29 Nov 1848) and the "girls" passage are in the source
     transcription as the orchestrator's read, not as engine readings, and are marked so.
  2. bc1908-mother-bplace (Howard Co. Ind.) still has one strong reader - owed from 7 Sep.
  3. The kn1900 re-ask (media/351, Joseph Knotts's household, slot 96/97) was NOT attempted
     tonight. The engine now pads, which is what defeated it on 6 Sep, so it is a clean re-ask.
  4. tools/night_report.py counts "documents captured" and scores the standing dig by CAPTURE.
     Tonight captured nothing and registered three documents from banked captures, so it reported
     "standing dig NOT ATTEMPTED" while the standing dig was the night's main work. It should
     score registration and reading too, not capture alone.

### ROUTES FOR THE NEXT RUN, in order
1. RT0016 - Jessamine Will Book H pages 108 and 328, the Samuel Hunter estate settlements.
   This is the standing dig and it is now a named page, not a search. Lane A, Ancestry 9066.
2. RT0017 - Will Book F p. 290 and G p. 217, the John Hunter settlements (Moses Hunter, admr
   de bonis non).
3. The opus re-asks owed above (will-son, will-date, bc1908-mother-bplace) - cheap, and they
   close three loose readings.
4. Elmer Kilgore's Indiana death certificate (he is absent from the whole Indiana 1950 index, so
   he died before Apr 1950). It names both his parents and is the one record that settles the
   ahn 56/57 question from evidence instead of by Derek's decision.
5. Carolyn's day and place of death - the record says "May 1998, Alexandria", Find a Grave says
   11 May 1998 at Anderson. One correction, already researched.
6. The kn1900 re-ask for slot 96/97 (Joseph and Susanna Knotts).

### STILL WAITING ON DEREK, unchanged from section 12
Do E0130 and E0155 stay CONFIRMED? Two CONFIRMED marriage events for ahn 56 x 57 rest on the 1889
Tipton entry while their supposed son Elmer was born about 1882-83. Route 4 above is the way to
settle it with evidence instead of a decision, and it did not get worked tonight.
"""
p = os.path.join(WS, "NEXT_SESSION.md")
t = io.open(p, encoding="utf-8").read()
io.open(p, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n" + S)
print("NEXT_SESSION.md ->", len(t), "->", os.path.getsize(p), "bytes")
