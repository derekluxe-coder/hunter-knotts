
CORRECTION TO SECTION 20's ROUTE 6, made 10 Sep evening: "bcb9e9e is now five commits back, so
the window is clean" WAS WRONG when it was written and stayed wrong. At the start of this
session `git log -5` returned f358fef, 6134270, bcb9e9e, 7c1a7db, 20039c6 - bcb9e9e was THIRD
of five, still inside the injection window, still carrying "RT0021 (Elmer La Fayette Kilgore,
d. 26 May 1937 Alexandria)". The rt21 re-ask was NOT clean and was not attempted. COUNT the
window; do not assert it.

## 21. EVENING SESSION - 10 SEP 2026, 19:48 ET onwards (Claude Code CLI, Opus 5; Derek: "Complete the chart")

BASE PROVEN FIRST: night_owner QUIET; publish.py exit 0 and "[6] READY. Both trees complete and
consistent." (64 ok checks); tree clean at f358fef, nothing unpushed. `git log -5` was grepped
token by token for every answer this session was about to ask a reader for - see the correction
above, and see the leak section below, because this run leaked one anyway and by a NEW route.

SCORECARD BEFORE -> AFTER: people 162 (unchanged) | events 325 -> 328 | sources 284 -> 285
(imaged documents 253 -> 254) | conflicts 66 (unchanged in number; C038 SETTLED, so OPEN falls
by one) | negatives 45 (unchanged) | readings 177 -> 180 | identity blocks 10 -> 12 | reviews 13
-> 15 (two packages, two decoys caught, none VOID) | routes 25 -> 29 (RT0026-RT0029) | chart
persons 122 (unchanged) | empty parent slots 123 (unchanged) | UNDOCUMENTED CHART PERSONS 31 -> 30.
SLOTS FILLED: 0. Said plainly, and it is the fourth session running: no ahn slot was filled.
What moved: a chart person who had NO document, NO date, NO confidence value and NO maiden name
now has three sourced events and a maiden name; a conflict open since 31 August is SETTLED on
the exact record it named as its own resolution; and the project gained two capabilities it did
not have this morning.

### THE CAPABILITY, AND IT CHANGES WHAT IS REACHABLE
Section 20 left one tooling job: "the hits come back without snippets, so turning a hit list
into a named page still needs each ark opened one at a time." THAT DIAGNOSIS WAS WRONG, and the
truth is far better. The FamilySearch full-text response carries `content.textDocument` - THE
WHOLE PAGE'S OCR TEXT - and `content.highlightTexts[]` on every hit. A page can be read, triaged
and named without opening anything.
  * scratch/rt26/ft.py      - search; --grep, --full, --save the OCR of every hit.
  * scratch/rt26/sweep.py   - page a query to exhaustion, filter by recordPlace, and STATE ITS
                              OWN COVERAGE ("paged 345 of 345"), so a nil result is a usable
                              fact instead of a shrug.
  * scratch/rt26/probe.py   - triage many phrasings at once before spending a sweep.
  * scratch/rt26/ftfacets.py- collection / place / record-type facets.
  KEEP ALL FOUR. Two traps learned the hard way: `q.place` does NOT filter (a Jessamine query
  returned Louisville newspapers and Nova Scotia deeds) - place is a FACET, and the facet ids
  stop at continent level, so PAGE AND FILTER CLIENT-SIDE. And adding a place WORD to q.text ORs
  rather than ANDs (140,301 hits), so it is a relevance nudge and never a filter.

### ENGINEERING DEBT 10 IS CLOSED - FAMILYSEARCH NOW CAPTURES AT NATIVE RESOLUTION
Debt 10 has stood since 5 Sep: "anc_capture.py has no FamilySearch equivalent; FamilySearch
pages are still screenshot captures" - which is why media/323 came out 434 px wide and its
header had to be re-captured by rotating the sheet 180 degrees. scratch/rt26/fs_tiles.py is the
equivalent: it reads the DeepZoom manifest and stitches every tile. It took media/379 at
4908x4119 from 340 of 340 tiles in one command. TWO THINGS TO KNOW: the ark id in the deepzoom
URLs carries NO `ark:/61903/` prefix (the prefixed form 404s), and the tiles must be fetched
from `www.familysearch.org`, NOT `sg30p0.familysearch.org` - the page runs on www, so sg30p0 is
cross-origin and every fetch dies with "Failed to fetch" (the viewer only ever loads those tiles
as <img>, which CORS does not block but which taints a canvas).

