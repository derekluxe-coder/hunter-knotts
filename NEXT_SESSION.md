# NEXT SESSION — the operating page. Read this, then the record. The record wins.

This file says HOW to work. What is TRUE about the family lives only in record/.
If this file contradicts record/, record/ is right and this file is stale — fix
the file, not the record.

**It is 200-odd lines on purpose.** On 17 Sep 2026 it was 2,329 lines and that
was measured as a direct cause of the project stalling: ~50,000 tokens of
reading before the first search. The whole of the old file, and every 22.x
session note, is preserved verbatim in
`NEXT_SESSION_ARCHIVE/2026-09-17_operating-file-before-the-cut.md`. Nothing was
deleted. If you need the history of a decision, read the archive; do not
re-litigate it here.

---

## 0. THE STANDING ORDER — Derek, 5 Sep 2026

"I just want to say 'complete the chart', you do it, it's documented, accurate,
with the GEDCOM and the database and the front-facing sites. Period."

And 17 Sep 2026: **"The only thing that matters is completing the project."**

COMPLETE means, per empty ahn slot: **FILLED** from a registered document that
names the relationship for that person; or **CLOSED** by a logged negative that
enumerates every unit opened; or **CONCLUDED** by a graded conclusion (below);
or **BLOCKED** with the blocker named. Never from a member tree, a compiled
genealogy, or a plausible name.

## 1. WHAT CHANGED ON 17 SEP — read this before anything else

The chart grew for seven days, the reliability machinery was built on 11 Sep,
and then `record/events.json` did not change for six days. Queue-ledger
movements in the project's whole life: **zero**. The cause was not a broken
tool; it was that "done" had been defined out of reach, so the only thing the
machine could emit was a negative. Derek authorised five changes.

**(a) A FOURTH WAY TO CLOSE A SLOT: the graded conclusion.** `tools/conclude.py`.
A written argument citing **≥2 registered documents**, naming **≥1 excluded
alternative with its reason**, and stating **what would overturn it**. Graded
PROBABLE, never CONFIRMED. Withdrawable. `queue_ledger.py close --slot N --via
GC001` re-validates it at the moment of closing, so it cannot be weakened after
the slot shuts. `PROBABLE may now extend the chart ONLY when a valid GC backs
it` — an ungrounded PROBABLE still extends nothing, and a member tree still
extends nothing, ever.

**(b) CONTROL CARDS ARE NOW OPTIONAL.** They are unobtainable on whole classes
of document — measured, not argued: on a printed form a clearance sweep
systematically selects the printed *typography*, because form type is well
spaced while handwriting is crammed between ruled lines. Two Indiana
certificates in two different hands failed this way; on a Kentucky will book the
clerk's lines interleave so no rectangle isolates a word. It was the largest
single source of halts (397 items prepped, 0 certified, six days).
*Unchanged:* two required reader families, blind folders, one vote per reader,
`--new-evidence` to re-ask, disagreements recorded verbatim and never averaged,
an eye as tiebreak. A control-free run is recorded `uncontrolled=true` and the
engine prints **UNCONTROLLED READ** — accepted, never invisible. Still use a
control when the page offers a clean same-hand isolated word.

**(c) THIS FILE WAS CUT** from 2,329 lines to this. Archive above.

**(d) TWO HOOKS WERE FIXED.** The corrections gate fired on the *count* of human
messages, so a question or a one-word "Go." forced a paperwork cycle — three
times in one session, once blocking the hand-back while the session waited for
permission. It now classifies: a short question or an ack is not a catch, and
anything substantial still is (fails safe). The checkpoint hook banked
NEXT_SESSION.md/CLAUDE.md instantly under the subject "checkpoint:", so the
orchestrator's written reasoning was discarded — that is why 596 of 735 commits
say "checkpoint" and only 32 ever touched record data. Those three files are now
held for 15 minutes so a reasoned commit wins; durability is delayed, not lost.

**(e) RUN THE FULL GATE ONCE, AT CLOSE-OUT.** `publish.py` is 8–14 minutes and
was run five times in one session (~50 min of waiting) because each registration
re-dirties the deploy trees. Use `python integrity.py` during the work — it
answers the same content questions in **seconds** and cleared two real gate
failures that way. Then one `publish.py --deploy --verify-live` at the end.

**(f) CLOSE OUT IN THIS ORDER, AND MAKE THE LAST STEP THE LAST STEP.**
`publish.py --deploy --verify-live` → commit record/ with **explicit paths**
(never `git add -A`) → push → `python tools/alignment_check.py` → and finally
`python tools/night_owner.py --close`. That last command is a statement about
the past, not a reservation, so nothing may touch record/ after it; if something
does, the next session is correctly told ACTIVE again. `--close` **refuses**
while record/ has uncommitted changes and names the files, because a hand-off
declared over unbanked edits is a false statement. Done properly, Derek can
start a new session the same minute with nothing to remember and no waiting —
which is the whole point, since the alternative was telling him to sit out
45 minutes or recite a sentence about his own publishing run.

## 2. SESSION START (short)

1. `python tools/status_dashboard.py` — the routing line must read
   `anthropic-direct` or there is **no record work this session**.
