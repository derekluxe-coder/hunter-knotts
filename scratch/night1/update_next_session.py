# -*- coding: utf-8 -*-
"""5 Sep 2026 07:10 ET: NEXT_SESSION.md updated with the night-1 results, the standing capture method, the tool
changes made tonight, and the next slots. Read-modify-write; every anchor is asserted."""
import os
P = os.path.join(r"C:\Users\derek\hunter-knotts", "NEXT_SESSION.md")
s = open(P, encoding="utf-8").read()

def rep(old, new):
    global s
    assert old in s, "anchor missing: " + old[:60]
    s = s.replace(old, new, 1)

# ---- §1 first action: what is done, what is next
rep("4. Start the loop in §0 at the top of the growth queue. Tonight's E0060 reads (§6)\n"
    "   are DONE; do not re-run them.",
    "4. Start the loop in §0 at the top of the growth queue. NIGHT 1 (5 Sep, §7) is DONE:\n"
    "   slots 92/93 FILLED (David Birkinbine, Sarah Ann Carr), the Moore newspaper route\n"
    "   CLOSED as a coverage gap (N040), Mattie's certificate registered (media/321). Do\n"
    "   not redo those. NEXT SLOTS, routes already named in §7: (a) Stephens x Birkinbine\n"
    "   marriage, Madison Co. 27 Jan 1896 (FamilySearch index entry 'Rebecca Berkenbide' in\n"
    "   'Indiana, Marriages, 1811-2019' - check it for a page image) - may name Rebecca's\n"
    "   parents on a primary record and documents 22 x 23;\n"
    "   (b) the 1910 census page for Nathaniel + Margaret, Monroe Twp. (index MKPV-46G);\n"
    "   (c) the 1860 census, Lafayette Twp., Madison Co. (index M4N6-J7G 'Nathn Burkenbun')\n"
    "   for David Birkinbine's household and C052; (d) Thomas Hunter 128/129 per\n"
    "   tools/routes.py. Tonight's E0060 reads (§6) are DONE; do not re-run them.")

# ---- §2: the standing Lane A capture method + tonight's tool notes
rep("- Cowork's Linux-VM shell (the \"device\" shell) mounts the repo read/write.",
    "- LANE A CAPTURE, THE STANDING METHOD (proved 5 Sep on media/322): Ancestry images\n"
    "  are fetched at native resolution as tiles through the research browser\n"
    "  (tools/browser_worker.py on CDP port 9333, profile tools/browser-profile; Derek\n"
    "  logs in there himself) with scratch/anc_capture.py run by\n"
    "  tools\\venv\\Scripts\\python.exe through the runner: 48 tiles -> 3959x2919 in 17 s.\n"
    "  The Chrome-extension screenshot-and-stitch route gives 1568 px and its pencil\n"
    "  fields are unreadable (three blind readers failed the 'Farmer' control on it);\n"
    "  use it only for FamilySearch, whose viewer has no tile API in that script yet.\n"
    "  FamilySearch viewer: it will not pan to the top margin; rotate the sheet 180\n"
    "  degrees (Shift+R twice), pan with Shift+arrows, screenshot, rotate the file back\n"
    "  (media/327 was made that way). Blind-folder images for the cloud readers must be\n"
    "  cropped from the full-resolution file, not from the stitch.\n"
    "- device_commit_files DELIVERED A STALE COPY once tonight (a script edited twice in\n"
    "  the cloud arrived as its first edit). After committing any script, md5sum it on\n"
    "  the laptop against the cloud copy before dropping the job that runs it.\n"
    "- publish.py's broken-image check reads every 'media/NNN' token on the rendered page\n"
    "  up to the next space, so prose like '(read on media/327)' fails the gate. In\n"
    "  captions, notes and basis text write 'image 327'; keep 'media/...' for ids only.\n"
    "- reading_engine.py parse_final (5 Sep, reported): the TARGET field is now taken up\n"
    "  to '| CONFIDENCE:' so a pipe-delimited census row is recorded whole; before, the\n"
    "  ledger kept only the text before the first pipe.\n"
    "- Cowork's Linux-VM shell (the \"device\" shell) mounts the repo read/write.")

# ---- §5 debts: status
rep("9. Four abandoned PENDING folders from the first round-2 attempt (native-size\n"
    "   controls, never shown to a reader) sit in out\\_tmp\\abandoned_r2 — outside the\n"
    "   engine dir and outside git; they never entered the ledger.",
    "9. Four abandoned PENDING folders from the first round-2 attempt (native-size\n"
    "   controls, never shown to a reader) sit in out\\_tmp\\abandoned_r2 — outside the\n"
    "   engine dir and outside git; they never entered the ledger. Night 1 added one\n"
    "   more of the same kind (m322-mother-name cowork-opus, round 1) in\n"
    "   out\\_tmp\\abandoned_night1.\n"
    "10. anc_capture.py has no FamilySearch equivalent; FamilySearch pages are still\n"
    "    screenshot captures (media/323 is 434 px wide - its header needed media/327).\n"
    "11. E0260 (Nathaniel's occupation 'Farmer') and E0266 (maiden name 'Carr') are\n"
    "    PROBABLE on the orchestrator's read; a blind reader at full resolution has not\n"
    "    resolved either word. The verifier read '[F/L]armer' and '[S/L]ara[h] [C/L/G]..'.\n"
    "12. The 1850 age '2' for Nathaniel is three weeks inconsistent with 22 Jun 1848 if\n"
    "    reckoned by the census day (noted on E0256, not a conflict).")

