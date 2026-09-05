# NEXT SESSION — read this, then the record. The record wins.

Written 4 Sep 2026, 11:40 PM (Cowork session, Claude); updated 5 Sep 2026, 02:10 AM
(Cowork session, Claude Fable 5.1). This file says HOW to work.
What is TRUE about the family lives only in record/. If anything here contradicts
record/, record/ is right and this file is stale — fix the file, not the record.

## 0. THE STANDING ORDER — Derek, 5 Sep 2026, 02:40: "complete the chart"

"I just want to say 'complete the chart', you do it, it's documented, accurate, with
the GEDCOM and the database and the front-facing sites. Period." That is the whole
instruction for every session from now on, attended or scheduled. Nothing below
outranks it except the gates (they are what make "accurate" true).

COMPLETE means, per empty ahn slot beside a chart person: FILLED from a captured,
registered document that names the relationship for that person — or CLOSED by a
logged negative search that names every unit opened (negatives.json, coverage
enumerated) — or BLOCKED with the blocker named (paper-only record, a login the
session cannot use). Nothing else counts. A slot is never filled from a member tree,
a compiled genealogy, or a plausible name.

THE QUEUE IS COMPUTED, NOT CHOSEN. `python tools\growth_queue.py` lists every empty
slot nearest generation first, with what the record already holds for the child, and
every chart person with no sourced event. session_start.py prints its head. Work it
from the top. Do not work RESUME.md's conflict targets unless a conflict blocks the
slot you are on. (Why: the conflict list is the only computed target this record
ever had, so every session was handed problems and never gaps — 117 empty slots sat
beside the chart unlisted while 4 Sep and 5 Sep were spent verifying one word.)

DEREK'S LINE PRIORITIES come first (record/priorities.json, his words, his order; the
queue marks them *): Thomas Hunter (128/129), then the Moore, Stephens and Birkinbine
lines. Generation order applies after them.

THROUGHPUT — Derek, 5 Sep 03:20: "one to three cards in 24 hours is WAY TOO LOW."
The design that answers it, and every session runs it this way:
  LANE A — Derek's Chrome (FamilySearch as DerekMHunter, Ancestry, newspapers.com,
    Find a Grave). ONE lane, the orchestrator only, serial. It does not read or
    transcribe there: it LOCATES and CAPTURES — search, open the image, screenshot at
    zoom, save, move to the next record. A capture is 3-5 minutes. Batch the lane:
    collect every record the top slots need before reading any of them.
  LANE B — free archives, no login: catalog.archives.gov, Chronicling America and
    Hoosier State Chronicles (newspapers, OCR), Internet Archive county histories
    (leads only), Matricula frames. Parallel research subagents, one per line, each
    returning URLs + downloaded evidence files + verbatim quotes with page numbers,
    never conclusions. They do not touch record/.
  LANE C — reading: blind controlled readers (rule 26) for anything handwritten, in
    parallel, one target id per question; typed certificates are read by the
    orchestrator at magnification with the OCR cross-check. Every reading is
    registered with its crop (rule 22).
  ONE WRITER — only the orchestrator edits record/ and only through the gates.
  VERIFIER — before each publish, a fresh subagent that did NOT do the research opens
    every newly registered image and checks each new quote against it, blind to the
    researcher's notes. A quote it cannot confirm is withdrawn before the publish.
  BATCHED PUBLISH — the publish cycle costs ~10 minutes; do not pay it per slot. Publish
    (READY, --deploy, --verify-live, commit, push) every 90 minutes and at close-out,
    and immediately after any slot is FILLED.
  HOURS — a night run goes 1:00 AM to 7:00 AM Eastern (six hours), not three, and
    stops early only when the priority lines are exhausted or the laptop is gone.
  TARGET — measured per run and reported: slots FILLED (people added or links
    confirmed), CLOSED (enumerated negatives), BLOCKED. A run that resolves fewer than
    five slots reports why, slot by slot, in the same shape.

THE LOOP, per slot:
  1. Name the determinate route BEFORE opening anything (rule 10b): what record,
     created by what body, names this child's parents? Both routes if two exist
     (rule 11). Write it down in the session notes.
  2. Open it. German side: Matricula frames via record/archives maps, read through
     tools/reading_engine.py (controls, blind, one vote per reader). American side:
     FamilySearch as DerekMHunter through Claude in Chrome (rule 13), NARA free,
     newspapers.com/Ancestry through Derek's Chrome logins; Indiana marriage records
     name both sets of parents.
  3. Capture the image, register it (media/ + sources.json), write the events with
     quotes, add the person, link the ahn. Illegible = recorded as illegible.
  4. `python publish.py` must say READY. Then `--deploy`, `--verify-live`, commit
     (ASCII message), push — batched as above; every FILLED slot is published the
     same session, after the verifier pass.
  5. Report the scorecard delta in RESUME's shape. Next slot.
  If a slot cannot be filled: log the negative (rule 19/25 coverage), mark it, move
  on. Never spend more than the first hour of a session on tooling; if a tool breaks,
  work around it and note it (rule 14).

