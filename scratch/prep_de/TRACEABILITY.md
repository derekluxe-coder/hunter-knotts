# TRACEABILITY MAP — where every rule went (13 Sep 2026, the conveyor build)

The old manual was ~2,600 lines of prose across NEXT_SESSION.md, RESUME.md,
CLAUDE.md, PIN.md, HANDOFF.md and RUNSHEET.md. Nothing was deleted silently.
Every procedural rule now lives in one of three places: CODE (a machine
enforces it), PROSE-KEPT (a judgment standard a model must read), or DATA
(a file a machine reads). This map is the public proof.

## Rules that became CODE (enforced by the named machine, unverbalized)

| Old rule (prose) | New home (machine) |
|---|---|
| Re-read the binder every session (2,600 lines) | certify.py stages + CLAUDE.md auto-inject (~70 lines) |
| Eye-confirm control cards before use | certify.py cmd_ask REFUSES with <2 confirmed cards |
| Two-family blind reads, controls first | reading_engine ask (unchanged machine) + certify.py ask (stages both) |
| Never trust the tier line; compare answers | certify.py cmd_collect compares normalized answers itself |
| Question must not leak the answer (26a) | reading_engine question_leaks, now word-boundary + script line |
| Target ids must not leak (folder names) | reading_engine mints opaque run ids (rNNNN_ts) |
| A reader failing controls = VOID run | reading_engine answer (unchanged) + certify.py verdict |
| Register reading with exact pixels | crop.record (now atomic + locked, belt 3) |
| Reviewer must see real readings (debt 20) | review_pack item_for joins all reading-id forms |
| Reviewer must not be biased by filenames (debt 21) | review_pack neutral media names, captions stripped |
| Decoy must be catchable (no stale text_read) | review_pack ships decoy without readings |
| Identity before CONFIRMED links | identity.py (unchanged machine, belt-audited) |
| Slots close only via validated ids | queue_ledger close --since (hash-chained, belt 5) |
| Session ends = everything printed | close_print.py (gates -> commit -> deploy -> verify -> align) |
| Never deploy from an uncommitted tree | publish.py clean-tree guard (inputs; outputs committed by close_print 3b) |
| Printers must agree | alignment_check.py (local/GitHub/live hashes) + daily_check reading 6 |
| Half-deploys must alarm | publish.py DEPLOY_ALARM.txt + close_print failure path |
| Verify after deploy, always | publish.py --deploy runs verify_live in the same invocation |
| Tool changes must be reported | publish.py success-only tool-hash ledger (tape gun) |
| IDs are permanent, minted once | build.py stability check + atomic idmap write |
| Nothing gets stranded silently | daily_check stranded-work reading + work ledger >24h warnings |
| Done is a number, not a narration | daily_check seven readings + progress gate v2.1 (movements) |
| No breakglass ride-along | progress_gate_v2 single-use BREAK_GLASS, 12h TTL |
| Corrections get absorbed | corrections-gate (now noise-filtered for system messages) |
| Rules survive compaction | CLAUDE.md (auto-injected verbatim) + pin_reinject compact hook |
| Commit subjects carry no names/years | .git/hooks/commit-msg (year check absolute) |
| git add -A banned | pre-tool-guard v5 deny |
| No record writes under Z.ai routing | pre-tool-guard v5 routing lock |
| Work auto-banks | checkpoint.py PostToolUse (Write/Edit + Bash scan, debounced push) |

## PROSE-KEPT (judgment standards — a model must read them, ~150 lines total)
- CLAUDE.md: the constitution (never-list, lanes, BREAK_GLASS contract).
- PIN.md: the pocket card (re-injected at every compaction).
- CONFIDENCE_POLICY.md: when a link may be called CONFIRMED.
- RESUME.md rules 27-31 pointers: reader policy, review kinds, identity law.

## DATA (machines read these; sessions do not memorize them)
- certify_steps.json: the five staged steps (frames, regions, questions, cards).
- certify_progress.json: the conveyor's exact position (kill-and-resume).
- queue_ledger.json / work_ledger.json: the definition of done and the inventory.
- RUNSHEET.md + HANDOFF.md: the German lane's evidence base (steps 6-10 specs;
  certification steps 1-5 are now certify_steps.json).

## Flagged stale (kept in archive, NOT enforced — listed for Derek's review)
- "runner2.cmd window must be open" — the runner channel died 8 Sep; routes no
  longer queue behind it (night evidence reading watches instead).
- The in-app 01:03 cron — superseded by the HK-Night Windows task.
- "grep the night log first thing" — daily_check reading 7 does it now.
