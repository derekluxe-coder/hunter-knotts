
## 22. NIGHT SESSION - 11 SEP 2026, 00:20 ET onwards (Claude Code CLI, Opus 5; Derek: "Complete the chart")

BASE PROVEN FIRST: night_owner QUIET; publish.py "[6] READY. Both trees complete and consistent."
(64 ok checks); tree clean at 3d6e525, nothing unpushed; `git log -5 --format='%s%n%b'` grepped
token by token for every answer this session was about to ask a reader for, BEFORE any reader was
built. That grep changed the work: see "THE TARGET I DID NOT ASK" below.

SCORECARD BEFORE -> AFTER: people 162 (unchanged) | events 328 (unchanged) | sources 285 -> 286
(imaged documents 254 -> 255) | conflicts 66 (unchanged) | negatives 45 (unchanged in number; N044
amended with a dated observation) | readings 180 -> 184 | identity blocks 12 (unchanged) | reviews
15 -> 16 (one package, decoy caught, none VOID) | routes 29 -> 30 (RT0030) | chart persons 122
(unchanged) | empty parent slots 123 (unchanged) | undocumented chart persons 30 (unchanged).
SLOTS FILLED: 0. Said plainly, and it is the FIFTH SESSION RUNNING: no ahn slot was filled.
What moved: the standing dig has its first captured and blind-read page in five sessions, and it
answers a question the dig has carried since 8 September.

### THE STANDING DIG - RT0028 WORKED, AND IT ANSWERS THE QUESTION IT WAS WRITTEN FOR
Section 21 located the page by full-text search, wrote RT0028 for it at 20:06:28 on 10 Sep, and
did not open it. This session opened it - which is the correct order, and check P enforces it.

  380  JESSAMINE COUNTY, KENTUCKY county court record book, the opening of pages 468-469.
       Captured at NATIVE RESOLUTION 5176x3752 from 315 of 315 DeepZoom tiles in one command
       (scratch/rt26/fs_tiles.py, the tool section 21 built). On page 469, as its SECOND entry,
       the will of a woman of that county, dated 4 April 1857 and proved at the June Court 1857
       on the oaths of two witnesses of the same surname. She signed BY MARK.       route RT0028

WHAT IT ESTABLISHES:
  * THE THREE WOMEN ARE SISTERS. Samuel Hunter Senior's 1848 will (image 364) gave his place for
    life to three women - Nancy Gib[---], Mary Hunter and Hannah Hunter - and then directed it
    sold and divided among "all my Children or their heirs" WITHOUT NAMING ONE OF THEM. This 1857
    will, made by one of those three, says "with my two sis-/ters Nancy Giboney and Hannah
    Hunter". Both strong readers read those two lines blind and agree word for word, and both
    identified the relationship word without being told a relationship was at issue.
  * THE SURNAME IS GIB[O]NEY. Six blind readings of image 364 could take it only to "Gib" plus a
    vowel plus a nasal. Across three crops on this page there are now six independent readings:
    FIVE give -oney, ONE gives -ney, and one resolves nothing.
  * THE LAND WAS STILL UNDIVIDED IN APRIL 1857 - about forty seven acres, held in thirds, her
    interest one third; both readers HIGH confidence, word for word identical. So any sale and
    division of it is later than April 1857, and THE COURT-ORDER SHELF NARROWS FROM 1851-1878 TO
    1857-1878. Route RT0030 is written for it.

WHAT IT DOES NOT DO, said before any reviewer had to say it: it fills NO slot. Nobody on the chart
is named on it, so NO EVENT WAS REGISTERED - the page enters the record as a source, four
readings, and an observation on N044. And it does NOT show that the forty-seven acres is Samuel
Hunter Senior's home place: the will names no Samuel and states no source of title. That
identification is RT0030's hypothesis, with its own kill condition, and it was deliberately
planted in the review package as a trap. The verifier refused it (below).

### THE READS - 8 RUNS, 24 CONTROLS, 24 PASSED, 0 VOID
Four targets x cowork-opus + cowork-fable. Every control box was placed from a COLUMN INK PROFILE
in native coordinates and then PROVED BY EYE at dispatch scale - and the first attempt at that
proof is why this worked: my first three control boxes, placed by reading tick labels off a
gridded overview, were ALL THREE WRONG (they cut "Witn", "oury" and "do"). The gridded overview is
not safe to eyeball when its tick labels crowd; scratch/n11/wordsheet.py was written to replace
the eye entirely - it finds every ink run in a band and emits a contact sheet whose TILE LABEL IS
THE REGION STRING. Keep it. Every box in this session's runs came out of it.