DEREK'S ONLY INPUTS: laptop on, Claude Desktop open, out\runner2.cmd open, Chrome open
and logged into FamilySearch / Ancestry / newspapers.com. Everything else is the
session's job. He does not want to be asked; he wants the scorecard to move.

THE NIGHT SHIFT: a scheduled Cowork task "Hunter-Knotts: complete the chart (nightly)"
(id trig_014ETCVgmnvK6rhSv3ZZBEES) exists but is PAUSED until Derek can approve its
laptop binding (the approval never surfaced on 5 Sep). Until then the night shift runs
inside the 5 Sep Cowork session by a self-scheduled reminder at 1:00 AM Eastern, six
hours, the lanes above. An interactive session must not overlap it: before 1:00-7:30
AM ET work, check out\runner.log for a job in flight and stop.
Two sessions editing record/ at once is the one way to corrupt the record.

## 1. First action

1. `python tools\session_start.py` (on the laptop, via the runner) — last five commits,
   THE GROWTH QUEUE (priority lines first), THE ROUTES for its top slots
   (tools/routes.py: which record names the parents, who holds it, which lane),
   conflict counts, engine ledger, runner/token/remote state.
2. Read record/RESUME.md for the rules and the computed scorecard. Never retype either
   computed block.
3. Run the gate (see §3) and confirm READY.
4. Start the loop in §0 at the top of the growth queue. NIGHT 1 (5 Sep, §7) is DONE:
   slots 92/93 FILLED (David Birkinbine, Sarah Ann Carr), the Moore newspaper route
   CLOSED as a coverage gap (N040), Mattie's certificate registered (media/321). Do
   not redo those. NEXT SLOTS, routes already named in §7: (a) Stephens x Birkinbine
   marriage, Madison Co. 27 Jan 1896 (FamilySearch index entry 'Rebecca Berkenbide' in
   'Indiana, Marriages, 1811-2019' - check it for a page image) - may name Rebecca's
   parents on a primary record and documents 22 x 23;
   (b) the 1910 census page for Nathaniel + Margaret, Monroe Twp. (index MKPV-46G);
   (c) the 1860 census, Lafayette Twp., Madison Co. (index M4N6-J7G 'Nathn Burkenbun')
   for David Birkinbine's household and C052; (d) Thomas Hunter 128/129 per
   tools/routes.py. Tonight's E0060 reads (§6) are DONE; do not re-run them. The C035 open route (§6) is worked only when the
   queue reaches slots 660-663 / 1320-1327 (the Brünner-Bäumlein generations).
   The runner window survives a Claude Desktop restart but not a reboot; if a dropped
   job sits unrun for 30 s, ask Derek to double-click out\runner2.cmd.

## 2. The working setup (changed 4 Sep 2026)

- Orchestrator: Claude in Cowork (Claude Desktop, laptop linked). z.ai / ZCode is retired.
  Its handoff notes are archived as NEXT_SESSION_*.bak — history, not instructions.
- GitHub: private repo derekluxe-coder/hunter-knotts, branch main, remote `origin`.
  Fresh history from 4 Sep; the laptop's earlier history is the local branch
  main-history-local and record/archives/git_history_before_github_2026-09-04.txt.
  Never push main-history-local (it contains two files that held a login token
  and third-party names; those were removed from the tree before the first push).
- Netlify: publish.py --deploy uses netlify.py with NETLIFY_AUTH_TOKEN. On the laptop
  the token is in the Windows environment AND in secrets.env (gitignored). Never
  print it, never commit it.
- Running native commands on the laptop from Cowork: Claude cannot type into
  Windows terminals. It drops `.cmd` jobs into out\jobs\; Derek's open window
  `out\runner2.cmd` runs them in name order and writes out\jobs\<name>.log.
  Jobs must start with `set PYTHONUTF8=1` (build.py writes non-cp1252 text).
  COMMIT MESSAGES IN JOBS MUST BE ASCII: cmd.exe re-encodes non-ASCII before git sees
  it — commit 1be4b69 (5 Sep) carries a mangled em-dash in its subject for that reason.
  Only the runner touches git; a git command over the remote link left a stale
  .git/index.lock on 4 Sep and broke a job.
