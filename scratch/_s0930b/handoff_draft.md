## 22.x — SESSION 294d68b4, 30 Sep 2026 (07:14-): THE GERMAN BATCH CONTINUED — media/395 READ AND BANKED

**THE INSTRUCTIONS, AND WHOSE THEY ARE.** Every human turn this session was an OPERATOR NOTE, NOT Derek's words
(the operator said so explicitly: "my turns are OPERATOR NOTES, not Derek's words. Fix handoff attribution").
Verbatim: (1) "Read CLAUDE.md and NEXT_SESSION.md. Continue bounded German read/bank batch from ffeda0d2. No
public deployment, credits, or tree expansio" (cut off; the tail was not guessed beyond its repeat in (2));
(2) "No tree expansion. Isolate readers and reviewers in worktrees. One registrar."; (3) "Save handoff and stop
after this batch. Confirm reversible awake helper ends 12:15."; (4) the attribution correction above;
(5) "Awake: temporary SetThreadExecutionState helper until 12:15, no power-plan change."
WEIGHED against the standing order and the gates: (1)-(2) narrow this session's scope and agree with never-list
rule 5 and the two-reader rule; "no tree expansion" blocked no ready fill - nothing here was fill-ready (no
identity block, no GC) - so it cost no closure. (3) followed. (4) applied everywhere, including three record
texts drafted before it (the FB395-lower-hm note, C019 and C031 say "an operator note ... not Derek's words").
(5) done - see AWAKE below.

**CORRECTIONS AND CLARIFICATIONS THIS SESSION — RECORDED AND WEIGHED (the corrections gate fired; these are
the operator's, and the gate's own label "Derek's catches" is the hook's wording, not a statement of who spoke):**
- **C1, attribution (operator, ~08:15): "my turns are OPERATOR NOTES, not Derek's words. Fix handoff
  attribution."** WHAT WAS WRONG: this session wrote "Derek's words" / "Derek's instruction" for the operator's
  turns - in the handoff draft, in wt_dispatch.py's docstring, AND in three texts drafted for record/ (the
  FB395-lower-hm note, C019, C031: "Derek's instruction to session 294d68b4 ... 'No tree expansion.'"). WEIGHED:
  no conflict with any gate - it enforces the record's own rule that nothing is attributed to Derek that he did
  not say; a misattribution written into record/ would have been a false statement with his name on it. It was
  caught BEFORE any record/ write. APPLIED: all five places now say "an operator note ... (not Derek's words)".
  SO IT IS NOT CAUGHT TWICE: ffeda0d2's section (above) already had the right convention ("an OPERATOR NOTE, not
  Derek's words") and this session did not carry it forward - a human turn is an operator note unless it says
  it is Derek's own words; read the previous session's attribution line before drafting the first sentence.
- **C2, clarification (operator): "Awake: temporary SetThreadExecutionState helper until 12:15, no power-plan
  change."** It chose one of three options this session had offered after measuring that no such helper
  existed. WEIGHED: no conflict - .claude/hooks/armed-check.py requires AC standby 0 and nothing touched the
  plan; the project's pre-tool guard REFUSED writing the helper outside the repo and was not circumvented (the
  helper lives in scratch/_s0930b/awake/). Done and proven - see AWAKE below.