2. `python tools/night_owner.py` — QUIET before anything touches record/.
   **FIXED 17 Sep — the old "if the only recent toucher is you, it is you"
   note is gone.** The check could not tell a live second writer from a session
   that had just finished, so every productive session left the next one blocked
   for 45 minutes; recorded as a defect three times and never fixed, and on
   17 Sep it made Derek's own hand-off confusing enough that he had to ask what
   to do about it. A session's LAST act is now `python tools/night_owner.py
   --close`, which writes `out/session_closed.marker`; if that marker is newer
   than the newest record/ touch, this run prints a NOTE naming the hand-off and
   proceeds. It cannot hide a real collision — a crashed or still-running
   session never reaches its last act and still reports ACTIVE, and a session
   that closed and then kept editing makes its own touch newer than the marker,
   which fires the gate again. If you DO see ACTIVE, believe it.
3. `python tools/daily_check.py` — any **FAIL** line is the first work item.
4. Read `record/RESUME.md` and the queue below.

## 3. THE WORK QUEUE — in order, most decisive first

**BEFORE THIS LIST, two cheap items found on 17 Sep that are already on disk and
need no login, no credit and no capture — both written up in full in section 7:**
**(i)** read the **physician's certification band on `media/382`** blind; it
plausibly settles a date of death that is currently registered as DISPUTED and
therefore blank. **(ii)** answer the one genuinely owed engine run,
**`kn1900-rel-line70`** — a Madison County census relationship column, staged
6 Sep, valid key, never answered. Both were hidden behind a stale-run warning
that was counting eight deliberately-abandoned folders as owed work.

**1. CERTIFY THE GENERAL INDEX HUNTER BLOCK (`media/346`–`350`). No login, no
credit, already on disk at ~21 Mpx.** All five carry `transcription: null` and
"no blind engine read yet", yet **every** book-and-page target in the Hunter dig
derives from that one uncertified read — and one of its bracketed ditto
book-letters is now *proven wrong*: the "Hunter, Athy … Settlements [I] 236"
cite points at a page holding Thos. J. Brown's sale bill and James Hiter's
settlement, with no Hunter on it, and the nearest explicit book letter above that
column is **J**, not I. Certify before spending a paid-login hour on cites taken
from it. Controls are optional now, so this can simply be read.

**2. SLOT 128 — MADISON COUNTY, not Jessamine. SETTLED: Derek re-aimed it on
17 Sep** ("I'll take all of your recommendations"), so `record/priorities.json`
standing[0] now names Madison and its four Jessamine routes are retired into
`routes_retired_17sep`. His five stated LINES were not touched. Do not
re-litigate the county; work it. Evidence, for the record: the bond it hunted is
already held (`media/113`) and reads "both of **Madison** Cty", 10 Apr 1822;
Madison Will Book A (1787–1813) contains **no Hunter of any kind**; four STRONG
Jessamine negatives (N044–N047) say no; and there is **not one Madison
order-book route** in `routes_log.jsonl`. So: **Madison county court index
1787–1852 (FamilySearch DGS 7857240 / film 1534019), letter H, then Order Books
c.1805–1821, for a guardian appointment** — the one record class that names the
child *and* the deceased parent in words. Route 1 (the marriage bond) is
**structurally dead**: two obligors only, "Tho·s [his mark] Hunter" and "Peter
Rentfroe", no consent clause for a groom of ~22. Retire it.

**3. THE FINDING AID NOBODY HAD USED.** The 1940 WPA inventory of Jessamine's
archives (exploreuk.uky.edu, printed pp. 164–166) states the *General Index to
Wills indexes ONLY the Will Book series*. The loose **"ESTATES, 1799–, 120 f.b."**
(entry 242, "showing: date, names of estate, fiduciary, and **HEIRS**") has its
own separate **"INDEX TO ESTATES, 1799–"** (entry 243), and all pre-1860 guardian
appointments are in **Order Book County Court** (entry 229, 25 vols A–X). So "no
Hunter, Thomas in the General Index" means only that he left no *Will Book* line.
Pull the letter-H page of entry 243.

**4. `media/382` AND `media/384` CAN NOW BE READ.** Both were blocked solely on
the control card. Both are determinate: Indiana certificates with printed FATHER
and MOTHER fields. `media/384` is the native 7.53 Mpx re-capture (parents block
at `[800,1570,850,430]`); `media/382`'s band is in
`scratch/RT0033_STAGING.md`. Two families, no control, disagreements verbatim.
These are the shortest path to a filled slot on lines 2 and 5.

**5. SLOTS 90/91 — FREE, VERIFIED RETRIEVABLE, ZERO LOGIN.**
`http://images.wvculture.org/863796/00444.jpg` (HTTP 200, 4476×4262) is the
7 Apr 1855 Ohio Co. WV age affidavit, index id 12407157 — and **eighteen** free
Stephens birth-register images for Ohio Co. 1853–1868 carry **parent columns**.
Cheapest genuinely new evidence on the chart. Bears on the open JONES-vs-JOHNSON
question and C059/C060.

**6. THE GERMAN CONVEYOR IS UNBLOCKED** — 397 prepped items, 0 certified, held
six days by the control-card rule. `scratch/prep_de/RUNSHEET.md` steps 1–10.
C035 still waits for Derek's eye; do not spend his attention elsewhere.

**7. N047's OWN REOPEN CONDITIONS** — page 192 of Jessamine Will Book I
(`scratch/jess_pr_HI_img470.jpg`, 0 tile voids) is captured and unread; RT0019
covers pp. 185 **and** 192 and only 185 is done. Also the codicil the clerk's
certificate says was *not fully proven* — a codicil is exactly where an omitted
child gets named.

**DO NOT** claim absence from `scratch/jess_pr_HI_img467.jpg`: it has a
pure-black 512×512 tile void at x1024–1535, y0–511, above a will's opening line.
Absence from a partial image is not absence. Refill the tile first.

## 4. OPERATIONAL FACTS WORTH KEEPING (each cost a session to learn)

- **Media does not live at `media/`.** Every `media/NNN` id resolves under
  `deploy/main/media/`, `deploy/share/media/` and `snap/main/media/`.
  `reading_engine --image` needs one of those prefixes.
- **Ancestry native capture:** open the viewer in the research browser (Chrome,
  CDP 9333, profile `tools/browser-profile`), then
  `tools\venv\Scripts\python.exe scratch\anc_capture.py <name>`. Needs the venv
  (system python has no `websocket`). The tile descriptor reports the image's own
  dimensions — that is the holder's ceiling; do not chase more.