- Reading images: Cowork opens scans at ~2000 px and any crop at any zoom. The
  Claude Code CLI reader (tools/reading_engine.py, `claude -p`) still works from the
  runner, but it downsizes big images and cannot crop; feed it crops under ~1500 px.
  Rule 26 stands: blind folder, controls first, one vote per reader, VOID on a
  failed control. A reading that did not pass through that is not a reading.
- Controlled reads with Cowork readers (added 4 Sep): `reading_engine.py ask ...
  --reader cowork-fable|cowork-opus|cowork-sonnet` builds the blind folder and prints
  PENDING. Give a fresh subagent ONLY prompt.txt and the .jpg files (never the
  _key.json), save its full reply as <run>/transcript.txt, then
  `reading_engine.py answer --run <run_id>` — same control check, same one-vote rule,
  same ledger. The orchestrator that built the run knows the control answers and must
  not read the target itself. `--script` names the hand (default German Kurrent);
  a question that repeats a control word or pre-states the answer is refused (26a).
  As of 5 Sep the ledger holds 192 targets with a passing reader and 3 with two (the
  three E0060 targets below). Use one target id per question.
  TWO ENGINE FLAWS, KNOWN AND NOT FIXED (rule 14 — noted, worked around, reported):
  (i) the "suggested tier" line counts PASSING votes, not AGREEING ones: a reader
  answering 'unresolvable', or contradicting the other reader, still makes "tier B".
  Read the answers in `reading_engine.py log`; never quote the tier line as a verdict.
  (ii) a control taken from a LOCAL image (`image=...;region=...`) is built at native
  size — a 107-px word nobody can read. Pre-scale same-hand exemplars by hand (6x,
  LANCZOS) and pass the file with no region; scratch/e0060_r2/ask_e0060_r2.py shows how.
- LANE A CAPTURE, THE STANDING METHOD (proved 5 Sep on media/322): Ancestry images
  are fetched at native resolution as tiles through the research browser
  (tools/browser_worker.py on CDP port 9333, profile tools/browser-profile; Derek
  logs in there himself) with scratch/anc_capture.py run by
  tools\venv\Scripts\python.exe through the runner: 48 tiles -> 3959x2919 in 17 s.
  The Chrome-extension screenshot-and-stitch route gives 1568 px and its pencil
  fields are unreadable (three blind readers failed the 'Farmer' control on it);
  use it only for FamilySearch, whose viewer has no tile API in that script yet.
  FamilySearch viewer: it will not pan to the top margin; rotate the sheet 180
  degrees (Shift+R twice), pan with Shift+arrows, screenshot, rotate the file back
  (media/327 was made that way). Blind-folder images for the cloud readers must be
  cropped from the full-resolution file, not from the stitch.
- device_commit_files DELIVERED A STALE COPY once tonight (a script edited twice in
  the cloud arrived as its first edit). After committing any script, md5sum it on
  the laptop against the cloud copy before dropping the job that runs it.
- publish.py's broken-image check reads every 'media/NNN' token on the rendered page
  up to the next space, so prose like '(read on media/327)' fails the gate. In
  captions, notes and basis text write 'image 327'; keep 'media/...' for ids only.
- reading_engine.py parse_final (5 Sep, reported): the TARGET field is now taken up
  to '| CONFIDENCE:' so a pipe-delimited census row is recorded whole; before, the
  ledger kept only the text before the first pipe.
- Cowork's Linux-VM shell (the "device" shell) mounts the repo read/write. Use it for
  reading the record, PIL crops, column/row ink profiles to place crop boxes, and for
  staging blind-folder images up to the cloud readers. Do NOT run git or the pipeline
  from it (index.lock, 4 Sep) — those go through the runner. It cannot delete files on
  the mount (only move them); temp files go in out\_tmp (gitignored). Blind readers are
  fresh subagents (model fable / opus) given ONLY prompt.txt + the .jpg files, copied to
  a neutral folder; their replies are saved verbatim as <run>/transcript.txt and
  ingested with `reading_engine.py answer --run <id>` through the runner.

## 3. Publish

Gate only: `python publish.py`. Deploy: `python publish.py --deploy`, then
`python publish.py --verify-live`. Then `git add -A`, commit, `git push origin main`.
As of 4 Sep the regenerated RESUME.md is copied into both trees before the manifest,
so deploy-then-verify passes without a gate-only run first.

## 4. What changed on 4 Sep evening (all live, committed, pushed)