- **Not corrections but catches, by this session's own reviewers, recorded so they are not needed twice:**
  v1 of the drafts dropped a hedge in 10 of 12 text_reads (prose hedges count - build text_read from BOTH
  transcripts, final line AND prose); it called the chart's "10 May 1810" unsourced (it is media/186's caption -
  grep sources.json captions, not only events.json); it missed three conflicts the sheet bears on (C020, C034,
  C041 - search conflicts.json for every conflict naming each person touched BEFORE drafting); v2 revived a
  position C041 update_20sep had closed (read a conflict's LATEST update before writing its next one).

**BOUND, stated before any read:** ONE registered frame, media/395 (Familienbuch Humprechtshausen pp.124-125),
both household blocks of p.124 and their children on p.125. No capture, no credit, no deploy, no person, no
slot. ONE REGISTRAR: one Claude Code CLI process at start (PID 16092, 07:14:19) and before the write.

**READERS IN WORKTREES — MEASURED, NOT ASSUMED (scratch/_s0930b/).** A normal worktree would check out
NEXT_SESSION.md (it quotes earlier answers) and CLAUDE.md (which says read NEXT_SESSION.md first), so readers
run in an ORPHAN-branch worktree outside the repo: a real worktree of this repo with no files and no commits.
Probe (probe_*.json): a worktree reader sees the branch name, the repo's git user.name, and a memory dir
pointing at THIS project's memory (Claude Code maps a worktree to its main repo) — a temp-dir reader sees none
of these. `wt_dispatch.py` therefore uses a neutral branch per run, overrides user.name for the reader process
only, and REFUSES if the project memory dir is non-empty; it wraps tools/reader_isolation.py unchanged (Read-only
tools, stdin prompt, family/provenance checks) and moves only its TEMP root into the worktree. Each run's
`worktree.json` records the worktree and the reader's recorded cwd (from its own session log): 18/18 inside.
Reader session logs land under ~/.claude/projects/C--Users-derek-wt-r-*, NOT this project's dir (dashboard
counts unaffected). **Reviewers** ran as workflow agents with isolation:worktree, told the main repo is
read-only; record/ + deploy RESUMEs fingerprinted before/after each review round: byte-identical.