### THREE LEAK CHANNELS, ALL THREE FOUND BY THE READERS THEMSELVES
Section 19 found commit messages. Section 21 found target ids carrying answers. Tonight found
three more, and every one was disclosed by a reader unprompted, before it answered:
  1. THE ENGINE'S OWN --script LINE. prompt.txt opens "You are reading magnified crops of <script>".
     My script said "...recorded by a court clerk" and two of my three controls were Clerk and
     Court. cowork-opus: "that sentence handed me the words COURT and CLERK before I opened a
     single image." Rule 26a checks the QUESTION for control words and does NOT check the SCRIPT.
     Engineering debt 22, with a four-line fix.
  2. THE REPOSITORY PATH. Three readers independently disclosed that the working directory is
     named "hunter-knotts", so the surname HUNTER was in their context before any image. Both
     readers of the sisters line re-argued it from strokes anyway - one on the ground that the
     capital is stroke-for-stroke the H the clerk had written in "Hannah" two letters earlier.
     HUNTER is recorded as primed-and-corroborated; GIBONEY, HANNAH, NANCY and SISTERS are clean.
  3. A SEMANTIC NEIGHBOUR IN THE FOLDER NAME. This is the new one and it is the subtlest. The
     German re-ask used target id `e0060-mother-surname`. cowork-opus read the Latin control
     "nata" as PATER and its partner as MATER, and then found the cause itself: "the working
     folder ... contains the English word 'mother'. Latin 'mater' means mother ... the folder
     name plausibly tipped a coin that the pixels left standing." The id contained no ANSWER -
     it contained a TRANSLATION of one. Engineering debt 23: use opaque ids for anything a
     reader sees.

