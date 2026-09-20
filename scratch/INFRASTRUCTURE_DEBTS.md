# Infrastructure debts — opened by the reliability build session

Escape valve per the reliability prompt: anything this build could not fix gets
logged here, never silently skipped. Item numbering continues from engineering
debts 1-19 (NEXT_SESSION.md archive section 5) and 20-24 (scratch/n11/debts.txt).

## 25. OPEN — report open-questions never run (§9 of the engineering report)
Seven checks were ordered by the third-party report and never executed by any
session: legacy endpoint availability probe, HTR modelId comparison, credit
"reset" date confirmation, scheduled-task 48fc75ea expiry, Max tier, hooks in
-p mode, job state enum. The build session answers what it can below; the
rest need the record session or Derek.

## 26. OPEN — stale .claude/scheduled_tasks.lock
held by session 20cc490b (pid 12368) since the task was created; nothing
verifies the pid is alive before trusting the lock. Fix belongs to a Claude
Code session (ZCode does not own that scheduler).

## 27. OPEN — pre-commit not installed into .git/hooks
stop-gate.py runs pre-commit manually via `python -m pre_commit`, but a human
`git commit` in a terminal bypasses every hook (samples only). Record session
should run `.claude/venv/Scripts/python.exe -m pre_commit install --hook-type pre-commit --hook-type commit-msg`.

## 28. OPEN — engineering debts 20-24 (carried, still unfixed)
review_pack ships empty readings array; blind review media filenames leak;
reading_engine --script line can pre-announce control words; descriptive
run-folder names leak target ids; rule 26a substring check too naive
("question" contains "est"). All record-lane code — reserved for Opus.

## 29. OPEN — two unreferenced media in snap/main/media
`306_Ancestry61372_browse_county_list_no_Jessamine.jpg`,
`307_FS_search_FrankStephens_Indiana_California_deaths.jpg` are captured but
referenced by no source. Either register or move to scratch by a record
session.

## 30. REFRAMED (14 Sep, after Derek's pushback) — 03168_01_0009L and 03168_01_0013L
Transkribus returns terminal-empty on both (tried twice each, HANDOFF 6p
item 3). That kills ONE machine path (the paid server transcription), not
all of them: the reading-engine path — page cut into bands, controls,
blind-reader pairs — has never been attempted on these two frames.
The old framing ("needs human eyes", "flagged to Derek directly") is
RETIRED. In this project every "eye pass" is the record session's own
vision check; Derek's eyes are not part of any pipeline and must never be
an action item. NEXT: staging cuts bands from both frames (0013L's content
is already covered by the Sep-2 full-frame read, so 0009L is the real
target); the record session runs them through the standard procedure. If
the blind readers also fail, the status is BLOCKED with the blocker named —
never "Derek must read 1700s German script."

## 31. OPEN — pre-Sep-10 transcript batches unaudited
03161_01 index reads, 03158/03159_01/03/03160_08/09/10 parish reads, folios
220/228, 08_0027/0028: on disk since ~Sep 2, referenced nowhere in record/,
never triaged. The certification order in prep_de/HANDOFF.md covers the
thread-critical ones (216/225); the rest need a deliberate keep/drop decision
by the record session.

## 32. RESOLVED THIS SESSION — 157 uncommitted files
banked in five explicit-path commits (matricula, titan transcripts, crops+
manifest, prep_de handoff, read log) and pushed. record/verification_ledger.json
intentionally left for the record session to regenerate via build_ledger.py.

## 33. RESOLVED THIS SESSION — report infrastructure all missing
work ledger, queue ledger, atomic writer, checkpoint hook, guard v5 rules,
commit-msg hook, preflight, night task HK-Night, dashboard, tk broker,
progress gate v2, reader isolation, worktree lanes: built per the approved
plan. Break-test results in the session report appended to NEXT_SESSION.md.

## 34. FIXED IN THE LAUNCHER, NOT YET PROVEN — the night shift could not run
##     a single tool (12 Sep 2026, 01:03 run, session 2a2a9ef1)

WHAT HAPPENED. HK-Night fired on time, the routing preflight passed
(anthropic-direct), night_owner said QUIET, and the bounded session started
normally. Then every single Bash call came back "This command requires
approval" and was auto-rejected. python tools\status_dashboard.py,
tools\night_owner.py, tools\growth_queue.py - all denied. Zero record work was
possible: the queue could not be read, no route could be logged, no reading
could be registered. The run's own stream-json log records the denials
(tool_result_meta non_execution_kind "user-rejected").