- **FamilySearch full-text search works and is the best tool on the project.**
  `/search/full-text/results?q.text=...`. Quoted phrases are ANDed strictly (two
  phrases usually returns 0). County-court wording like `"held for Madison"`
  finds that county's order books. Film browser: `/search/film/<DGS>?i=<n>`.
  Results render client-side — wait for the DOM to settle before reading it.
- **`--pad N` means exactly N** (fixed 13 Sep, verified on the artifact 17 Sep:
  runs.json records the region and `padded:false`).
- **Verify the artifact, not the request.** Compare **decoded-pixel** md5 (PIL
  `tobytes`), never byte md5 — delivery adds a C2PA block.
- **Aim a band by render and eye, never by arithmetic.** "Fits" is not "aims".
- **Commit subjects inject into every subagent:** no person names, no dates, no
  years, ASCII only. Never `git add -A` — explicit paths.
- **Never run git from the Cowork Linux VM** (index.lock).
- **Madison County *Indiana* marriages are not online** (image-restricted); the
  index entries are usable.
- `publish.py`'s broken-image check reads `media/NNN` tokens to the next space —
  write "image 327" in prose, keep `media/...` for ids.
- **The pre-tool guard has false positives**: heredocs, `sed 's/x/y/'`, and any
  line of the form `name = RD…` (its `VAR_ASSIGN` regex reads `rd` as the DOS
  delete command — this blocked a read-only audit twice on 17 Sep). Rename the
  variable; do not fight the guard, and never route around a real denial.

## 5. THE NEVER LIST (five, absolute)

1. **Never write record/ while routing is Z.ai** — every subagent would be the
   same model, which is fake independence.
