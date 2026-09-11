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

## 30. OPEN — 03168_01_0009L and 03168_01_0013L need human eyes
Machine reads return terminal-empty twice on both (HANDOFF 6p item 3).
No machine path exists; flagged to Derek directly.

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
