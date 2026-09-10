
## 19. NIGHT SESSION - 9/10 SEP 2026, 23:26 ET onwards (Claude Code CLI, Opus 5; Derek: "Complete the chart")

BASE PROVEN FIRST: night_owner QUIET; publish.py exit 0, rules gate passed, 42 checks green;
tree clean at bcb9e9e, nothing unpushed. `python tools\session_start.py` still crashes on cp1252
unless PYTHONUTF8=1 is set (section 18's note holds).

SCORECARD BEFORE -> AFTER: people 161 -> 162 | events 315 -> 323 | imaged documents 250 -> 252 |
conflicts 62 -> 65 | negatives 45 (unchanged) | readings 160 -> 171 | identity blocks 6 -> 9 |
reviews 8 -> 12 (four packages, four decoys caught, none VOID) | routes 21 -> 23 |
chart persons 122 (unchanged) | empty parent slots 123 (unchanged) |
undocumented chart persons 30 -> 31, and that number going the WRONG WAY is honest: the new man at
ahn 56 has a document but no event of his own yet, and his birthplace event is the cheap fix.
SLOTS: 0 FILLED in the machine's counting - 56 and 57 were already occupied, by the wrong people.
What moved is that TWO CHART ANCESTORS WERE THE WRONG PEOPLE AND NOW ARE NOT, on two primary
documents, and a false parent-link that had stood since the chart began is off it.

### THE FINDING THAT MATTERS MOST TO EVERY FUTURE SESSION - BLIND READS RUN FROM CLAUDE CODE ARE NOT BLIND BY DEFAULT

The Claude Code harness injects the repository's LAST FIVE COMMIT MESSAGES into every subagent's
start-up context. Commit bcb9e9e - written by the previous session - contains the sentence
"RT0021 (Elmer La Fayette Kilgore, d. 26 May 1937 Alexandria)". So every blind reader launched in
this repo was handed the name and the death date of the person on the document before it opened an
image.

SIX READERS DISCLOSED IT UNPROMPTED. One of them wrote: "I cannot claim I came to the target line
with an empty head ... a reading that agrees with a name you already had in your head deserves to be
marked down, not up." That is the protocol working exactly as designed, and it is the only reason
this was caught at all.

WHAT WAS DONE ABOUT IT, and it is not a shrug:
  * rt21-fullname and rt21-deathdate had their WHOLE answer inside that sentence. All four runs
    (two targets x two readers) were QUARANTINED to out\_tmp\abandoned_rt21_leak and never entered
    the ledger - the same treatment as the 5 Sep abandoned folders. Nothing is registered from them.
    The full name and the day of death rest instead on Ancestry's own index of the certificate and
    on the orchestrator's read, MARKED AS SUCH on the event, and a clean re-ask is owed.
  * five further targets had ONE token of their answer in the sentence ("Kilgore", "Alexandria").
    Each of those readings carries a CONTEXT LEAK DECLARED paragraph naming the leaked token and
    naming what was NOT leaked - and in every one of them the deciding element was clean.
  * the rest were clean and are declared clean.

THE DURABLE FIX IS A COMMIT-MESSAGE RULE, and it belongs in the standing procedure: a commit
message must not contain the text of a reading that is still owed. Name the route (RT0021), the
county and the record type; do not write the person's name and dates into the subject line until
the blind reads on that document are on the ledger. The leak window is five commits deep, so the
cheapest clean re-ask is simply one taken after five neutral commits have been made.

### RT0021 - THE "BLOCK" WAS NOT A BLOCK. IT WAS A WRONG SELECTOR.

Section 18 recorded Elmer La Fayette Kilgore's death certificate as located in the Ancestry index
and BLOCKED on the image: "no href, no tbody, and a synthetic click lands on the column header",
with three ways past it proposed. None of the three was needed. A recursive walk of the results
page (including every shadow root) found TWO plain anchors on the row - the record page and the
image viewer, image id 45232_356197-01932 - in the first attempt. There were no shadow hosts at
all. The lesson is worth as much as the certificate: when a page is called unreachable, enumerate
what is actually in the DOM before believing the diagnosis.

  376  INDIANA STANDARD CERTIFICATE OF DEATH no. 16925, captured at native resolution
       (2651x2411) under route RT0021 written 9 Sep 20:42:47, well before the capture (check P).
       ELMER LA FAYETTE KILGORE of R.R. #1 Alexandria, Madison County; died 26 May 1937 aged
       54 y 6 m; occupation Farmer; wife LAURA KILGORE; BIRTHPLACE WINDFALL, IND.;
       ** FATHER [G/H]ILBERT KILGORE, born Indiana; MOTHER'S FULL MAIDEN NAME MARY MISER **;
       informant IMOGENE FLEEN[E/O]R of Alexandria; buried 29 May 1937.

### RT0023 - AND THE DOCUMENT THAT SETTLED IT

The father's given name split the two blind readers on its capital (opus Gilbert, fable Hilbert),
which under check T is a dispute that has to survive a search before it may be recorded. The search
that settles it does not need the word at all: find Elmer in his father's household. Route RT0023
was written at 23:51:56 and the 1900 census answered in one query.

  377  1900 U.S. CENSUS, PIPE CREEK TOWNSHIP, MADISON CO., INDIANA, E.D. 106, sheet 13,
       dwelling 80, family 311, captured at native resolution (3702x3680) under RT0023:
         line 67  LEER, CHARLES M.  Head    w m Oct 1848  51  M 10 years   poultry buyer
         line 68  [ditto], Mary J.  Wife    w f Aug 1851  48  M 10 years   4 children born
         line 69  [ditto], Edward   Son     w m July 1874 25  S
         line 70  [ditto], Sumner   Son     w m Jan 1879  21  S
         line 71  KILGORE, JOSEPH   STEP-SON w m June 1878 21  S
         line 72  [ditto], ELMER    STEP-SON w m Nov. 1882 17  S   delivery wagon driver
         line 73  LEER, DAVID M.    Father  w m Aug 1824  75  Wd

** THE CHART HAD THE WRONG MAN AT ahn 56 FOR AS LONG AS THE CHART HAS EXISTED. ** ahn 56 stood as
CHARLES KILGORE and ahn 57 as MARY J. LEER, both resting on nothing but the Slevin Tipton index of
9 Sept 1889 (images 140/141), which reads in both directions "LEER, Charles M. x KILGORE, Mary J."
The record had been calling that a transposition, and L010 closed it on 7 Sep on Derek's word that
the direct line is Kilgore. DEREK WAS RIGHT AND IS CONFIRMED - the line is Kilgore. The inference
drawn from him was wrong. The index was never transposed: Mary J. was a Kilgore WIDOW who married
Charles M. LEER, and in 1900 her two Kilgore boys live in his house as his STEP-SONS, which the
schedule states for each of them personally in a column headed "Relationship of this person to the
head of the family". Charles Leer is her second husband and nobody's ancestor.

  * ahn 56 is now [G/H]ILBERT KILGORE, born Indiana, named as the father on his son's own death
    certificate - the CONFIDENCE_POLICY standard already used for ahn 88/89.
  * ahn 57 keeps her person and her id and takes her real maiden name: MARY J. MISER.
  * the man the chart mistook for an ancestor is renamed CHARLES M. LEER and taken off the chart.
    He is kept, not deleted, and he keeps person id P0048 - the id follows the human, not the slot,
    and the new man at ahn 56 is minted P0194 rather than inheriting it.
  * E0130 (the 1889 marriage as it sat on ahn 56) is WITHDRAWN and detached on the E0208 pattern:
    the marriage is real, the index reading was always right, and E0155 already carries it on
    ahn 57 where it belongs - as her SECOND marriage.
  * C064 opened and SETTLED; C063 opened for the Gilbert/Hilbert capital; L010 re-resolved.

AND IT DISSOLVES THE QUESTION SECTIONS 12, 14 AND 18 KEPT HANDING TO DEREK. "A couple who married
in 1889 cannot be the parents of a boy born in 1882" was never a paradox to be resolved by choosing
which fact to drop. They were not his parents. His birth is now on two documents - Nov. 1882 stated
outright on the census, and 54 y 6 m before 26 May 1937 on the certificate, agreeing to the month -
where before it was prose with nothing behind it.

### THE READS - 26 BLIND RUNS, 78 CONTROLS, 78 PASSED, 0 VOID
Nine targets on 376 and four on 377, each put to cowork-opus AND cowork-fable with three same-hand
single-word controls, cut by hand, proved by eye to hold one complete word with white margin, run
with --pad 0. Regions were placed from the form's own horizontal rules and a dark-ink column
profile in NATIVE coordinates - never from an overview - which is the RT0020 lesson applied.
'Son' was deliberately not used as a control on the census because two of the four targets answer
'Step-son' (rule 26a). Not one run was void on a control.

READERS WHO REFUSED TO GUESS, and each refusal is now in the record:
  * BOTH readers refused the first word of the cemetery name: its ascender zone lies under the
    printed label and one of them enlarged to 8x and reported that the limit is the scan, not the
    magnification. Find a Grave has the family at Park View; that is a LEAD and is not written into
    the place. The event says the name is unresolved.
  * BOTH readers of Joseph's line bracketed part of the surname, and cowork-opus said outright that
    it would not complete a name that was in its injected context - after deciding the contested
    'g' by MEASURING sub-baseline descender ink rather than by impression. The same reader
    overturned its own first reading of the year (1898 -> 1878) on per-digit ink-width profiles and
    reported the correction.
  * BOTH readers of the mother's maiden name gave "Mary Miser" and one said explicitly that it had
    not matched the name against any index and that a longer form is simply not on the paper.

### THE REVIEWS - FOUR PACKAGES, FOUR DECOYS CAUGHT, AND THEY CORRECTED ME SIX TIMES
RV009 (second opinion, fable; decoy E0326, a birth-year bracket flipped to exclude the true
digit) and RV010 (verifier, opus; decoy E0327, 1882 written as 1892) both caught their plant, both
disclosed the harness leak in their own context unprompted - a third and fourth independent
confirmation of it - and both attacked the write-up. Everything they found is folded in and named
on the record:
  * THE STREET CARRIES A LETTER I NEVER SAW. Both rotated the sheet's margin label and read a B;
    the next block of lines is the C street. AND THEY DISAGREE ON THE COMPASS WORD - fable "East
    South B Street", opus "East North B Street" - while Ancestry's index gives "East South Street"
    with no letter at all. Carried as East [South/North] B Street and opened as C065. Not settled
    by picking whichever reviewer I liked.
  * DWELLING 80 AND FAMILY 311 ARE A CLERK'S PENCIL RENUMBERING. The enumerator's ink reads
    dwelling 275, family 308, and both reviewers found it independently; the verifier fixed the
    pencil family number from its neighbours in the same series. I had quoted the pencil as though
    it were read off the schedule.
  * TWO YEAR DIGITS DO NOT SETTLE, AND THEY FIGHT THE PAGE'S OWN ARITHMETIC. The verifier reads
    Mary J.'s birth year as 1857 outright and Joseph's as 1898 outright, in both cases matching
    the digit to the same hand's 7 and 9 on the lines directly below. The age columns on those
    very lines (48 and 21) require 1851 and 1878. C065 records the disagreement instead of
    quietly taking the digit that makes the arithmetic work.
  * "Monroe Township" is nowhere on the certificate - the form has no township blank at all. I had
    supplied it from his other records. Removed.
  * "Windfall, TIPTON COUNTY" adds a county the ink does not carry (it says "Windfall, Ind.").
    Said so on the event; the county is corroborated by image 360, not read off image 376.
  * E0323 named her "Mary J. Miser" while citing only a sheet that calls her by a ditto for LEER.
    The certificate, which is where MISER comes from, is added to its sources.
  * two occupations were missing from the transcription (Edward Leer "Lamp flue gatherer", Joseph
    Kilgore "Plate opener (Tin Mill)"), and the quote of her line carried "4 children born" while
    dropping "2 LIVING" - the figure that does half the identifying work.
  * "the Kilgore boys are hers" and "a Kilgore widow" are INFERENCES. The schedule says step-sons
    OF THE HEAD and nowhere says widow. Withdrawn from the basis text and labelled as inference.
Both reviewers AGREED on E0316, E0317, E0320 and E0321, both endorsed the [G/H] bracket, and the
verifier wrote of it: "do not let anyone quietly resolve it to Gilbert without a better image."
The verifier also said E0319 UNDERSTATES its evidence - "Farmer" is plainly legible - and it stays
PROBABLE anyway, because the reason is a rule and not a doubt.

### THE ORCHESTRATOR'S ERRORS, NAMED
  * I read the informant's line as "Imogene Freeman" from a half-scale overview. It is
    Imogene FLEEN[E/O]R. Both blind readers corrected me independently. This is the third session
    running in which an overview-scale read by me was wrong and the blind readers caught it.
  * I set the occupation event to CONFIRMED citing "Farmer" - which is a CONTROL word on this
    document, not a target. Eight readers transcribed it and all eight passed, but a control is
    not a reading and the record does not get to count one as the other. E0319 is downgraded to
    PROBABLE with the reason written on it, and a target read is owed.
  * the first crops of the certificate clipped the G of Gilbert, the E of Elmer and the leading
    loop of the informant's name; three of five candidate controls held a partial word. All were
    caught by proving the crops by eye BEFORE any reader saw them, which cost one pass and saved a
    round of void runs.

### THE STANDING DIG - WORKED, AND BLOCKED, AND SAID PLAINLY
The hour went to it and it produced a route and a block, not a document.
  * RT0018 (the Jessamine deed by which Samuel Hunter Senior's heirs sold the home place) is
    BLOCKED exactly where the 8 Sep session left it: FamilySearch is signed out in the research
    browser and its catalogue will not open without Derek's credentials. Ancestry has no Kentucky
    deed books. This is Derek's one input and it is the only thing in the queue that needs him.
  * RT0022 was written for the other half of N046's reopen condition - MASTIN HUNTER, the
    administrator of Nathan Hunter's estate, and ATHA HUNTER, who took $113.00 against everyone
    else's $3-$40. Ancestry's 'Kentucky, U.S., County Marriage Records, 1783-1965' has a MASTIN
    HUNTER marrying MARY ALEXANDER in WOODFORD COUNTY on 17 Jan 1825 (collection 61372, record
    1345574) - located, not opened, not captured, not read. That is the next hour of the dig and
    it needs no login.

### NOT ATTEMPTED, and it should be said plainly
The round-robin reached the Kilgore line and the standing dig and no further. Slots 84/85 (James
W. Moore), 90/91 (Felinda Johnson), 96/97 (Joseph Knotts) and 184/185 (David Birkinbine) were NOT
worked at all. The kn1900 re-ask, the three opus re-asks owed since 7 Sep, and Carolyn's day and
place of death were not touched. The session spent its length on one document and the document it
forced, and on the leak.

### ROUTES FOR THE NEXT RUN, in order
1. C063 - the Gilbert/Hilbert capital, and the man himself: the 1880 census of Tipton County for a
   Kilgore household with a wife Mary and a son Joseph aged about 2 (Joseph is born June 1878 on
   image 377), and the Kilgore x MISER marriage in Tipton or Howard County about 1875-78. Either
   names him in another clerk's hand and fills slots 112-115 behind him.
2. MARY J. MISER'S OWN RECORDS - she is now a documented person with a maiden name: her death
   record (Madison or Tipton County, after 1900), and a Miser household in Indiana about 1860-70
   with a daughter Mary J. born Aug 1851. That is slots 114/115.
3. JOSEPH KILGORE, b. June 1878 - Elmer's brother, and the cheapest corroboration on this line:
   his own marriage or death record names the same two parents.
4. RT0022 - Mastin Hunter's 1825 Woodford County marriage, then Atha Hunter. The standing dig.
5. RT0018 - the Jessamine deed. NEEDS DEREK TO SIGN IN TO FAMILYSEARCH in the research browser.
6. The clean re-ask of rt21-fullname and rt21-deathdate once bcb9e9e is five commits back, and a
   target read of the occupation line (E0319).
7. Still owed and still not done: the opus re-asks (sh1848-will-son, sh1848-will-date,
   bc1908-mother-bplace), the kn1900 re-ask, Carolyn's day and place of death.
