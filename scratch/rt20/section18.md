
## 18. EVENING SESSION - 9 SEP 2026, 20:17-23:5x ET (Claude Code CLI on the laptop, Opus 5; Derek: "complete the chart")

FIRST SESSION RUN FROM THE CLAUDE CODE CLI RATHER THAN COWORK. It matters and it changes the setup
notes in section 2: there is NO runner and no out\jobs round trip. Python, git and the research
browser are driven directly from bash on the laptop, which is far faster (a job that took a runner
round trip now takes a second). Three things to know:
  - `python tools\session_start.py` CRASHES on cp1252 unless PYTHONUTF8=1 is set. Prefix every
    python invocation with it: `PYTHONUTF8=1 python ...`.
  - tools/browser_worker.py needs the websocket module, which the SYSTEM python does not have.
    Drive the browser with `tools\venv\Scripts\python.exe`, as anc_capture always did.
  - The pre-tool guard rejects bash heredocs whose body contains a token like a bare word followed
    by a colon - it reads it as a PowerShell drive path. Write scripts and long text with the Write
    tool, not `cat > file` with a heredoc.

BASE PROVEN FIRST: night_owner QUIET; publish.py READY; tree clean at ccad10e (3 commits unpushed,
now pushed). Research browser up and still logged into Ancestry on the Jessamine film.

SCORECARD BEFORE -> AFTER: people 161 -> 161 | events 315 -> 315 | documents 246 -> 250 |
conflicts 61 -> 62 | negatives 44 -> 45 | readings 153 -> 160 | chart persons 122 (unchanged) |
empty parent slots 123 (unchanged) | undocumented chart persons 30 (unchanged).
SLOTS FILLED: 0. SLOT 128 CLOSED ON ONE MORE ROUTE (N046, STRONG). BLOCKED: 1 (RT0021, below).
Commits 83f4a4f and 7c1a7db, both deployed and live-verified on both sites.

