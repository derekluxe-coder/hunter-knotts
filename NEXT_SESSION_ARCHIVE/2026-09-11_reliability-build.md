# Reliability build — session report, 11 Sep 2026 (GLM/ZCode infra session)

Executed the approved remediation plan (audit verdict: the third-party
engineering report's diagnosis was code-verified correct; the reliability
prompt's doctrine was sound but its facts stale and its Step 4 mis-aimed; zero
of its ~15 ordered artifacts existed on disk). Lane discipline held: no
readings registered, no record data edited, no deploy, no `git add -A`.

## Built and verified (all break-tested in the final battery)

1. BANKED THE WORK: 157 uncommitted files committed in five explicit-path
   commits + pushed (matricula frames, titan transcripts, crops+manifest,
   prep_de handoff, read log). record/verification_ledger.json deliberately
   left for the Opus session (regenerate via build_ledger.py).
2. tools/atomic_json.py — atomic UTF-8/LF JSON writes (temp+os.replace+fsync);
   adopted by identity.py, build_ledger.py, review_ingest.py, negative.py,
   reading_engine.py. Test: 709 concurrent writes, target always parses, no
   temp litter.
3. .claude/hooks/checkpoint.py (PostToolUse, registered) — banks the exact
   changed file (record/, tk_results/, crops manifest, prep_de/) the moment it
   is written; 90s debounce; index.lock backoff 200/400/800ms; ASCII
   path-shaped subjects; never add -A. Selftest 6/6 including a live commit.
4. pre-tool-guard v5 — denies `git add -A`/`--all`/bare `.` (the prep-loss
   mechanism); denies record/ writes when routing is Z.ai (env + settings
   file, read at hook-execution time — fake-independence guard). Selftest
   19/19 + end-to-end denies proven.
5. .git/hooks/commit-msg (+ tracked copy tools/git-hooks/ with installer) —
   refuses names/years/non-ASCII in subjects (the subagent contamination
   channel). Leak subject blocked, clean subjects pass.
6. tools/preflight_routing.py + tools/night_run.bat +
   tools/register_night_task.ps1 — HK-Night REGISTERED (daily 01:03,
   WakeToRun, StartWhenAvailable, 8h limit, restart x2); wake timers enabled;
   WIP-commit-on-exit with explicit paths; log to scratch/night/. Next run
   confirmed 12 Sep 01:03. Verified `claude -p` authenticates headless from
   the repo dir (credentials present and fresh).
7. tools/status_dashboard.py — one screen: routing/uncommitted/unpushed/
   scorecard/work ledger/tk jobs/night task/live sessions/break glass/debts.
8. tools/build_work_ledger.py -> record/work_ledger.json (derived metadata;
   self-reference bug found and fixed; idempotent rebuild verified) +
   tools/ledger_status.py. Current truth: 684 items — 397 prepped / 287
   registered / 0 certified. Top >24h warnings are exactly the owed items:
   216_folio97_1777 and 225_folio43_1779 unapplied 9.7 days.
9. tools/tk_broker.py — async submit/poll/collect over the PROVEN
   tk_pipeline machinery; jobId journal; credit cap (TK_CREDIT_CAP=60/24h);
   duplicate-submit refusal; 401 re-mint (the token-expiry failure caught
   live during reconcile); reconcile ALSO recovers orphans: 168 orphan
   transcripts recovered TODAY at zero credits (530 -> 480+ txt files; stems
   normalized to the standard naming).
10. .claude/hooks/progress_gate_v2.py (registered, replaces progress-gate.py;
    old file kept) — FAILS CLOSED: unparsable stdin blocks; record/ changes
    require a queue-ledger movement / session report / BREAK_GLASS (use is
    logged); derived ledger regeneration does not trip it. tools/queue_ledger.py
    seeds record/queue_ledger.json (123 open slots) and validates every
    closure id against the live record (bogus id REFUSED in test).
11. tools/reader_isolation.py — refuses non-Anthropic routing and
    leak-questions; runs readers from a temp dir with neutral media names.
    MEASURED BUG in the report's design: `--bare` on claude 2.1.221 skips
    credential loading ("Not logged in") — dropped in favor of temp-dir cwd
    only. Worktree lanes ../hk-scout and ../hk-readers created.
12. NEXT_SESSION.md rewritten lean: 206,451 -> ~19,500 bytes (2,457 -> 300
    lines); session history archived verbatim in
    NEXT_SESSION_ARCHIVE/2026-09-05_to_09-11_session-log.md; standing order,
    procedure, Derek's corrections 22.1-22.7, current routes and never-do
    list preserved (probe-verified). This ends the context-starvation
    failure mode.
13. tools/make_control.py — the certification blocker killed: same-hand
    control candidates manufactured from PAGE-XML + deskewed ink
    segmentation (four measured iterations: proportional boxes -> ink
    columns -> core-row profiling -> deskew). 8 candidates cut+logged;
    two machine-verified end-to-end (single unclipped word, transcription ==
    expect: Joannes, nata on the 1779 folio). Both folio frames fetched to
    scratch/matricula/ (free IIIF pulls). Every crop manifest-flagged
    CONFIRM BY EYE BEFORE USE.
14. scratch/INFRASTRUCTURE_DEBTS.md — escape valve, 7 open items (incl.
    stale scheduled_tasks.lock, pre-commit not in .git/hooks, debts 20-24
    carried, CLAHE witness signature mismatch).

## Transkribus credits
Spent by this session: ZERO (one free stray pull equivalent; the 168
recovered transcripts were server-side finished jobs). Balance unchanged
(~170). Policy left as: certify-first, thread-critical reads only.

## What the next Opus session does first
1. python tools/status_dashboard.py (verify routing anthropic-direct).
2. night_owner; then the German certification per the updated
   scratch/prep_de/HANDOFF.md section 7: eye-confirm 2-3 controls, then the
   1777 folio, the 1779 folio, the C035 table couple, the Lorenz household,
   the Heinlein/Heinisch cells — through the FULL procedure (route line,
   two-family blind readers, identity, decoy review), closing slots via
   tools/queue_ledger.py as they land.
3. Regenerate record/verification_ledger.py output (build_ledger.py) and
   commit it (deliberately left uncommitted by the infra session).
4. Put the three scheduling options (22.3) in front of Derek — HK-Night is
   now live and replaces the expiring in-app cron, but the hour is his call.

## Human items for Derek
- HK-Night will WAKE the laptop at 01:03 nightly starting 12 Sep. Revert:
  Unregister-ScheduledTask -TaskName "HK-Night" -Confirm:$false.
- 03168_01_0009L and 03168_01_0013L remain machine-unreadable — your eyes.
- Eight control candidates in scratch/mcp_crops/ctrl_* want one glance each.