CAUSE. night_run.bat launched `claude -p ... --permission-mode acceptEdits`
and .claude\settings.json carried hooks but NO "permissions" block. acceptEdits
auto-approves file edits ONLY; every other tool call falls through to a prompt,
and in a headless -p run there is no one to answer it, so it is denied. The
allowlist that made attended sessions work was never part of the project
settings - it lived in whatever interactive approvals Derek had clicked. The
night shift therefore inherited an empty allowlist and could only read files.
This is why the run looks healthy in every process check and produced nothing.

WHY IT WENT UNNOTICED. Nothing in the stack tests tool EXECUTION. preflight
checks routing, night_owner checks ownership, the progress gate checks that
record/ changes are backed by ledger movements - a session that changes
nothing at all passes it silently (correctly: it is scoped to record sessions).
armed-check warns about stalls and unpushed commits, not about denials.

FIX (in tools\night_run.bat, this session):
  1. HKTOOLS - an explicit --allowed-tools allowlist passed to both claude
     invocations: the project's own python tools, publish.py, the venv python,
     and read-only git. acceptEdits is KEPT, so pre-tool-guard v5 still screens
     every call; nothing destructive is pre-approved.
  2. A PERMISSION PROBE before the 200-turn shift: a 4-turn `claude -p` that
     must return night_owner's own verdict. The check is POSITIVE (findstr for
     QUIET/ACTIVE), because absence of "requires approval" would also be true
     of an unknown CLI flag or a crashed launch. On failure the main run is
     skipped, the probe log is copied into the night log, and a line is
     appended to scratch\night\BLOCKERS.txt.
  3. A post-run grep of the night log for "requires approval", so a PARTIAL
     denial (allowlist too narrow) is reported instead of looking like a quiet
     night.
  4. The WIP banker now also stages tools\night_run.bat, NEXT_SESSION.md and
     this file. A session that can only repair the harness still has to land
     the repair; the old path list would have left it uncommitted.

NOT PROVEN YET, AND WHY. A session's permission set is fixed when it launches,
so this run cannot test its own fix - and .claude\settings.json cannot be
self-edited (Claude Code refuses to write its own settings file without
interactive approval, which is correct). The probe at step 2 IS the deliberate
trigger: the next HK-Night run either prints "permission probe OK - tools
execute headless" or writes BLOCKERS.txt. Check that line first tomorrow.

IF THE PROBE STILL FAILS, the remaining options are Derek's call, not a
silent substitution:
  (a) add the same allowlist as a "permissions" block in .claude\settings.json
      (one interactive approval, then every session inherits it);
  (b) run the shift with --dangerously-skip-permissions (removes the prompt
      entirely; also removes the permission layer - the hooks would be the
      only guard left);
  (c) keep the night shift attended.
(a) is the recommendation.

ALSO FOUND, SEPARATE: `powercfg /requestsoverride` in night_run.bat needs an
elevated prompt. Unelevated it prints "This command requires administrator
privileges" and does nothing - it has been failing every night, harmlessly
(the Task Scheduler trigger is WakeToRun, which does the waking). Left in
place, commented, in case the task is ever set to run elevated.

ALSO FOUND, SEPARATE: the job runner (out\runner2.cmd) is NOT running - the
last job it executed was job_210 on 8 Sep. A probe job dropped this session
sat untouched and was removed again. Any procedure step that routes native
commands through out\jobs\ is dead until Derek reopens that window.

## 35. OPEN (12 Sep, remediation v2) — headless permissions decision (Derek's)
Root fix for debt #34: paste scratch/night/settings_permissions_block.json
into .claude/settings.json (one interactive approval). The allowlist+probe
in night_run.bat may suffice without it — tonight's fire is the live test.
Options (a) permissions block (recommended) / (b) --dangerously-skip-permissions
/ (c) attended nights only. NOT decided silently.
REMINDER RENEWED 14 Sep (infra session): still not pasted — .claude/settings.json
still has no "permissions" block. This remains the ONE interactive approval
only Derek can give.

## 36. DIAGNOSED + FIXED (14 Sep infra session) — the 13 Sep silent probe death
The 13 Sep 01:03 run was NOT (as first read) a merely-failed probe: the night
bat DIED at the claude call. Sequence proven from the logs: preflight OK,
night_owner QUIET, probe's claude -p hit the weekly-limit quota, wrote its
one-line message to probe_Sun, and the batch's console went down WITH the
child — so "PERMISSION PROBE FAILED", the BLOCKERS.txt write, and even the
unconditional "night_run end" never executed. No cmd/claude process from
01:03 survived to hang; the log just stops after night_owner.
FIX (tested, committed): tools/night_probe.ps1 — the probe now runs in an
ISOLATED hidden process with a 300 s hard timeout; night_run.bat line ~84
calls it and echoes launch + rc breadcrumbs around it. Three paths verified
with stub claude commands: normal exit (verdict captured, rc echoed), quota-
style nonzero exit (parent survives; replay of the failure block writes
"PERMISSION PROBE FAILED" to the night log AND creates BLOCKERS.txt — the
exact lines missing on 13 Sep), and hang (killed at timeout, rc=124, sidecar
note in <probe>.timeout; a probe log with no QUIET/ACTIVE reads as failure).
Tonight's 01:03 fire (quota has reset) is the first live exercise.