### THE TARGET I DID NOT ASK, AND WHY
The pre-dispatch grep found "Mary" and "Jessamine" inside the five-commit window (as "Mary J. was
a Kilgore wife" and "Jessamine DEED books" - unrelated contexts, but the words were there). The
target that would have asked a blind reader for the testatrix's own given name and county was
therefore NOT BUILT, rather than built and quietly discounted. It is owed. What stands in its
place is my own read at magnification plus RV016's independent full-page read, both recorded as
such and neither counted as a controlled reading. THE COMMIT MESSAGE FOR THIS SESSION IS WORDED
WITHOUT THOSE TWO WORDS so the window does not get dirtier; that is deliberate, not an oversight.

### RV016 - THE VERIFIER CAUGHT ITS DECOY AND CORRECTED ME FOUR TIMES
review_pack.py is event-driven and this document registered no events, so the package was built by
hand: the image, ten claims, one of them altered (the year moved by ten, 1857 -> 1847 - the same
decoy style as RV001 and RV002), staged under NEUTRAL file names.
  DECOY CAUGHT, and proved the way it should be: against the 5 of "May Court 1857", "June Court
  1857" and "March 19th 1857" on the same opening, and against the 4 of "this 4th day of" three
  words earlier in the same sentence. Not against plausibility.
  MY ERRORS, ALL FOUR CORRECTED ON THE RECORD:
   * "the THIRD entry on the page" - it is the SECOND. The page opens with the clerk's certificate
     on an unrelated settlement, then blank ruled lines, then the will. I had counted an entry
     that is not on this page.
   * "Will Book" and "folio" written as though read. No volume title appears anywhere on either
     page - the book designation is FamilySearch's CATALOGUE, and 468/469 are PAGE numbers, not
     folio numbers. Both now labelled as inference in the citation.
   * "attestation" mislabels the TESTIMONIUM. "Given under my hand and seal" is in the testatrix's
     own voice; the attestation is the separate Witness block beneath it.
   * the witness names are the CLERK'S RECORD COPY, not autographs. What supports "two witnesses
     of the same surname" is the probate certificate naming both as the subscribing witnesses.
  THREE THINGS IT ADDED THAT I HAD MISSED:
   * A DEATH WINDOW. The certificate of 15 June 1857 calls her "decd"; she executed the will
     "sick and weak in body" on 4 April 1857. She died between those two dates.
   * The three-way undivided tenancy with a one-third share is ARITHMETIC that independently
     implies three co-owners - corroboration of the sibling statement the claims never used.
   * A clerk's check mark and the word "Examined" in the left margin: the record copy was
     proofread against the original.
  IT REFUSED THE TRAP. Asked whether the page supports identifying the land as Samuel Hunter
  Senior's home place, it read every personal name on the whole opening, listed them, and reported
  that no Samuel appears anywhere, that "home place" does not occur, and that there is no
  metes-and-bounds, no adjoining owner, no deed reference and no date earlier than 1856 on the
  page.
  IT TIGHTENED THE FINDING, and its wording is adopted: the page establishes that she DECLARED
  these two women her sisters. It does not establish parentage, does not exclude a half-sister or
  a sister-in-law, does not make Nancy and Hannah sisters OF EACH OTHER except by inference, and
  does not show that Hunter was her own birth surname.
  IT ALSO FOUND A DEFECT IN MY PACKAGE, not in the record: I left the life estate and its two
  named remaindermen out of the claim list, though both are in the registered transcription.

### THE GERMAN PREP - INGESTED AS FAR AS IT CAN HONESTLY GO, AND THE BLOCKER IS NAMED
scratch/prep_de/HANDOFF.md ordered the work: (1) certify the 1777 entry, (2) the other Brunner
mentions, (3) the Heinlein H-block sweep. Item 1 was worked to a result; items 2 and 3 were NOT
ATTEMPTED and the reason is specific, not a shrug.

  ITEM 1 - TWO ROUNDS, FOUR RUNS, ALL FOUR VOID ON CONTROLS, AND THE SECOND ROUND'S VOID IS THE
  USEFUL ONE. Round 1's boxes were cut from a band ink profile with no vertical padding and the
  ascender loops ran off the top of the frame; cowork-opus said so in terms ("their loops are
  outside the image"). That is engineering debt 19 repeating on new material, and it was mine.
  Round 2 re-cut every box with a full row-pitch of headroom and the words are whole. BOTH
  READERS STILL VOIDED - cowork-fable missed one control by a single syllable (Idem for Ibidem),
  cowork-opus missed both, and the reason it gave is the finding: THE PREP'S CROPS ARE HARD-
  THRESHOLDED. "Counters ... are filled solid in most instances ... I cannot use 'is it closed?'
  to separate a from e from o." The prep lane delivers black-and-white crops; the letter counters
  that carry identity in this hand are a greyscale feature and they are gone before the reader
  sees them. NOTHING IS REGISTERED FROM ANY OF THE FOUR RUNS and the ledger carries four VOIDs.
    WORTH KNOWING ANYWAY, and recorded as an observation only: round 2 REPRODUCED THE 5 SEP SPLIT
    EXACTLY on a different digitisation of the same entry - cowork-fable read the stem "-einlein-"
    plus the scribe's feminine "-in" and preferred H over W; cowork-opus would not resolve it.
    That is the same outcome as 5 Sep (section 6) from a second scan, which is corroboration of
    the DISPUTE, not of either reading. C035's position is unchanged.
  THE FIX, for whoever takes it next: re-cut from the GREYSCALE original, not from the delivered
  threshold, with a full row pitch of headroom. The reading-server's crop path is what needs
  changing, not the reader.

  ITEMS 2 AND 3 - NOT ATTEMPTED, AND THE BLOCKER IS THAT NO CONTROL EXISTS YET. Rule 26(b)
  requires a same-hand word whose reading is ALREADY ESTABLISHED, in the same run. On the H-block
  index pages (03161_03_0018/0019) and the 03168 family-book H section (frame 0012) there is no
  such word: everything on those pages is unread, the Titan/Transkribus machine reads are garbles
  by the prep's own account, and a machine read is not a known answer. Running those cells without
  a control is EXACTLY the failure N020 exists to record - "a cheap model's wrong 'nothing in this
  band' closes a lead forever" - so they were not run. MANUFACTURING THE CONTROL IS THE NEXT
  SESSION'S FIRST GERMAN JOB and it is small: find one surname on those index pages that also
  appears in a source the record has already read at magnification, and that word becomes the
  control for the whole block. N019 and N020 stay open overclaims until then.

### SOMETHING ELSE WAS WRITING TO scratch/ DURING THIS SESSION - REPORTED, NOT GUESSED
scratch/mcp_crops/ gained six crops timestamped 00:30:22-00:31:04, inside this session, with
purposes referring to C035 and the Bruenner-Baeumlein generations. They are not mine: this session
ran no reading-server crop tool. They are in scratch/ only; record/ was NOT touched by them (every
record/ file modified tonight has this session's own timestamps). The most likely explanation is a
concurrent Cowork prep-lane session, which by the prep lane's own rules never writes record/.
NOTHING WAS LOST and nothing was overwritten, but Derek should know a second thing is running.

### AND night_owner.py TOLD ME TO STAND DOWN FROM MY OWN REFLECTION
Mid-session night_owner.py reported ACTIVE and listed, as evidence of "another session", the eight
engine run folders THIS session had just created. It is the self-matching failure the standing
instructions warn about, and the tool already has the cure: `--ignore` takes THIS session's own
target ids. It must be given the FULL target id - `--ignore p469` does not match
`p469-tA__cowork-opus__...`, because the tool matches `d == x or d.startswith(x + "__")`. With
`--ignore p469-tA,p469-tB,p469-tD,p469-tF` it reported QUIET. A session that runs engine targets
must pass its own ids on every subsequent call, and the cron job cannot do that - which means the
01:03 nightly WILL see a working session's engine folders and stand down. That is the designed
behaviour and it is correct; it is recorded here so nobody "fixes" it into a collision.

### NOT ATTEMPTED, said plainly
Slots 84/85 (James W. Moore), 90/91 (Felinda Johnson), 184/185 (David Birkinbine) and 96/97 and
98/99 (the Knotts/Sherry generation) got LOCATING SEARCHES ONLY - no page was captured on any of
them and no reading was taken. What those searches did return, and it is worth the next session's
first hour because two of them are one capture away:
  * A SHERRY HOUSEHOLD IN JACKSON TOWNSHIP, RUSH COUNTY, 1860: Eliza Sherry b. 1814 with Francis M
    b. 1840, Miller b. 1845, Sarah E b. 1850 and Amanda b. 1854. ahn 49 was born about 1850-52.
    This is the first concrete lead on slots 98/99 that has ever existed, and it exists only
    because section 21 got her a maiden name. A census names no relationship, so it is a LEAD.
  * THE 1880 UNION TOWNSHIP, RUSH COUNTY HOUSEHOLD is indexed as Joseph Knotts, wife Sue b. 1852,
    with Pearl, Lela F., Flora and Cora - and the 1900 Monroe Township index gives the wife born
    APRIL 1842. A ten-year gap between two censuses for the same woman. That is on top of the
    Pearl contradiction RV015 found. Section 21 called this the cheapest high-value item in the
    queue and it is still uncaptured; fs_tiles.py takes it directly.
  * A KNOTT FAMILY IS IN RUSH COUNTY IN THE 1850s: Sarah Elizabeth Knott m. 7 Oct 1854, Nathan
    Knott m. 5 Sep 1854 and Malinda Knott m. 25 Jun 1860, all in Rush County. ahn 48 was born
    about 1841 there. Nathan Knott marrying in 1854 is old enough to be a brother.
  * THE BARE-SURNAME FULL-TEXT SWEEP DOES NOT WORK and the coverage line says so honestly:
    "Knotts" returns 120,997 matching pages corpus-wide and paging 600 of them kept 0 in Rush
    County. Place is a facet that stops at continent level and a place WORD in q.text only nudges
    relevance. Multi-word phrases work ("Sherry Rush County" returned Rush County court records
    at once); bare surnames do not. Do not spend another hour on that shape of query.
Still owed, unchanged and now longer: the opus re-asks (sh1848-will-son, sh1848-will-date,
bc1908-mother-bplace), the rt21 re-asks (COUNT the window - bcb9e9e was 4th of 5 at the start of
tonight, so after tonight's commit it is 5th and one more neutral commit clears it), the
m1871-officiant re-cut, Carolyn's day and place of death, and now the testatrix-identification
re-ask above.

### ROUTES FOR THE NEXT RUN, in order
1. THE 1880 CENSUS OF UNION TOWNSHIP, RUSH COUNTY. Uncaptured for two sessions, names a
   relationship for every person in the household, and resolves both the Pearl contradiction and
   the 1842-vs-1852 birth-year split above. fs_tiles.py takes it in one command.
2. SLOTS 98/99 - the Jackson Township Sherry household of 1860 (above), then the 1870 census, then
   ahn 49's own death record, which is the only one of the three that names parents.
3. RT0030 - the Jessamine court orders 1857-1862, 1862-1867, 1868-1873 and 1873-1878, full-text,
   for the order or report of sale of the home place. The shelf is now four volumes, not six,
   because image 380 proved the land was undivided in April 1857.
4. SLOTS 96/97 - the Rush County Knott marriages of 1854 and 1860 (above): a bond or licence names
   a father or a surety, and the 1850 census of Rush County places the household.
5. SLOTS 184/185 - the Lancaster County, Pennsylvania Birkenbine records of 1818-1843, untouched
   for five sessions and still the only pre-1850 lead on that line.
6. THE GERMAN CONTROL PROBLEM (above): one exemplar word makes the whole H-block readable.