### RT0020 - THE STANDING DIG, WORKED TO ITS KILL CONDITION
The banked RT0020 captures (frames 330, 331, 492, 493, taken 8 Sep 15:23-15:26 ET under a route
written 15:18:59, so check P is satisfied) turned out to hold the whole of the estate of NATHAN
HUNTER decd of Jessamine County - the third and last Hunter estate the General Index cites, and
THE ONLY ONE OF THE THREE WHOSE SETTLEMENT ACTUALLY DISTRIBUTES THE PERSONALTY AMONG NAMED HEIRS.
  372 = Will Book H 575, the first settlement, made with MASTIN HUNTER admr. Heading dated
        January 13 1853 on its face (a clerical slip for 1854 - see C062). Total debits $615.68.
  373 = H 576, its close ($274.83 credits, $340.85 left in the administrator's hands) and the
        clerk's certificate, March Court 1854.
  374 = I 237, the FINAL settlement of 27 September 1855 and THE DISTRIBUTION.
  375 = I 238, its close ($2.80 balance) and the November Court 1855 certificate.
  ** THE DISTRIBUTEES, all four blind readers agreeing on the names, the order and the vouchers:
     R C FAIN, WM GIBNEY, JOHN BURDINE, ATHA HUNTER, MASTIN FAIN, R C FAIN, WM HUNTER, JOHN
     BURDINE, MASTIN FAIN, JOHN COBB, WM GIBNEY. NO THOMAS HUNTER. **
  Negative N046, computed, STRONG, 7/7 units. What it does NOT do, written on the negative: a child
  advanced in the parent's lifetime or dead before 1855 leaving no claimant would not appear, and
  the page never states a relationship - it names who received money, not why. Nothing to the chart.
  NEW JESSAMINE HUNTERS, none on the chart: Nathan Hunter (d. by Jan 1853); MASTIN HUNTER his
  administrator; ATHA HUNTER, who took $113.00 against everyone else's $3-$40 and is also charged
  with interest jointly with MILDRED and with EMILY in the 1853 debits; WM HUNTER; RICHD HUNTER.
  The size of Atha Hunter's share is the single most informative fact on these pages and is the
  first reopen condition on N046: a share that large usually marks a widow's or an eldest son's
  portion, and fixing who Atha was would fix the shape of the family.

### THE READS - 28 RUNS IN TWO ROUNDS, 84 CONTROLS, 84 PASSED, 0 VOID
7 targets x cowork-opus + cowork-fable x two rounds. Controls were three isolated single words
("Debits", "Credits", "Kentucky") cut BY HAND and proved by eye to hold one complete word with
white margin, then run with --pad 0, because the engine's default 35%-of-short-side growth drags
the neighbouring line into a crop that is already correctly padded. That is the other half of debt
19: the engine pads too little for a tight box and too much for a good one.
ROUND 1 WAS CUT FROM EYEBALLED COORDINATES AND CLIPPED THE RIGHT-HAND END OF EVERY LINE. Six
readers reported it independently and unprompted, and the two facts the route turns on - the year's
final digit and the administrator's surname - fell outside the crop. Round 2 re-cut every region
from a measured column ink profile of the page half (scratch/rt20/extent.py, rows.py, band.py -
keep these, they are general). LESSON, worth hard-coding: place crop boxes from an ink profile in
NATIVE coordinates. An overview image displayed at 2000 px is shown to you at a further scale
factor, and eyeballing y on the displayed image put every box about 16% out.

### THE VERIFIER PASS - IT CAUGHT ITS DECOY AND FOUR OF MY ERRORS, AND ONE I HAD MISSED
review_pack.py only takes --events, and this session registered no events, so check O required no
package. A verifier was run anyway, by hand: a fresh opus subagent given ONLY the four page images
and 19 claims with one planted error (the H 576 certificate said "March Court 1864"). It caught the
decoy, and:
  - "Rich[d] Hunter" is a RECEIPT line of $1.00 in the "Recd of" ditto chain, NOT one of the persons
    interest was charged against. My write-up had him among the note-debtors. Withdrawn.
  - The H 576 block is NOT arithmetically self-consistent as I claimed: 615.68 - 274.83 = 340.85
    holds, but the credits subtotal 261.84 plus commission 13.09 is 274.93, not the 274.83 written.
    A ten-cent clerk's slip, recorded not corrected.
  - "No heir and no distribution is NAMED on this page" overstated H 576: six persons ARE credited
    as paid there, among them MASTIN FAIN and MARIA FAIN, who reappear among the 1855 distributees.
  - THE NAME IS DECIDABLE AND I HAD SAID IT WAS NOT. Eight blind readers split 4-4 on
    Mastin/Martin, and the `exhausted` block I wrote asserted "this hand does not distinguish its
    medial r from its medial s in this name". WITHDRAWN. The verifier found two exemplars ON THE
    SAME PAGE - "Gabriel Masters" at credit 9 (identical Ma-s-t cluster) and "Larken Fain" at
    credit 26 (this clerk's r is a SHORT x-height shouldered letter, where the disputed letter is a
    full-height looped ascender). MASTIN adopted in the record's prose; text_read and engine_answers
    keep the readers' bracket. THIS IS THE 7 SEP "son" LESSON REPEATING: readers with no exemplar
    exclude their own model of a letter, not the letter. Hunt the exemplar BEFORE calling a dispute.
  - NOT SPOTTED BY ME AT ALL: the heading's 1853 is a clerical year-slip for 1854, on three facts on
    these very pages. C062 opened and immediately EXPLAINED.

### TOOL FIX, proven by the failure itself (tools/reading_engine.py)
cmd_answer removed pending.json BEFORE the ledger append, so any exception inside _finish_run left
the run with no pending marker AND no runs.json entry - and `answer` then refused to retry it,
because it "is not a pending external run". TWELVE RT0020 READS WERE DESTROYED THAT WAY and were
recovered only because the transcripts had been written to disk first. The marker now goes only
after the run is safely on the ledger. A second trap in the same area, worth knowing: runs.txt
written by python text mode carries CRLF, so `for r in $(cat runs.txt)` passes paths with a
trailing carriage return and every answer is REFUSED with a message that looks like the run does
not exist. Pipe through `tr -d`.

### RT0021 - ELMER KILGORE'S DEATH CERTIFICATE: FOUND IN THE INDEX, BLOCKED ON THE IMAGE
Route RT0021 written 20:42:47 ET before anything was opened. Ancestry 60716 returns exactly one
match and it is his:
  ** ELMER LA FAYETTE KILGORE, b. abt 1883, d. 26 MAY 1937, ALEXANDRIA, MADISON CO., INDIANA;
     index relatives GILBERT, MARY, LAURA. **
The middle name LA FAYETTE is the thread section 12 flagged as a lead: a Lafayette Kilgore married
Emma Nash in Tipton County in 1900 and was farming out of Alexandria by 1916. Elmer carrying that
name is the first evidence connecting the Alexandria Kilgores to it.
BLOCKED, and the blocker is named: Ancestry's search-results table is rendered inside a web
component with no reachable row link - no href, no tbody, and a synthetic click lands on the column
header. The record page could not be opened from the DOM this session. THE FIX FOR NEXT SESSION IS
ONE OF: (a) drive a real mouse click through CDP Input.dispatchMouseEvent at the row's bounding box
rather than element.click(); (b) get the record id from the Ancestry search JSON via an in-page
fetch (browser_worker.evaluate_await already exists for exactly this, it is how anc_capture gets
its tiles); or (c) Derek clicks the record once in his own Chrome and the URL is read off the tab.
Once the record page is open the capture is the ordinary tile route.
WHAT IT WOULD SETTLE: the certificate names Elmer's father and mother. Slots 56/57 are today filled
from family prose with an 1889 Tipton marriage that cannot have produced a son born 1882-83, and
sections 12 and 14 have been waiting on Derek to decide whether E0130/E0155 stay CONFIRMED. If
"Gilbert" and "Mary" are his parents rather than Charles Kilgore and Mary J. Leer, that decision is
made by evidence instead. THIS IS THE HIGHEST-VALUE SINGLE RECORD IN THE QUEUE.

### NOT ATTEMPTED, and it should be said plainly
The round-robin reached only its first two lines. Slots 84/85 (James W. Moore), 90/91 (Felinda
Johnson) and 184/185 (David Birkinbine) were NOT worked at all, and slot 96/97 (Joseph Knotts) was
not either - the session spent its length on the standing dig, on recovering twelve destroyed reads,
and on a second full round of reads made necessary by my own clipped crops. Five slots resolved was
the target; one route closed is what happened.

### ROUTES FOR THE NEXT RUN, in order
1. RT0021 - Elmer La Fayette Kilgore's 1937 Madison Co. death certificate. The index entry is
   found; only the image is blocked, and three concrete ways past the block are named above.
2. The I 237 debit line "To balance on settlement January 13th 18__" read blind by two strong
   readers - one cheap crop that turns C062's resolution from a verifier's magnified look into a
   registered reading.
3. ATHA HUNTER, who took $113.00 of Nathan Hunter's estate: a Jessamine census entry, a marriage
   bond, or their own estate. The first reopen condition on N046 and the way into that family.
4. Slots 96/97 (Joseph Knott(s), b. ~1841) - his own Indiana death record names both parents and
   fills two slots at once. Untouched since the queue was written.
5. Slots 184/185 (David Birkinbine, b. ~1823 Ohio) - his own death or marriage record. Birkinbine
   is rare enough that an Ohio household is findable.
6. Slots 84/85 (James W. Moore) via Henry O. Moore's 1907 certificate (the Fairview lot owner).
7. Still owed from earlier sessions and still not done: the opus re-asks (sh1848-will-son,
   sh1848-will-date, bc1908-mother-bplace), the kn1900 re-ask, and Carolyn's day and place of death.

### A NIGHTLY TASK NOW EXISTS IN CLAUDE CODE, AND IT IS NOT THE CLOUD ONE
Derek asked mid-session for the paused cloud task "Hunter-Knotts: complete the chart (nightly)"
(trig_014ETCVgmnvK6rhSv3ZZBEES) to be re-enabled with its laptop-binding approval card surfaced.
THAT COULD NOT BE DONE FROM HERE and was said so at the time: that trigger belongs to the Claude
Desktop / Cowork cloud task system, and the Claude Code CLI has no tool that can read, unpause or
bind it - the approval card is emitted by that system to Desktop, not by anything in this session.
What was set up instead is a DURABLE LOCAL schedule in Claude Code (job 48fc75ea, 01:03 daily,
.claude/scheduled_tasks.json) whose prompt runs night_owner first and stands down if ACTIVE. THE
DIFFERENCE MATTERS: it fires only while a Claude Code REPL is open and idle on the laptop, and it
auto-expires after 7 days. It is not a cloud task and will not run on its own if the CLI is closed.
Re-enabling the real one is still Derek's to do in Claude Desktop.
ONE NIGHT OWNER still holds: before scheduling another, list triggers; this local job is now one.