## 36a. NOTED (14 Sep) — three stale pending engine runs (pre-existing)
Folders with pending.json older than 4h, not DISCARDED, flagged by
daily_check every day:
  kn1900-rel-line70__cowork-fable__20260906_050653  (184h)
  sh1848-will-relword__cowork-opus__20260907_221912 (143h)
  sh1848-will-relword__cowork-fable__20260907_221913 (143h)
These are the record lane's reads (transcripts owed or runs to discard);
NOT infra's to answer. The superseded r0482_20260913_213546 now carries a
DISCARDED.txt (bookkeeping twin of its SUPERSEDED.txt) so it stops counting.

## 37. RESOLVED (12 Sep, remediation v2) — the v2-build audit gaps
Constraint pinning live (CLAUDE.md + PIN + compact re-injection, 5/5);
BLOCK_CAP=24; gate v2.1 strict stop + BREAK_GLASS 12h TTL; queue-ledger hash
chain + --since recycling guard; checkpoint Bash-scan banking (proven live:
banked 8 files on first fire); night_owner record-mtime signal (false-QUIET
fixed); atomic scorecard + token writes; commit-msg year-check absolute;
subagent lineage log; post-session audit; set_night_hour.ps1 one-liner.

## 38. OPEN (12 Sep) — processing/v2 migration
When the Transkribus plan allows it, processing/v2 halves credit cost and is
better documented than legacy TrpServer. Not urgent; broker stays legacy.

## 39. NOTED (12 Sep) — non-citable sources
caveman.so and mywrittenword.com (cited by the blueprint report) are content
farms; the underlying arXiv 2606.22528 is real and is the only source to
cite for Governance Decay numbers.

## DEBT-09 — GEDmatch WAF block, 20 Sep 2026 (CAUSED BY THIS PROJECT'S AUTOMATION)

**What happened.** A tree-enumeration sweep against `GEDCOM/gen_search2.php` sent roughly
130 form POSTs in about 15 minutes (64 chart-surname terms x 2 GEDCOMs, then 107 two-letter
alphabet prefixes) at a 3.5 s nominal pace. GEDmatch's bot detection then returned HTTP 403
to EVERY request, and now returns 403 for ordinary page loads on `app.gedmatch.com` too —
`select.php` and `GEDCOM/gen_search1.php` both redirect to `https://www.gedmatch.com/error-403/`.
The error page reads: *"Our security system thinks you are a bot, or you are using
software/scripts and your account has been disabled. Please contact our support team."*
(That sentence is the static description of GEDmatch's generic 403 page, so it is not by
itself proof that the account is permanently disabled — but the block is real and site-wide.)

**Cost.** Tier 1 is a paid month running to 2026-10-18. While the block holds, every
remaining GEDmatch capture route is shut: the full tree enumeration, `individual_detail.php`
walks, one-to-one compares, and any re-pull at a lower cM threshold.

**Two distinct failures, both mine:**
1. **Pacing.** 3.5 s between POSTs is far above human reading speed for a form that a person
   submits once every minute or two. The earlier captures that succeeded were a few hundred
   requests spread over hours; this was a burst.
2. **A block was banked as data.** `gm_tree_pull.py` recorded all 107 HTTP 403 responses as
   `rows: 0` and wrote them to the checkpoint. The tree therefore read as "these 107 surname
   prefixes contain nobody" when the truth was "we were refused 107 times". A negative result
   and a refusal had the same shape on disk — the precise failure the house rule *gate on the
   artifact, and check the source of truth* exists to prevent.

**Fixed already:**
- `gm_tree_pull.py` now hard-stops the run on 401/403/429/503 and banks nothing for that term.
- The 107 poisoned term records were deleted from the checkpoint, so a resume re-tries them
  rather than trusting a refusal as absence.
- `tools/login_recipes.py` gained a calibrated `gedmatch` recipe (Auth0 two-step) so a dead
  session re-authenticates unattended instead of waiting for a human.

**Still owed:**
- Do not touch `app.gedmatch.com` until the block clears. Verify with ONE request, not a sweep.
- Re-pace any future GEDmatch sweep to <= 1 request per 20-30 s with a hard daily ceiling,
  and make the ceiling a constant in the tool rather than a habit in a session.
- If the block persists, Derek contacts support@gedmatch.com. The activity was a subscriber
  reading his own match data through the site's own forms; it was too fast, not deceptive.