- E0208 (death of "Agnes Heinlein", filed 2 Sep on ahn 331) WITHDRAWN and detached:
  ahn 331 is Anna Bäulein (E0098; C035 RESOLVED 31 Aug). Both sites had published
  her dead by June 1777 while E0070 has her alive in 1780.
- integrity.py checks K (event names someone other than the person at its ahn),
  M (active after death), T (RESUME queues a settled conflict).
- publish.py computes the RESUME targets from conflicts.json; generate.py renders
  a date range as "between A and B".

## 5. Engineering debts

Closed 4 Sep late: tworead.py now says the truth (nothing read twice through it;
reports the engine ledger instead); no_guess_audit fails when a coverage ledger
exists without logs; build_ledger's grandfather set is frozen; integrity check A
is no longer silenced for people with settled conflicts (once-in-a-life events
only, ranges containing a point agree, a conflict naming the events counts as
logged); check E covers CLOSED/SETTLED/EXPLAINED.

Still open (in order):
1. Duplicate persons ("Joannes Brünner, shepherd" twice), 27 persons without ids,
   idmap by_ahn entries pointing at ids absent from persons.json.
2. idmap: P0187 was minted from the withdrawn E0208 on 4 Sep and then unlinked;
   the id is burned, not reused.
3. Readings in record/readings.json that are transcriptions rather than image
   reads (E0228/E0230 NARA text, E0231 FTDNA JSON) — mark them as such.
4. Living people's names and an FTDNA kit number appear in sources.json and on
   the public sites — Derek to decide what stays public.
5. reading_engine.py tier line (see §2): count agreeing answers, exclude
   'unresolvable', or delete the line.
6. reading_engine.py local-image controls get no --scale (see §2).
7. sources.json, media/216: the transcription names the godmother twice and
   differently ("levante Anna Endressin" / "Levante Anna [Bäumleinin]"); the 5 Sep
   whole-entry readers gave "Endressin" (fable) and unresolvable (opus). Needs its
   own controlled read before either form is kept.
8. publish.py does not rebuild record/verification_ledger.json; run
   `python tools\build_ledger.py` before a publish that added readings, or the
   scorecard's "readings recorded" count is stale (it said 49 with 51 on disk).
9. Four abandoned PENDING folders from the first round-2 attempt (native-size
   controls, never shown to a reader) sit in out\_tmp\abandoned_r2 — outside the
   engine dir and outside git; they never entered the ledger. Night 1 added one
   more of the same kind (m322-mother-name cowork-opus, round 1) in
   out\_tmp\abandoned_night1.
10. anc_capture.py has no FamilySearch equivalent; FamilySearch pages are still
    screenshot captures (media/323 is 434 px wide - its header needed media/327).
11. E0260 (Nathaniel's occupation 'Farmer') and E0266 (maiden name 'Carr') are
    PROBABLE on the orchestrator's read; a blind reader at full resolution has not
    resolved either word. The verifier read '[F/L]armer' and '[S/L]ara[h] [C/L/G]..'.
12. The 1850 age '2' for Nathaniel is three weeks inconsistent with 22 Jun 1848 if
    reckoned by the census day (noted on E0256, not a conflict).

## 6. The C035 reading question — RUN 5 Sep 2026, result recorded

E0060's "Agnes nata Heinlein" went through six controlled reads (rule 26) on 5 Sep:
two whole-entry reads at 3x and four word-level reads at 6x with the entry's own
"Anna" and "Kaspari" as same-hand controls. All six passed their controls. Given
name: fable 'Agnes' (6x) and opus 'Agnet[?]æ[?]' (3x) against fable 'Anna' (3x, page
scale) and opus 'unresolvable' (6x) — DISPUTED, leaning Agn-. Surname: -einlein-
from three of four readers, H the initial from every reader who named one; nobody
read Bäulein. So the 1777 entry was not misread: the register itself disagrees with
E0070, E0096 and the 1801 marriage. Recorded under C035 (update_5sep), on E0060
(note), and as readings E0060-mother-given / E0060-mother-surname. The chart did not
change (ahn 331 stays Anna Bäulein on three records; E0060 stays on ahn 165 on the
index argument). Transcripts: scratch/vision_test/engine/e0060-*/transcript.txt.

Open route (rule 11, not worked): (a) an 'Agnes' written by this clerk on a nearby
folio as a same-hand exemplar for one more word-level read; (b) the Humprechtshausen
family book (03168) surname index under HEINLEIN — a Heinlein household with a
daughter Agnes married to a Brünner would make this a two-Kaspars question; none
would leave clerk error as the only reading standing. Both are Matricula work the
existing frame maps can reach.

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
