# NEXT SESSION — read this, then the record. The record wins.

Written 4 Sep 2026, 11:40 PM (Cowork session, Claude). This file says HOW to work.
What is TRUE about the family lives only in record/. If anything here contradicts
record/, record/ is right and this file is stale — fix the file, not the record.

## 1. First action

1. `python tools\session_start.py` (on the laptop, via the runner) — last five commits,
   computed targets, conflict counts, engine ledger, runner/token/remote state.
2. Read record/RESUME.md: the scorecard and the "Next three targets" are COMPUTED by
   publish.py from the record (since 4 Sep). Never retype either block.
3. Open record/conflicts.json for the targets' full text before touching anything.
4. Run the gate (see §3) and confirm READY before researching.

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
  As of 4 Sep the ledger holds 189 targets with ONE passing reader and ZERO with two:
  scan-tier and decisive reads were filed under different target ids, so the engine
  has never recorded an agreement. Use one target id per question from now on.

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

## 6. The open research question this correction exposed

C035 was resolved on the 1776 marriage (E0096: Kaspar Brüner, "honestus Adolescens",
married Anna Bäulein). The 1777 baptism of Anna Dorothea (E0060) names the mother
as "Agnes nata Heinlein" AS READ, and that reading has never been through a
controlled read at magnification. An uncontrolled look on 4 Sep saw the given name
begin "Ag-" (worth nothing until controlled). Either the clerk erred, or the
resolution is wrong. Run it properly: blind folder, Georgi/B controls, two readers,
one vote each, and record the result under C035 whichever way it falls.