### THE STANDING DIG - AN HOUR, A SHARPER TARGET, AND NO CAPTURED PAGE
RT0026 written first, before anything was opened. Coverage-complete sweeps, each paged to
exhaustion: "Samuel Hunter decd" 345/345 (12 Jessamine pages); "Saml Hunter decd" 57/57;
"Samuel Hunter Senr" 40/40 (0 Jessamine); "heirs of Samuel Hunter" 136/136 (0 Jessamine);
"Saml R Hunter" 108/108; "Thomas Hunter decd" 353/353 (2 Jessamine, both 1880s); "Thos Hunter
decd" 90/90 (0 Jessamine). NO NEGATIVE IS CLAIMED FROM ANY OF IT - full-text OCR is a MACHINE
SCAN, and policy is explicit that a scan is never a read. It is enumerated coverage, reported
here, and nothing was written to negatives.json.
  WHAT IT FOUND. Settlements of Samuel Hunter decd's estate CONTINUE PAST the Nov 1851 "final"
  settlement - Jessamine court orders of 1854 and 1857 each confirm a further settlement with
  the administrator. And MARY HUNTER'S OWN WILL of 4 April 1857 (ark 3:1:33SQ-GPST-9PSY; route
  RT0028 written, page NOT captured) reads, in FamilySearch's OCR: "I will to Daniel Goboney all
  of my interest in the land on which I now reside, with MY TWO SISTERS NANCY GIBONEY AND HANNAH
  HUNTER which is undivided, the amount is about forty seven acres, my interest is one third".
  If a controlled read confirms it, that page (a) states a RELATIONSHIP among the three women
  Samuel Hunter Senior's 1848 will left his place to for life - they are sisters; (b) gives the
  surname that six blind reads of image 364 could only take to "Gib" plus a vowel plus a nasal;
  and (c) DATES THE LAND - still undivided and held in thirds in 1857, so the sale the will
  ordered, the record that must name ALL the children, happens AFTER 1857. That narrows the
  court-order shelf from 1851-1878 to 1857-1878.
  ONE CROSS-CHECK WORTH KNOWING: the same OCR renders H 328's heading as "Samuel R. Hunter SON
  OF Samuel Hunter decd" where the two strong blind readers of image 366 read "Admr of". The
  readers win - OCR is a finding aid, never a reading, and the sentence needs the administrator
  - but it is worth one crop if anyone re-opens that page.

### RT0029 - THE RECORD C038 ASKED FOR, FOUND AND CAPTURED
  379  RUSH COUNTY, INDIANA marriage record: licence issued 25 September 1871 by Benjamin F.
       Tingley, Clerk of the Rush Circuit Court, joining JOSEPH KNOTTS and SUSANNAH SHERRY;
       minister's return filed 30 September - "This Certifies, That I joined in marriage as
       Husband and Wife, Joseph Knotts and Susannah Sherry, on the 27th day of September 1871".
       FamilySearch collection 1410397, ark 3:1:S3HY-6FMQ-PQR.            route RT0029
  C038 had stood OPEN since 31 August asking whether ahn 49 was SUSANNA SHERRY or SARAH SHEERY,
  and its own `resolves_if` read: "find Joseph and Susanna's own marriage record, which would
  state her maiden name at the time it mattered most." This is that record. C038 is SETTLED.
  ahn 49 had NO event of her own - one of the 31 undocumented chart persons. She now has three
  (E0326-E0328), a maiden name, and identity blocks ID011 / ID012 behind her.
  IT DOES NOT FILL 96/97 OR 98/99, and no claim is made that it does: an 1871 Indiana county
  marriage record names no parents - that begins in 1882. Section 20 named this record as the
  route to 96/97; it was right about the record and wrong about what it would yield.