# ---- §7 new section
s = s.rstrip("\n") + """

## 7. NIGHT 1 — 5 Sep 2026, 01:00-07:30 ET (the first run of the §0 loop)

SCORECARD DELTA: chart persons 116 -> 118 (ahn 92 David Birkinbine, ahn 93 Sarah Ann
Carr); events 247 -> 266; documents +7 (media/321-327); conflicts +2 (C051 James W.
Moore's birthplace; C052 David Birkinbine's birthplace); negatives +1 (N040); readings
51 -> 74. Slots: FILLED 2 (92, 93); CLOSED 1 (Moore/Barnaby newspapers in the free
archives: a coverage gap, enumerated); links CONFIRMED on a primary record for the
first time: 42x43 -> 21 (E0250, Mattie's own certificate) and 92x93 -> 46 (E0257).

WHAT WAS CAPTURED AND HOW
- media/321 Mattie (Moore) Mehling Word's 1922 death certificate: Ancestry 60716
  record 4507089, three viewer screenshots stitched (1115 px). Parents 'James Mo[?]'
  and 'Hen[?]t B[a/o]rn[e/a][?]y', both fields blind-read by two readers (all
  controls passed). Father b. England (contradicts the legacy PEI narrative -> C051).
- media/322 Nathaniel Birkinbine's 1912 death certificate: Ancestry 60716 record
  4990676, image 44494_350163-02103, FULL-RESOLUTION tile capture. Parents 'David
  B[irkinbine]' and '[S/L]ara[h] [C/L/G]a[??]' in pencil: four readers agree on
  'David' + B and on '[S/L]ara[h]'; the full surnames are the orchestrator's read
  and the indexer's. Round 1 on the stitched capture was VOID for every reader.
- media/323, 324, 327: 1850 census, Jefferson Twp., Henry Co., Ind., sheet 386,
  household 42 (David 26 Farmer Ohio; Sarah Ann 23 Ind; Nathaniel 2 Ind), FamilySearch
  DGS 004192455 image 438, blind-read by two readers each (tier B, all controls passed).
- media/325, 326: Chronicling America title lists (New Albany: two titles, issues
  10 Sep 1904 and 16 Apr 1881; Madison County: none) - the evidence for N040.

WHAT THE VERIFIER FOUND (fresh opus subagent, before publish) and what was done:
a stray '1'-shaped stroke above the birth day (recorded; the age arithmetic settles
22); 'maried' not 'Maried'; the undertaker's initial A/S; the physician's name only
'F. [G?]. He[??]t'; the township field's first word overwritten; two reading boxes that
cut off 'Ind' (widened, images re-opened); the sheet number 386 unverifiable on the
434-px file (media/327 captured); the Swope child's age 3 not 2; the 325 caption
overstated what the screenshot shows (rewritten from the issues view); E0262/E0264
birth years as ranges (1823/1824, 1826/1827) with the census-day arithmetic written
out. Every finding is in the record's own fields; nothing was smoothed.

ENGINE LEDGER after night 1: cowork-fable 11 runs, 2 voided; cowork-opus 10 runs,
2 voided (all four voids are the low-resolution stitch of media/322 and one 'Madison'
read as 'Michigan'). Transcripts: scratch/vision_test/engine/m321-*, m322-*, m324-*.

ROUTES FOR NIGHT 2 (rule 10b, named before opening anything):
1. ahn 23 Rebecca Birkinbine's parents on HER OWN record: the Stephens-Birkinbine
   marriage, Madison Co., 27 Jan 1896, book 6 p. 82 (FamilySearch index XFWW-2T1 says
   no image; a second index entry, 'Rebecca Berkenbide' in 'Indiana, Marriages,
   1811-2019', showed in her similar-records list on 5 Sep - open it and see whether
   that collection carries the page image). May also name Harry Stephens' parents -> 44/45.
2. ahn 46/47: 1910 census page, Monroe Twp., Madison Co., ED 108 sheet 11B (index
   MKPV-46G) - the identity bridge for E0255 is index-only until this is captured;
   Margaret's parents (94/95): her own marriage record, Madison Co., c. 1873-75.
3. ahn 92/93: 1860 census, Lafayette Twp., Madison Co. (index M4N6-J7G); the
   Birkinbine-Carr marriage, Henry Co., c. 1845-48 (FamilySearch Indiana Marriages);
   David's death record / Find a Grave (Madison Co.). Settles C052 and E0266.
4. ahn 42/43 James W. Moore + Harriet Barnaby: their own records - 1870 census New
   Albany (Floyd Co.), the Moore-Barnaby marriage (Floyd or Clark Co.), Harriet's 1889
   death (Floyd Co. health office; FamilySearch's 'Indiana, Death Index, 1882-1920'
   may carry it). The newspaper
   route in the free archives is CLOSED (N040); the New Albany Ledger 1875/1889 is
   microfilm only.
5. Thomas Hunter 128/129 per tools/routes.py (unchanged: no document yet names his
   parents; the 1840 census tallies are in the record).
"""
open(P, "w", encoding="utf-8", newline="\n").write(s)
print("NEXT_SESSION.md updated:", len(s), "chars")