**THE READS:** 9 new targets x (cowork-opus + cowork-fable) = 18 runs (r0618-r0620_20260930_0731xx), plus
ffeda0d2's 6 runs on 3 targets (those 6 were dispatched from temp dirs, not worktrees; each reading's note says
which); all 24 controls passed ('Eltern'); provenance: the requested family answered every time. Adjudicated BY
LABEL (vocabulary AGREE / CONSISTENT / BOTH-HEDGED / DIVERGENT / SPLIT / UNRESOLVED, in every reading's note),
then THREE review rounds in isolated worktrees before the write: round 1 (opus verifier, fable second opinion,
opus record-consistency: 3 blockers, 37 fixes, 25 nits - review_results.json), round 2 on the corrections (1
blocker, 15 fixes, 19 nits - rereview_results.json), a final check (finalcheck_results.json). The texts to be
written are drafts_v3.json, pinned by sha256 in register.py (lock taken before reading).

**<<REGSTATUS>>** readings FB395-lower-hv/-cop/-hm/-kids-names/
-kids-birth/-kids-cop and FB395-upper-hv/-cop/-hm/-kids-names/-kids-birth/-kids-cop; conflict updates on
C019, C020, C031, C034, C035 (update_30sep_2), C041; media/395 transcription + verified_against_image.
**NO SLOT MOVED. NO PERSON ADDED.** RT0045's read is done and 334/335 are deliberately NOT filled.

**WHAT THE SHEET SAYS, SHORT (every bracket is in the readings):**
- UPPER household = Kaspar/Anna Ba?nlein by CONTENT (given names of both sets of parents match E0096-E0098;
  children's dates match E0060 6 Feb, E0070 22 Jan 1780, E0063 24 Nov 1801). Surname NOT agreed: fable
  "Brückner" (the named trap), opus unresolved. Marriage-year cell: opus sees a strike and declines, fable
  177[6/4]. Kaspar's mother written "Scha[ff]ner" + a parenthetical the families split on (fable "(Stä[b/d]lein)";
  opus unresolved, "probably a place name") -> C041, where it bears only IF it is a surname.
- LOWER household: Joh. Jacob Br[u/ü]nner b. 1787 De[c/r] 1[7] x Margaretha Sch[m]i[tt/dt/ll], her Eltern
  Johann Sch[m]i[tt/dt/ll] / Marg. Gl[ü/ö]cker[t/d]; married 181[4/6] Juli 6. Children: "[A/H]. M. Margaretha"
  181[3/9] Mai 1[2/8], no margin numeral, married "180[1/i] Sep[t/l] 13 Michael Wer[b/l/h]"; 1 Johannes
  181[4/6] Jan 18 (SPLIT, both firm); 2 Eva Margaretha 1815 Jun 16.
- CONTRADICTIONS KEPT OPEN: the family book's 181[3/9] Mai 1[2/8] vs the 1831 register's "10 May 1810"
  (media/186 caption; never an event); its "180[1/i]" vs E0011's 1831; under the preferred readings its birth
  dates are implausibly close for one mother, and Johannes (numeral 1) precedes the recorded marriage either way.
- C031 x C020: upper child 4 "Joh. Jacob" 178[7/9] Dec 17 = lower Hausvater 1787 Dec 17 would make 82 and 83
  FIRST COUSINS — against C020's reading of "Ohne Disp.". Recorded as a tension; any GC on 332/333 must answer it.

**THE NEXT SESSION'S FIRST JOBS (German lane), in order:**
0. **Jacob Brünner's MARRIAGE entry** - Ju[l/n]i 6 of 1814 or 1816 by the sheet - in the Mechenried marriage
   register. One document that would name his parents (C031 step ii), his bride and her parents (RT0045's
   334/335) in the record's own "names the relationship" standard. Highest value per page on this line.
1. **The 4/6 glyph:** re-ask FB395-lower-cop year and FB395-lower-kids-birth line 2 with NEW EVIDENCE (rule
   26c): the agreed "4" of 1784 (FB395-upper-kids-birth line 3, read 4 by both) and an agreed "6" (e.g. the day
   "6" of FB395-upper-kids-birth line 1) as digit controls (same hand by the reviewers' look). Frame by someone who has not seen the answers.
2. **The 0/3 glyph:** the two cells comparable with the 1831 register disagree with it on 0/3 in opposite
   directions (read 1801 vs register 1831; read 181[3] vs register 1810). Same method: agreed 0 and 3 from this sheet
   (e.g. "1780", "13") as controls.
3. **Haus-Nro. cells of p.124** (never asked; the lower one holds a numeral) — C031's resolves_if needs it.
4. **media/186:** a controlled two-family read of the bride-birth cell AND of the "Disp." column heading
   (C019 and C020 both turn on it).
5. Jacob Brünner's baptism BY DATE (Dec 1787 / 1789) in the Mechenried register (index E0059 has no Jacob).
Only after 1-5 is a graded conclusion on 332/333 or 334/335 worth drafting. This session's "no tree expansion"
was an operator note scoped to this session, not a standing rule; whether a later session may fill is for its
own instructions and the gates to decide.

**AWAKE HELPER:** TEMPORARY, SELF-EXPIRING, NO POWER-PLAN CHANGE (operator note (5)). Measured at
07:35 before it existed: no keep-awake process and nothing scheduled near 12:15; the machine is on AC and its
AC plan already never sleeps or hibernates (STANDBYIDLE / HIBERNATEIDLE AC = 0, required by
.claude/hooks/armed-check.py) - that setting is permanent and was NOT touched. The helper:
`scratch/_s0930b/awake/awake_until.py` (pythonw, detached, launched by `launch.py`) holds
SetThreadExecutionState(ES_CONTINUOUS|ES_SYSTEM_REQUIRED - system awake, display may still turn off) until
2026-09-30 12:15:00, then clears it, deletes its pidfile and exits. Launched 08:18:13 as PID 35300 (return
0x80000000 = success); log `scratch/_s0930b/awake/awake.log`; check with `python scratch/_s0930b/awake/check.py
awake` (it checks the PID, never a name pattern). PROVEN BEFORE USE: a 20-second test instance (PID 45000,
test.log) held from 08:17:28 and released at 08:17:47 (clear returned 0x80000001, i.e. the hold was active
until then), removed its pidfile and exited. Power plan read before and after launch: identical (AC 0/0, DC
600 s / 7200 s, scheme HP Recommended). REVERSE AT ANY TIME: end PID 35300 (Windows drops the request with the
thread). Because the project guard refuses writes outside the repo, its log lives in scratch/ and gains its
RELEASED line at 12:15 - an uncommitted scratch change the next session should expect.

**NOT RUN:** publish.py (operator note: no public deployment). record/ changed, so the next close-out's publish is owed.
