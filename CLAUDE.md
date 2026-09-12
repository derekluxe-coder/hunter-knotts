# Hunter-Knotts — the pinned constitution

This file is re-read from disk and re-injected VERBATIM after every context
compaction. It outranks anything summarized in conversation. The full
procedure lives in NEXT_SESSION.md (read it first each session); the record
always wins over both.

## The standing order
Complete the chart: every empty ahn slot FILLED from a captured registered
document naming the relationship, CLOSED by a logged negative enumerating
every unit, or BLOCKED with the blocker named. Never a member tree, a
compiled genealogy, or a plausible name.

## The never list (absolute)
1. NEVER register a reading or edit record data while model routing is Z.ai
   (every subagent would be the same GLM model — fake independence).
2. NEVER `git add -A` or `git add .` — explicit paths only (the guard denies it).
3. NEVER deploy from an uncommitted tree; never push main-history-local.
4. NEVER put person names, dates, or target answers in commit subjects
   (subjects inject into every subagent's context — the contamination channel).
5. NEVER let two sessions write record/ at once — run tools\night_owner.py
   first; ACTIVE means stop, touch nothing.
6. NEVER automate Ancestry/FamilySearch beyond human-paced reading (ToS).
7. NEVER treat narration as completion — slots close ONLY through
   tools\queue_ledger.py with a validated event/negative/identity id.
8. NEVER spend a Transkribus credit without the ink-profile check; use
   tools\tk_broker.py (async, journaled, credit-capped), never the sync path.

## Lanes and models
- Opus (Anthropic routing): orchestrator, certifying reads, chart surgery.
- Fable: second reader family — only under Anthropic routing.
- GLM/ZCode: infrastructure + scout/prep ONLY. The ONLY two record/ files a
  GLM session may generate are record/work_ledger.json and
  record/queue_ledger.json, and only via their build tools.
- Readers run blind (temp dir, neutral names) via tools\reader_isolation.py.

## The BREAK_GLASS contract
A legitimate stop through the progress gate requires writing a reason into
.claude\BREAK_GLASS. It expires after 12 hours, its use is logged and shown
on the dashboard, and it is never a substitute for doing the work.

## If rules feel missing after a long session
They were compacted away. They live HERE and in .claude/PIN.md — re-read both
before acting on a compaction-era impulse. The SessionStart(compact) hook
re-injects the pin automatically; if you notice it did not, say so.

## Session start order (never skip)
1. python tools\status_dashboard.py  (routing line must be anthropic-direct
   for record work)
2. python tools\session_start.py
3. read record/RESUME.md + NEXT_SESSION.md
4. python tools\night_owner.py — QUIET before touching record/
5. gate before close-out: python publish.py