2. **Never `git add -A` or `git add .`** — explicit paths only.
3. **Never deploy from an uncommitted tree**, and never push `main-history-local`.
4. **Never let two sessions write record/ at once** — `night_owner.py` QUIET first.
5. **Never treat narration as completion.** A slot closes only through
   `tools/queue_ledger.py` with a validated id. Never fill a slot from a member
   tree or a plausible name. Never automate Ancestry/FamilySearch beyond
   human-paced reading (ToS; Derek's paid accounts).

## 6. GATES, IN ONE LINE EACH

`integrity.py` (seconds, use constantly) · `publish.py` READY/REFUSED (8–14 min,
once at close-out) · `--deploy --verify-live` (deploys both sites and checks them
live) · `alignment_check.py` (local == GitHub == live) · `daily_check.py` (a FAIL
is your first work item) · `queue_ledger.py` (the definition of done;
hash-chained) · `conclude.py` (graded conclusions) · `route.py` **before** any
capture (check P) · `look.py` (a page counts as read only if logged at ≥90% of
native) · `review_pack.py`/`review_ingest.py` (decoy reviews).
A refusal is the chain working. **A repeated refusal is evidence about the rig:
the work owed is the diagnosis, not another roll of the readers.**

## 7. DEBTS

- ### THE BIGGEST ACCURACY DEBT ON THE BOARD — MEASURED 18 Sep. READ THIS FIRST.
  **32 events graded CONFIRMED cite an engine read that does not meet the
  two-reader rule, and 21 of those citations name a target read ONLY by
  `claude-sonnet` — the reader Derek removed 5 Sep, whose votes count for
  nothing by policy.** 54 events are affected in total.
  Reproduce with `python scratch/_s19/resolve_linkage_discrepancy.py`.
  Worst offenders seen: E0238, E0239, E0242, E0243, E0244 (all CONFIRMED, all
  citing a banned-reader-only target), E0240 (cites one banned-only and one
  single-reader target), plus E0001/E0139/E0155/E0188/E0220/E0224/E0225/E0237
  (CONFIRMED on a `claude-opus`-only read — not banned, but ONE reader, not two).
  **WHAT IT DOES AND DOES NOT MEAN.** It does NOT automatically mean those facts
  are wrong; several may carry other support (an eye pass, a review, a second
  document) and the `read_by` prose may cite one line of support among many.
  What it does mean is that **the engine read named cannot carry a CONFIRMED
  grade**, so each needs a genuine two-family read or an explicitly stated
  single-source reason.
  **DO NOT LAUNDER THIS.** The adversarial verifier that found it warned that
  the false reassurance ("bookkeeping, not bad readings") pointed in the exact
  direction that invites an edit to make the problem disappear. Nothing has been
  edited. Re-read the bands or state the reason; never quietly re-grade.
  **AND THE METHOD LESSON, which cost two wrong measurements to learn:** my
  first check of this AGREED with the false reassurance, because it matched
  events to readings through the structured `reading_id`/`reading_ids` field —
  and **only 42 of 332 events have one.** 290 events cite their reads in PROSE
  (`read_by`, `basis`, `note`). Any audit that walks structured pointers only is
  blind to seven events in eight. That is the same dangling-pointer family as
  the 17 Sep fix, and it is much larger than one event.

- **`tools/queue_ledger.py` HAS NO REOPEN OR UNCLOSE, so a closure is
  IRREVERSIBLE.** Found 18 Sep by the verifier that stopped a proposed German
  closure: `seed()` rebuilds the open-slot list as the empty slots minus every
  slot with a movement, and no subcommand anywhere in `tools/` reverses a
  movement. A wrong closure would therefore remove a genuinely open ancestor
  slot from the work queue permanently and silently, while putting nobody on
  the chart. **Treat every closure as one-way until this is fixed**, and fix it
  before any batch closing. The hash chain means a reopen must be a new
  compensating movement, never a deletion.

- **CHECK Q's BLIND SPOT IS NOW VISIBLE (fixed 18 Sep) — the entry below is kept
  for its reasoning, but step (a) is DONE.** `rules/checks/check_reader_policy.py`
  now prints every unjudged reading by id with a count, and `--preview-legacy`
  judges them without touching the exit code. Proven safe before committing:
  `evaluate()` is element-for-element identical before and after and the failure
  count is unchanged, so nothing that passed yesterday fails today. Step (b) —
  deciding the id policy — is still open, and see the accuracy debt above for
  what the blind spot was hiding.

- **CHECK Q ENFORCES THE TWO-READER RULE ON 20 OF 190 READINGS. MEASURED 17 Sep.**
  `rules/checks/check_reader_policy.py` decides whether to judge a reading by
  matching its id against `r"E(\d+)"` and comparing to the policy cutoff
  `event_id_after = E0301`. So it judges **20** readings and **silently skips
  170** — every id shaped `RT0020`, `SH1848-relword`, `N047`, `NH...`, `JH...`,
  `audit3`, plus every E-numbered reading at or below E0301. Skipped is not
  passed and not failed: **no judgement at all, and no output line saying so.**
  The backbone rule of the whole method — two independent reader families on any
  handwriting — is therefore enforced on roughly one reading in ten.
  **DELIBERATELY NOT FIXED 17 Sep, and this is the reasoning:** turning it on
  starts judging 170 existing readings and some will fail, which is a real piece
  of record work with consequences, not a three-line patch to bolt on at the end
  of a session. Do it FIRST in a session with room to handle the fallout, not
  last. Two sub-tasks, in order: (a) make the skip VISIBLE — print one line per
  unjudged reading, so the blind spot can never again be invisible while the
  check prints reassurance; (b) then decide the id policy deliberately. Note the
  connection: `SH1848-relword`, the one outstanding re-ask below, is an `SH` id
  and so check Q cannot police it either way.
- **READ THE PHYSICIAN'S CERTIFICATION BAND ON `media/382`. Cheap, and it settles
  a blank field.** Four blind bands were read on that 1917 Randolph County
  certificate; the date-of-death band came back DISPUTED (one family "June
  [blotted] 3", the other refusing the month), so **no date of death is
  registered from it.** Lower on the same sheet the attending physician writes
  four of his own dated statements — attended to 2 June, last saw alive 2 June,
  signed 3 June, burial 5 June. **That band was never read blind.** Two reviewers
  noticed it while checking the work, but a review is not a reading and must not
  become a vote. The document is already captured and on disk; this is one crop
  and two readers.
- **ONE GENUINELY OWED ENGINE RUN: `kn1900-rel-line70`** (`cowork-fable`, staged
  6 Sep, unanswered 12 days, valid key on file, no registered reading). It is the
  relationship column of a 1900 census sheet — Monroe Township, **Madison
  County**, the Knotts household — i.e. squarely in the American lane and in the
  county that is now the standing dig. It was invisible because the stale-run
  warning was counting eight dead folders alongside it. Answer it.
- **ONE OUTSTANDING RE-ASK: `sh1848-will-relword`** (both families,
  `new_evidence=true`, staged 7 Sep). Lower priority than the above: the original
  reading `SH1848-relword` **is** registered, so the record is not missing an
  answer — this is a re-ask that was launched and never completed.
- `record/veins.json` is `{"veins": []}` while 47 of 60 captured Jessamine
  will-book frames are unread. Do not make "the 60 frames on disk" a vein's unit
  universe — that is a range of convenience the coverage law forbids.
- `record/conflicts.json`: 67 entries with 23 distinct free-text status strings,
  16 "LEGACY — UNTRIAGED". Nothing can be counted or gated on prose. Needs an enum.
- All 397 work-ledger items have `kind: None`.
- `integrity.py`'s `SEARCH_DIRS` uses `_HOME = dirname(ROOT)`, so three of its
  media search paths point *outside* the project and never resolve. Masked by the
  read_log warn-branch.
- `media/382` is missing from `snap/main/media`.
- Lancaster County **Pennsylvania** is the wrong state for the Birkinbine line —
  the phrase appears nowhere in record/; it lives only in old handoff prose.
- Full engineering-debt history: `scratch/INFRASTRUCTURE_DEBTS.md` and the archive.

## 8. HOW TO WRITE FOR DEREK — a standing correction, 17 Sep

He asked for plain English **three times in one session**: "explain in plain
English, kindly", then "I'm still confused. What is happening right now,
friend?", then "Please explain all of this to me simply and plain english
without skipping anything." Three requests is not a preference, it is a defect
report about how this project communicates.

**The rule:** plain English. Define every term the first time — "slot", "control
card", "the gates" mean nothing to a reader who did not build them. Short
sentences. Lead with the answer. Say what it means for the tree, not what the
tool did. Never skip the bad news, and never pad the good news.

**And this is not separate from the bloat — it IS the bloat.** The same habit
that produced a 2,329-line operating file and 1,988 lines of notes-about-notes
produces paragraphs Derek has to decode. If a finding cannot be said plainly it
is probably not understood yet. Write the short version first; if the long
version is needed, it goes in the archive.

**What he measures.** Not activity, not gates passed, not tokens spent: whether
the chart moved. "The only thing that matters is completing the project."
Report closures first, blockers second, machinery last or not at all.

**Say the honest bottom line out loud.** On 17 Sep the machinery was fixed and
ZERO slots closed, and he was told exactly that in those words. A green board is
not a finished job. He can act on bad news; he cannot act on a clean-looking
report that hides it.

**The gate that fired to record this was RIGHT.** The same session had just
narrowed the corrections gate so questions and one-word answers no longer
trigger it (3 of his 6 messages now count, down from 6 of 6). This message
counted, correctly, because it was a real catch. That is the fix working, not
over-suppressing.

## 9. DON'T HAND HIM A TEST YOU COULD RUN YOURSELF — 17 Sep

**His catch, and it is a standing rule now.** Told that the next session would
either close a slot or prove the diagnosis wrong, he answered: *"Before I copy/
paste anything into a new session, will you please make sure I get a complete
diagnosis so we're not guessing going into the next session?"*

He was right and the offer was wrong. I had written a falsifiable test and then
asked **him** to run it. That is the same failure class as narrating instead of
closing: it looks rigorous and it moves the work onto the person who cannot do
it. **If a claim can be tested with the tools in hand, test it before reporting
it.** Ship the answer, not the experiment.

**So it was tested, and the diagnosis is now empirical.** `media/382`, blocked
for weeks, went through the full path with **no control card** - the exact rule
that changed. Four bands, both required reader families on every band, eight
blind runs, every one recorded `uncontrolled=true`:

- header, AGREED: Randolph County | Nettle Creek Township | Registered No. 104
- her own line, AGREED: FULL NAME **Susan Knotts**, **Widowed**, husband
  **Joseph Knotts**, age **66 years 3 months 16 days**
- parents, AGREED: **NAME OF FATHER David Sherry** | **MAIDEN NAME OF MOTHER
  Eliza Sherry**
- date of death, **DISPUTED** (fable "June 3"; opus "unresolvable - month
  ink-blotted, day only 3[?] or 7[?]") - so NOTHING is registered from it.

**THE CONTROL CARD WAS THE REAL BLOCKER.** The evidence had been sufficient all
along; the rule was refusing to let it register. Registered: ID014 (validated
"not thin"), event E0332, persons ahn 98 David Sherry and ahn 99
Eliza [Sherry?].

**Three findings a proxy test would have hidden:**
1. **The mother's maiden surname is NOT established.** The "MAIDEN NAME OF
   MOTHER" blank holds the FATHER'S surname - the classic informant error. Both
   families confirm what is written; that does not make it her birth name. Hence
   "Eliza [Sherry?]", and the bracket means what it looks like.
2. **The certificate's own arithmetic does not close.** 19 April 1851 to a death
   in early June 1917 is 66y 1m, not the 66y 3m 16d written. The YEAR is what
   both the stated date and the stated age support - and that **settles C067 for
   1851 over the 1900 sheet's 1842.**
3. **It confirms a lead already in the queue:** the 1860 Jackson Twp, Rush Co.
   SHERRY household (an Eliza Sherry b. ~1814, with Francis M, Miller, Sarah E,
   Amanda) has never been captured. It is now the obvious next document - it
   would corroborate the parentage and may give her real maiden name.

**STATE AT THIS WRITING: THE SLOTS ARE NOT YET CLOSED.** Check O requires two
independent blind reviews of E0332, each carrying a planted decoy - PKG032
(verifier) and PKG033 (second opinion). Both were dispatched to fresh readers
and were still running when this was written. **A reviewer that misses its decoy
is VOID and the review is re-run.** If either DISAGREES, the event is reworked,
not argued with. Only after both pass do slots 98 and 99 close through
`queue_ledger.py close --slot 98 --via E0332` (and 99).
The gate also refused two earlier defects in this registration and both were
fair: the quote did not name her, and a single-source CONFIRMED carried no
stated reason. Both fixed before the reviews.

## 10. FIX WHAT YOU CAUGHT *AND* WHAT YOU MISSED — 17 Sep

**His instruction:** *"will you please fix the errors you caught AND the other
ones you've missed so I can get the most out of the next session."*

Standing, and stronger than it sounds. Reporting a caught error is not the job;
neither is fixing only the ones that happened to surface. **Go looking for the
misses, and fix them before handing over.** A caveat left in a report becomes
the next session's wasted hour.

**What that turned up, fixed and break-tested:**
- `integrity.py` demanded a conflict CITE its evidence and never checked the
  citations resolve. A plausible media filename written from memory passed it.
  Now caught, both directions tested.
- The corrections gate had two holes: a bare **"No."** sat in the
  acknowledgement set (a veto is not an ack, and skipping it is the exact
  failure this gate exists to prevent), and a **challenge phrased as a short
  question** was skipped. Both closed; 17 cases tested; the loop-breaking
  behaviour still holds on this session's own transcript.
- `checkpoint.py`'s reasoned-hold read the file time through a RELATIVE path, so
  off the project root it silently did nothing. Now absolute, and matched
  exactly so a `.bak` cannot sneak in.
- ahn 99 carries `name_status`: CONFIRMED is the RELATIONSHIP, not the name. Do
  not hunt her parents under the bracketed surname until a second document gives
  it.
- `policy.json` now names the RISK that optional control cards accept, not only
  the reason - two readers can agree on the same wrong word - with four
  conditions where a control should still be cut, non-English script first.
- The graded-conclusion close is now exercised END TO END, on a throwaway copy
  so the real hash-chained ledger was never written
  (`scratch/_s18/test_gc_endtoend.py`).

**TWO LESSONS THAT COST MORE THAN THE BUGS, both mine, both from this pass:**

1. **AFTER EDITING A GATE, PARSE IT AND RUN IT BEFORE TRUSTING ANY TEST THAT
   USES IT.** My first citation-check edit landed between an `if` branch and its
   `elif` - a SyntaxError - so the whole integrity check stopped running, and my
   own break test reported "not caught" instead of "the file will not parse." A
   silent gate is worse than no gate, because it still prints reassurance.

2. **A CHECK THAT LOOKS FOR THE WRONG THING REPORTS ABSENCE — DO NOT WRITE THAT
   DOWN AS A FINDING.** I claimed the chart does not distinguish a reasoned
   conclusion from a documented fact, and wrote that withdrawal into
   `policy.json`. It was false: the probable tier renders ochre (`st-p`/`tt-p`)
   against confirmed's green, with a legend entry. I had grepped for a class
   named `.probable`, which does not exist, and turned absence of evidence into
   evidence of absence - inside the very file meant to keep the record honest.
   **When a check says "nothing there", verify the check is pointed at the right
   thing before believing it.** This is the same failure the project already
   logged six times as "a fresh image metric disagreed with the picture and the
   picture won" - it just arrived from a new direction.

## 11. THE PLAIN-ENGLISH RULE DID NOT TAKE — 17 Sep, fourth request

**He asked a fourth time:** *"Explain everything you just said in very basic,
plain english without skipping any of the material."*

Section 9 above was written earlier the same evening, after his third request. It
says: define every term, short sentences, lead with the answer. **Then the very
next report I wrote was dense enough that he had to ask again.** So the rule was
recorded and not followed, which makes it worth more than a rule - it is
evidence about how this failure actually happens.

**What went wrong, concretely.** I wrote the report for someone who had been in
the room all day. It used "check Q", "tier B", "dangling pointer", "band",
"slot", "gate" with no explanation, packed three clauses into every sentence, and
led with mechanism instead of consequence. Each sentence was true. The whole
thing was unreadable to the person it was for.

**THE OPERATIONAL RULE, which is stronger than "write plainly":**
WRITE THE PLAIN VERSION FIRST, AND SEND THAT ONE. Do not draft the technical
version and then translate on request - translation on request means he has
already had to ask. Before sending any report, take every term a stranger would
not know and either define it in the sentence or delete it. If a sentence has
three clauses, make it three sentences. Say what it means for the tree before
saying what the tool did.

**A useful test that costs nothing:** would this paragraph make sense to someone
who has never opened this repository? If no, it is not finished. He is the reader
- not the archive, not the next session, not me.

## 11b. HIS CONFUSION IS A BUG DETECTOR, NOT A COMMUNICATION PROBLEM — 17 Sep, fifth and sixth requests

**This is the most useful thing learned today. Read it before section 8.**

He said it twice more, after section 11 was already written:

> *"You said 'Give it about 45 minutes first, or just tell it the recent file
> activity was my own publishing run.' — I don't know what that means."*

> *"You said '10 engine runs pending over 4 hours — transcripts owed.' … I have
> no idea what that means."*

Six requests for plain English in one day. Sections 8, 9 and 11 all already said
"write plainly", and it kept happening, so **"try harder to write plainly" is a
failed prescription and must be replaced by a mechanical one.**

**THE SHARED MECHANISM, which is narrower than section 11 guessed.** Both times I
did not write dense prose. I **pasted a tool's own output into a sentence
addressed to him** and let the machine's phrasing stand as English. "Give it
about 45 minutes" is the night-owner window. "10 engine run(s) pending >4h —
transcripts owed" is a literal `daily_check` warning line. Both are fine as
machine output and both are meaningless to a reader who is not holding the
source file.

**THE RULE:** NEVER QUOTE A TOOL'S OUTPUT TO HIM WITHOUT TRANSLATING IT IN THE
SAME BREATH. If a sentence contains a gate name, a check letter, a count from a
warning line, an id, or a window in minutes, it is machine output wearing a
sentence's clothes. Translate it or cut it. A status line is evidence *for me*;
it is never a report *to him*.

**AND THE PART THAT ACTUALLY MATTERS — BOTH TIMES HIS CONFUSION WAS POINTING AT
A REAL DEFECT, NOT AT MY WORDING.**

* *"I don't know what that means"* about the 45 minutes → the one-writer check
  could not tell a live second writer from a session that had just finished, so
  every productive session locked the next one out. Recorded as a defect three
  times and never fixed. Result: `night_owner.py --close`.
* *"I have no idea what that means"* about the ten owed transcripts → **eight of
  the ten were deliberately abandoned folders** the daily check was never taught
  to skip (one of their own notes says the marker "exists so daily_check stops
  counting this folder as a stale pending run" — never wired up). Underneath it:
  the engine's `answer` path would happily file a run whose folder says *"Do NOT
  answer this run"*, and one such folder **still had a finished transcript in
  it** — a control patch had handed the reader the answer, and that vote would
  have counted toward two-family agreement.

Neither was a writing problem. **In both cases the correct response to "I don't
understand that sentence" was to go read the thing the sentence described, and
in both cases there was a bug at the bottom of it.** The jargon was not merely
unclear — it was *concealing* something, because I had accepted a machine's
summary without checking whether the summary was true.

**SO THE OPERATIONAL ORDER IS:** when he says he does not understand something,
do not re-word it. **Go and verify the underlying claim first.** If it survives
verification, then explain it plainly; if it does not, fix it and say what was
wrong. Treat every "what does that mean?" as an unexamined assertion of mine that
has just been flagged — because twice in one evening, that is exactly what it
was. His catches must never need catching twice; this one needed catching twice
already, which is why it is written as a procedure and not as an aspiration.

### Weighed against the standing order and the gates

The hook requires every correction be weighed, and that **where a correction
conflicts with the gates, the gates win.** Three of today's fixes came out of
these two catches and two of them touch gate behaviour, so they are recorded
here with their reasoning and their residual risk.

1. **`night_owner.py --close` vs NEVER-LIST RULE 5** ("never let two sessions
   write record/ at once — ACTIVE means stop, touch nothing"). **NO CONFLICT, and
   rule 5 is untouched.** ACTIVE still means stop. What changed is that the check
   now distinguishes a *finished* session from a *live* one, which is what it
   always claimed to do and never did. It cannot be used to silence a real
   collision: a crashed or still-running session never reaches its last act and
   still reports ACTIVE, and a session that closes and then keeps editing makes
   its own record/ touch newer than the marker, which fires the gate again.
   Break-tested 15 ways. **If you see ACTIVE, rule 5 applies in full — believe it.**
2. **The engine's new refusal STRENGTHENS the gates** and conflicts with nothing.
   It closes a contamination channel that the blind two-family protocol exists to
   prevent, and it aligns the `answer` path with `certify.py`, which already
   honoured those markers. Verified in both directions: a marked run refuses with
   exit 2, an unmarked run still passes through to its own honest failure.
3. **The `daily_check` filter makes a warning quieter, so it earns scrutiny.**
   RESIDUAL RISK, recorded honestly: **anyone can now silence a genuinely owed
   run by dropping a `DISCARDED.txt` into its folder.** Three things hold it
   honest — inert folders are *counted and displayed* (`3 stale pending runs
   (7 inert, marked discarded/superseded)`), never hidden; the markers are
   tracked in git, so silencing one is a visible, attributable commit; and the
   `answer` path now reads the same markers, so marking a folder *forfeits* the
   run rather than merely hiding it. **Do not write one of these markers to make
   a number go down.** Write it only when the run is genuinely dead, and say why
   in the file.

## 11c. THROUGHPUT: 2 SLOTS OF 123, AND WHAT THE REAL BOTTLENECK TURNED OUT TO BE — 18 Sep

**Derek, in full, because every clause is a separate instruction:**

> *"I've only closed 2 spots out of 123. One long day per two ancestors, this
> won't finish the project. Most of today went into fixing the machine, not the
> tree, the very problem the morning audit named. Justified once; it must not
> become the pattern. The machine must finish the project accurately. The system
> still doesn't compare what its two readers say - a person (meaning you) has
> to, every time. And the two-reader rule is only actually checked on 20 of 190
> readings on file. The German lane: 397 items ready, zero finished. Untouched
> for six days. Thomas Hunter's parents are no closer. This need fixed,
> permanently and immediately, so work can be done, friend."*

**THE TENSION HE NAMED, AND THE LINE THAT RESOLVES IT.** He objects to machine
work, and the two things he asks for ARE machine work. The rule adopted, and the
one to hold in future: **the only machine work that is justified is work that
takes a human off the critical path, and it must end in closures in the same
session.** Everything else waits. Comparing two transcripts by eye on every
single band was the throughput ceiling of the entire project; fixing it is not
the same class of activity as building another gate.

**WHAT WAS FIXED (done, tested, committed).** `tools/agree.py` — the machine now
compares the two readers per FIELD and per WORD, and it is wired into
`_finish_run`, so it happens at the moment every future transcript is filed.
See its docstring for the full reasoning. Non-negotiables built in: no fuzzy
matching (exact equality after normalization, so two surnames one letter apart
stay a conflict); ONE READER RESOLVING WHILE THE OTHER HEDGES IS ONE WITNESS,
NEVER AGREEMENT; both hedging is agreement that the ink is unreadable, which is
evidence for a NEGATIVE and never for a name; hedging prose sets `hedged` so a
gate can demand an eye. 20 selftest cases, every one built from a REAL ledger
pair or from the 17 Sep closure with the verdict reached by hand — synthetic
cases would only prove the code agrees with itself — and five exist purely to
stay DISAGREE.

**TWO DEFECTS FOUND IN THAT TOOL WHILE TESTING IT, ONE SERIOUS:**
* It counted a BANNED READER as an independent family. Unrecognised readers fell
  through to being their own family, so a target answered by one required reader
  plus `claude-sonnet` — removed on Derek's word 5 Sep, listed in
  `record/policy.json` under both `banned_readers` and
  `forbidden_readers_decisive` — was presented as corroborated. **A tool that
  silently re-admits a banned reader is worse than no tool, because its output
  looks like confirmation.** The required pair and banned list now come from the
  record, not from a constant in the tool.
* Word positions could INVENT a conflict: one family wrote an age as a bare
  figure, the other as `age 2[0?]`, so position 0 pitted the figure against the
  word "age" and the band came back DISAGREE — a conflict existing nowhere on
  the document. Word comparison can now only RECOVER agreement, never declare a
  conflict; conflicts are declared at FIELD level only.

**MEASURED PAYOFF:** 73 targets were already answered by BOTH required readers —
work already paid for. 13 outright AGREE, 51 PARTIAL, 9 DISAGREE, and **55 carry
at least one value both families resolved identically.** The whole-string check
called every one of them UNCOMPARED and they closed nothing.

### THE HARDER FINDING, WHICH CHANGES WHAT "THROUGHPUT" MEANS

**I checked whether those 55 were closures sitting on the floor. THEY ARE NOT,
and this must not be assumed again.** Traced three of the strongest (a 1908
Madison County birth certificate's mother's-maiden-name field reading "Hazel
Walker", a 1937 death certificate reading "Mary Miser", a 1910 census relation
reading "Son"): all are registered as readings, NO EVENT CITES ANY OF THEM, and
the slots they would fill — ahn 29, 57 — **are already occupied.** They
corroborate the existing chart. That is worth having and it is not a closure.

**THE ACTUAL WORK MAP, measured 18 Sep — put this in front of any plan:**
* Generations 0-5 (ahn 1-63) are **COMPLETELY FULL**. There is nothing to do there.
* All 147 empty slots are in generation 6 (39) and generation 7 (108).
* **Only 69 are REACHABLE** — an empty slot whose child is in the tree. They are
  the parents of just **35 known people**, and 34 of those 35 need BOTH parents,
  so the right document closes TWO slots at once. That pairing is the throughput
  pattern: hunt the record class that names both parents.
* 25 of the 35 already have a source that NAMES them — **but naming a person is
  not naming their parents.** Most of those are a CHILD's death certificate on
  which our person appears as the parent: excellent corroboration of what we
  already have, useless for going a generation deeper. To move the frontier you
  need that person's OWN death, marriage or birth record.

**SO THE BINDING CONSTRAINT ON THE FRONTIER IS CAPTURE, NOT COMPARISON.** The
comparator raises the ceiling on processing, which was genuinely capping the
project at two ancestors a day. It does not by itself produce closures where the
document is not yet held. Say this plainly to Derek rather than letting him find
it out after another long day.

**Thomas Hunter (ahn 64, parents = slots 128/129) has 22 sources**, including
1850 Jessamine census pages carrying several Hunter households. His is an
IDENTIFICATION problem — which household is his — not a missing-document
problem. That is why it is still open, and why it does not yield to throughput.

### Weighed against the standing order and the gates

1. **`agree.py` does NOT weaken never-list rule 7** ("narration closes nothing;
   slots close ONLY through queue_ledger with a validated id"). It prints
   evidence to stdout and writes nothing to `record/`. An AGREE from this tool
   **IS NOT A CLOSURE** and is not a certification; the reading still goes
   through the house gates and the slot still closes only through the ledger.
   Anyone tempted to treat a machine AGREE as sufficient should re-read this.
2. **It does not lower the two-reader bar.** The required pair comes from
   `record/policy.json:readers.required_readers_handwriting` and banned readers
   are dropped before counting. THE RECORD WINS over the tool, by construction —
   which is also why the banned-reader defect above was a policy violation and
   not merely a bug.
3. **It never resolves a disagreement.** DISAGREE prints both answers verbatim
   and claims nothing. Never averaged, never split, never closest-match. This
   matches `record/CONFIDENCE_POLICY.md` as written.
4. **Residual risk, recorded honestly:** the `CONTAINED` verdict (one reader
   wrote more, nothing they both wrote contradicts) and the `hedged` flag are
   both judgement calls encoded in code. CONTAINED can only ever DOWNGRADE a
   conflict and can never manufacture an AGREE, so it cannot put a name in the
   tree. `hedged` is the weaker one: it depends on a reader using recognisable
   hedging words. **Treat a hedged AGREE as needing an eye, always.**

## 12. WHAT AN ADVERSARIAL AUDIT FOUND IN TODAY'S OWN CHANGES — 17 Sep

Thirty-one agents attacked every rule and gate changed today. A second agent
tried to knock down each claim. Eight problems survived. All eight are fixed and
each fix was tested by deliberately breaking it again. The two ancestors added
today survived every attack on them.

**READ THESE THREE BEFORE YOU READ A DOCUMENT:**

**(1) SUPERSEDED 18 SEP — THE MACHINE NOW DOES THIS. See section 11c.**
> The paragraph below is kept verbatim because its evidence is still true and
> worth knowing (the engine really did report "David Sherry" and "Daniel Sherry"
> as agreeing). **But its INSTRUCTION is dead: do not go and compare two
> transcripts by hand because this line told you to.** `tools/agree.py` compares
> per field and per word and runs automatically when a transcript is filed. What
> survives unchanged: an AGREE from the tool is NOT a closure, a DISAGREE is
> recorded verbatim and claims nothing, and a `hedged` AGREE still needs an eye.
> A stale instruction in this file is how a fixed problem gets re-fixed, so it is
> marked rather than left to be obeyed.

**(1, historical) THE MACHINE DOES NOT CHECK WHETHER THE TWO READERS AGREE. YOU MUST.**
The engine used to count how many readers finished and never compare what they
said. Proven: one reader answering "David Sherry" and the other "Daniel Sherry"
were reported as agreeing. It now claims agreement ONLY when the two answers are
identical after normalising; otherwise it prints **UNCOMPARED** and both answers
side by side. UNCOMPARED is normal on a multi-field band, because each reader
adds its own notes - it does NOT mean they disagree. It means nothing has
compared the decisive field, so **read both answers field by field yourself,
every time, and write down which fields agreed.**

**(2) C067 IS OPEN AND IT IS THE QUESTION EVERYTHING ELSE RESTS ON** - is the
1917 woman really ahn 49? It briefly vanished from the open list because its
status was honestly worded as "NOT closed, because...", and the tools match the
word "closed" ANYWHERE in a status string. **Never put a settled-word (closed /
resolved / settled / explained) inside an OPEN status, even in a negation.** It
is reworded, and it now carries subject_ahn so it reaches her card.

**(3) DO NOT USE certify.py TO JUDGE AGREEMENT WITHOUT CHECKING IT.** It graded
two answers as agreeing when only their FIRST FOUR LETTERS matched - "David
Sherry" against "David Sherwood", "Knotts" against "Knott" - and that unlocked
registration. Now a partial match is UNCOMPARED and unlocks nothing. It has
never registered anything, so nothing in the record rests on it, but it is the
tool meant for the German conveyor.

**FOUR MORE, ALL FIXED:**
- A reading pointer only had to be non-empty, never to resolve. E0332 named a
  reading that did not exist - the only one of 332 events - so check Q never
  examined the project's most important document. The gate now follows the
  pointer, and E0332's four readings are registered as `E0332-*` so check Q
  actually evaluates them (it silently skips any reading id not matching
  `E<digits>`, which is why 170 of 190 readings are invisible to it - a separate
  debt).
- I cited this certificate for the undertaker's address while the same entry
  lists the undertaker as NOT READ. No gate can catch that class of error.
  Withdrawn.
- `record/rules.json` R26b and `record/CONFIDENCE_POLICY.md` still said the
  OPPOSITE of both of Derek's decisions, while this file says the record wins -
  so a session obeying the record could have reversed them. Both now carry an
  amendment beside their original text.
- Check T refused the publish because two disputes recorded no SEARCH. A dispute
  claims the evidence does not decide; it must survive a search first. Both
  searches are now written into the readings.

**A RIG DEFECT WORTH MORE THAN ANY OF THEM: `ocrcheck.py` WROTE EVERY IMAGE TO
ONE FIXED TEMP FILENAME.** publish.py OCRs ~290 sources in a loop, so any second
process running the same check overwrote that file mid-sweep, and the gate scored
one document against another's pixels. A page measuring 0.945 alone was reported
as 0.055 and blocked the publish. **A FLAKY GATE IS WORSE THAN A MISSING ONE: it
fails the wrong document, and the natural response is to go and "fix" a record
that was never broken.** One temp file per call now, break-tested with concurrent
threads. If a gate result ever looks absurd, suspect the gate before the record.

**STILL OWED on media/382, cheap:** read the physician's certification band
blind. Both reviewers noted its dated lines corroborate a death on 3 June 1917,
but that band was never read, and a review is not a reading, so no death date is
registered.