### THE READS - 8 RUNS, 24 CONTROLS, 23 PASSED, 1 VOID
Four targets x cowork-opus + cowork-fable, three same-hand single-word controls each (empowered,
authorized, marriage), every crop cut by hand and PROVED BY EYE before dispatch - which took
THREE rounds, because rounds 1 and 2 were clipped or multi-word ("Husband ana", "Circuit Cou",
"shall be his s", "sufficient aut", "thority."). The fix that finally worked is worth
hard-coding: place control boxes from a COLUMN INK PROFILE TAKEN ABOVE THE BASELINE
(scratch/rt26/words.py), because the printed form's dotted leader rules run ink across the whole
line and defeat gap-finding at the baseline; and read coordinates off a NATIVE-COORDINATE RULER
drawn onto the crop (scratch/rt26/ruler.py), which is immune to the display-scale error that put
every box about 16% out in section 20.
  All four readers of the bride's name agreed on SHERRY, across two independent crops. One
  measured the terminal descender row by row and showed its two limbs CONVERGE into a single run
  - a closed y-loop, not the terminal double-s it was testing against. Their reservations are ON
  the readings and are not smoothed away: "Sherrey" is a live alternative on the terminal letter;
  "rr" versus "nr" differs by one baseline contact this scan does not deliver; and the interior
  minims of the GIVEN name do not separate, so Susanah and Susanna cannot be excluded from the
  strokes alone.

### THE LEAK I CAUSED MYSELF, AND BOTH READERS CAUGHT IT
Section 19's rule is about COMMIT MESSAGES. This run leaked by a different route: THE ENGINE
TARGET ID. The date target was called `m1871-return-date`, and the folder path is handed to the
reader. BOTH date readers found "1871" in it, BOTH disclosed it unprompted before answering, and
both said the same thing: the DAY (27) and the MONTH (September) were hinted by nothing and are
clean blind reads; the YEAR was pre-announced and must be treated as primed. One added that the
year's final figure was precisely the one it had resolved by elimination.
  ** THE RULE EXTENDS: A TARGET ID IS INJECTED CONTEXT. Never put a date, a name, a place or any
  other answer into a target id or a folder name. Use neutral ids. **
  The year does not rest on those runs in any case: the volume is Rush County marriages
  1869-1876, the entries either side are September 1871, and the licence line of this very entry
  carries the year.
  Separately and correctly, the GROOM's name was never put to a reader at all: commit f358fef
  carries "Joseph Knotts was in Rush County before Madison", so his name and the county were
  already inside every subagent's context. It is the orchestrator's read, marked as such on
  ID012, and a clean re-ask is owed.

### THE REVIEWS - TWO PACKAGES, TWO DECOYS CAUGHT, AND THEY CORRECTED ME FIVE TIMES
RV014 (verifier, opus) and RV015 (second opinion, fable), both VALID, both caught the planted
"Jaseph" for "Joseph" and both proved it against the clerk's own "a" forms in "Susannah" on the
line below. Everything they found is folded in:
  * THE PLACE IS AN INFERENCE, NOT A READING. The return never says where the ceremony was.
    "Rush County, Indiana" is the licensing and filing jurisdiction. Now said on all three events.
  * THE OFFICIANT'S MIDDLE INITIAL IS NOT READ, AND MY QUOTE ASSERTED IT. cowork-opus VOIDED on a
    control and reported that MY CROP CLIPPED THE TOPS OF ALL THREE CAPITALS; on what it could
    see it read L where cowork-fable read D. The verifier, working from the full page, said the
    two are not separable in this hand and that there is no second specimen of this signer's
    capitals on the opening to calibrate against. The quote now reads "Samue[l] [D/L]. Harlan"
    and the reading is NOT registered (check Q: one passing reader is not two). THIS IS THE
    FOURTH SESSION RUNNING IN WHICH A BLIND READER CAUGHT A CLIPPED CROP OF MINE - and this one
    I had proved by eye and still got wrong, because the clipping was at the TOP edge, where the
    capitals run out of frame and the word still looks complete.
  * THE RUSH COUNTY BRIDGE CONTRADICTS ITSELF, and RV015 found it: the 1880 Union Township
    household is said to include daughter Pearl, but the 1900 census read gives Pearl born
    DECEMBER 1880 - six months after the June 1880 enumeration. Both cannot be true of one child.
    That identity fact is demoted from corroboration to a lead that itself needs checking.
  * THE 1951 LICENCE IS INDEX-ONLY WITH NO IMAGE, and both reviewers insisted that be said,
    because it is one of the two legs of the identification and the weaker one. RV014 also found
    two PRE-EXISTING defects in that source's own entry: it promotes the bare index locality
    "Madison, Indiana" to "Madison County" (Madison, Indiana is also a city, in Jefferson
    County), and it asserts a previous wife Lydia dead in 1949 with nothing behind it. Recorded,
    not repaired - they are not this session's to rewrite silently.
  * RV015 WAS ASKED DIRECTLY whether the stated facts establish the identification or would
    equally fit a different couple of the same names, and its formulation is the one adopted:
    the events are CONFIRMED FOR THE PERSONS NAMED ON THE RECORD, and the attachment of those
    persons to ahn 48/49 is an ARGUED identification resting partly on evidence that lives
    outside the review package.

