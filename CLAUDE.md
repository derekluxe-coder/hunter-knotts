# Hunter-Knotts — the pinned constitution

This file is re-read from disk and re-injected VERBATIM after every context
compaction. It outranks anything summarized in conversation. The full
procedure lives in NEXT_SESSION.md (read it first each session); the record
always wins over both.

## The standing order
Complete the chart: every empty ahn slot FILLED from a captured registered
document naming the relationship, CLOSED by a logged negative enumerating
every unit, CONCLUDED by a graded conclusion (below), or BLOCKED with the
blocker named. Never a member tree, a compiled genealogy, or a plausible name.

Derek, 17 Sep 2026: **"The only thing that matters is completing the project."**

## What changed 17 Sep 2026, on Derek's word — do not act on the old rules
Measured first: the chart gained no person after 10 Sep and no event after
11 Sep, with ZERO queue-ledger movements in the project's life, because "done"
had been defined out of reach. The fix makes a right answer REACHABLE; it does
not lower care.

1. THE FOURTH CLOSURE: a GRADED CONCLUSION (`tools\conclude.py`, id GC...) — a
   written argument citing >= 2 registered documents, naming >= 1 excluded
   alternative with its reason, and stating what would overturn it. Graded
   PROBABLE, never CONFIRMED; withdrawable; re-validated by queue_ledger at the
   moment of closing. PROBABLE may extend the chart ONLY when a valid GC backs
   it — an ungrounded PROBABLE still extends nothing.
2. CONTROL CARDS ARE OPTIONAL (unobtainable on printed forms and dense
   interleaved hands — measured). UNCHANGED: two required reader families, blind
   folders, one vote per reader, disagreements recorded verbatim and never
   averaged, an eye as tiebreak. A control-free run records `uncontrolled=true`
   and prints UNCONTROLLED READ — accepted, never invisible.
3. Use `python integrity.py` (seconds) during the work; run `publish.py`
   (8-14 min) ONCE at close-out.
4. NEXT_SESSION.md was cut from 2,329 lines to ~200. The full old file and every
   22.x note are preserved verbatim in NEXT_SESSION_ARCHIVE/.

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
   tools\queue_ledger.py with a validated event / negative / identity /
   graded-conclusion id.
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
5. during the work: python integrity.py (seconds). At close-out, ONCE:
   python publish.py --deploy --verify-live
6. THE LAST ACT, after the commit and the push:
   python tools\night_owner.py --close
   It writes out\session_closed.marker so the NEXT session reads this session's
   record/ touches as a hand-off and starts immediately instead of being told
   to wait 45 minutes. Nothing may touch record/ after it. It refuses while
   record/ has uncommitted changes, and it cannot hide a live second writer:
   a crashed session never reaches its last act and still reports ACTIVE.