### TWO DEFECTS IN THE REVIEW MACHINERY ITSELF (engineering debt, new items 20 and 21)
  20. review_pack.py SHIPS AN EMPTY `readings` ARRAY even when `reading_id` is set on every
      event. Section 20 recorded this defect and believed setting reading_id fixed it; it did
      not. Both reviewers reported they could not check a single text_read against its box, so
      the blind-reading protocol that justifies CONFIRMED was unverifiable from what shipped.
  21. THE BLIND REVIEW PACKAGE LEAKS THROUGH ITS MEDIA FILENAMES. RV014 pointed out that
      `379_1871_Rush_County_Indiana_marriage_record_Knotts_Sherry.jpg` hands the reviewer the
      year, county, state and both surnames before a pixel is opened, and that each item's
      caption is a full narrative of the record shipped beside the quote the reviewer is supposed
      to test independently. Stage review media under neutral names.

### WHAT THE GATE CAUGHT (check S, twice, and right both times)
The publish REFUSED first because E0327/E0328 cited Grover Knotts's 1951 licence as a source for
ahn 49 while that source's own `people` list held only the groom - then, once the people list was
corrected, REFUSED AGAIN because ahn 48 was now listed on a document that no event of his
rendered. Both were fixed by making the record say what the document says (the licence names
BOTH parents), never by dropping a citation to get past the check.

### NOT ATTEMPTED, and it should be said plainly
Slots 84/85 (James W. Moore), 90/91 (Felinda Johnson) and 184/185 (David Birkinbine) got a
full-text sweep each and nothing more: RT0027 was written for Birkinbine and NO PAGE WAS CAPTURED
on any of the three. No slot was filled. The standing dig produced no captured page for the
fourth session running. The opus re-asks owed since 7 Sep, the rt21 re-ask, the new officiant
re-ask and Carolyn's day and place of death are all still owed.
  WHAT THE SWEEPS DID SHOW, and it is worth the next session's time:
  * "Felinda Johnson" 28/28 and "Filinda Johnson" 6/6 paged to exhaustion, with NO Floyd County,
    Indiana record in the corpus at all. Her 1888 register really is an errand, not a search.
  * "David Birkinbine" 24/24, "David Burkenbine" 2/2 and "David Birkenbine" 13/13 paged to
    exhaustion: the ONLY pre-1850 hits anywhere are LANCASTER COUNTY, PENNSYLVANIA court and tax
    records of 1818-1843 - a David Birkenbine a generation older than ours, in the
    Pennsylvania-German county the surname comes from. That is the first concrete lead on slots
    184/185 in four sessions, and it is one lane-A capture away.

### ROUTES FOR THE NEXT RUN, in order
1. THE 1880 CENSUS OF UNION TOWNSHIP, RUSH COUNTY - Joseph Knotts, wife Sue, children Pearl,
   Lela F., Flora, Cora. It turns this session's ARGUED identification into a settled one and it
   resolves the Pearl/December-1880 contradiction RV015 found. Cheapest high-value item in the
   queue, and fs_tiles.py takes it directly.
2. SLOTS 98/99 are searchable for the first time, because ahn 49 finally has a maiden name: a
   SHERRY household in Rush County in the 1860 and 1870 censuses containing a Susannah born about
   1850, and her own death record. Neither was touched this run.
3. RT0028 - MARY HUNTER'S 1857 WILL (ark 3:1:33SQ-GPST-9PSY). Route written, page named, not
   captured. Two strong readers on "my two sisters Nancy Giboney and Hannah Hunter" and on the
   forty-seven acres.
4. THE STANDING DIG'S SHELF IS NARROWED TO 1857-1878: full-text the Jessamine COURT ORDERS
   1856-1862, 1862-1867, 1868-1873 and 1873-1878 for the sale of the home place. Mary's own will
   proves the land was still undivided in 1857, so the sale is after it.
5. SLOTS 184/185 - the Lancaster County, Pennsylvania Birkenbine records of 1818-1843 (above).
6. The owed re-asks, all of them now under the neutral-id rule: m1871-officiant on a re-cut crop
   that does not clip the capitals; sh1848-will-son, sh1848-will-date, bc1908-mother-bplace;
   rt21-fullname and rt21-deathdate once bcb9e9e is ACTUALLY five commits back (count it).
