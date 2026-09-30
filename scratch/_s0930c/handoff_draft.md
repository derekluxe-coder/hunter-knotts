

## 22.x — SESSION 61a66725, 30 Sep 2026 (08:50-10:3x): THE GERMAN BATCH, JOB 0 — JACOB BRÜNNER'S MARRIAGE ENTRY READ AND BANKED

**THE INSTRUCTIONS, AND WHOSE THEY ARE.** Every human turn was an OPERATOR NOTE, not Derek's words. Verbatim:
(1) "Operator note: read CLAUDE/NEXT_SESSION. Continue one German evidence batch. Save/stop." (2) "No public deploy,
credits, tree expansion. One registrar; isolated worktree readers." (3) "Operator note: after the current batch is
reviewed/banked, stop at that checkpoint. Next fresh session must first measure Transkribus pac" - CUT OFF there; the
tail was not guessed. (4) "Operator note: save/stop after reviews. No credits/deploy/tree expansion. API now free50,
paid90; official policy paid-first. Credits bloc" - CUT OFF there; not guessed, not acted on (no credit was touched).
WEIGHED: (1)-(2) narrow scope and agree with the never list; (3)-(4) set the stop point, which this section is. "No tree
expansion" held a real closure back - see READY BUT NOT FILLED below.

**BOUND, stated before any read:** job 0 of 294d68b4's list (Jacob Brünner's marriage entry) through its registered
finding aid. Widened ONCE, and said so at the time: to entry 2 of the same registered frame (the only same-document
second writing of the Caspar Brünner couple). No credit, no deploy, no person, no slot, no event. ONE REGISTRAR: one
Claude Code CLI (PID 44548) at start and at each write (scratch/_s0930c/cli_count.ps1).

**WHAT WAS DONE, IN ORDER (scratch/_s0930c/ holds every script, draft, review and log):**
1. media/226 (marriage index p.99, Humprechtshausen B - registered, never transcribed; N010 had read it only for a
   Caspar) read in full: 4 bands x opus + fable = 8 runs, control 'Getrauten'. Line 18: 'Br[ü/u]nner Jacob cum
   Margaretha Schmitt | 105 | 1814', folio and year agreed by both.
2. Route RT0046 logged 08:59:23 (slot 332, person 166); frames 07_0025-07_0030 fetched for navigation. THE FRAME MAP'S
   EXTRAPOLATION WAS OFF BY ONE: 07_0026 is pp.103-104; p.105 is 07_0027. Registered as media/396 (captured 08:59:48;
   check P) BEFORE any read.
3. media/396 read: 12 targets x 2 families = 24 runs, control 'Böhm' - both heading rows, the year heading, entry 11
   (Jacob's) in six cell groups, entry 2 (a Nov 1813 Margaretha Brünner) in three. All 32 runs: controls passed,
   reader cwd inside its own orphan worktree (scratch/_s0930b/wt_dispatch.py), provenance = requested family.
4. Two review rounds in isolated worktrees (round 1: 4 reviewers, 4 blockers / 49 fixes / 21 nits; round 2: 2
   reviewers, 0 blockers / 9 fixes / 19 nits) - all applied; round 2's by assertion, not re-reviewed. record/ + deploy
   RESUMEs fingerprinted byte-identical across round 1.
5. REGISTERED (10:2x, night_owner QUIET, one CLI): readings IX226-b1..b4 and MR396-head-l, -head-r, -year, -g-a,
   -g-par, -g-b, -b-a, -b-par, -b-b, -e2-date, -e2-b-a, -e2-b-par (16; every MR396 reading carries an `exhausted`
   block); conflict updates C019, C020, C031 (update_30sep_2), C035 (update_30sep_3), C044 (update_30sep); media/226 and
   media/396 transcriptions. NO SLOT MOVED. NO PERSON ADDED. NO EVENT.

**WHAT THE REGISTER SAYS (brackets shortened; the readings hold the full forms):** entry 11 of 11, below the year
heading 18[1/4]4 (fable 1814 firm; last digit agreed): groom 'Jacob Br[ü/u]nner', Bauernſohn; in the column headed
'ſponſi parentes': 'Caſpar Brünne[r?] / [run UNRESOLVED by both] n. B[ä/ö][u/n][n/m] / lein [pp/ppr/jp]. [mm/nn].';
'd 6ten July / ſine diſpenſ.'; bride 'Margaretha n. Schmit[t?]'; in 'pater et mater Sponsæ': 'Joh. Schmi[tt/dt] / d[e]
Wettringen {pa[?]. | pm.} / et Margaretha / {v. | n.} Glück[e]rt'; witnesses Johann Schmitt, Leonard Br[ü/u][n/m]ner of
Kl[e]insteinach. Entry 2 (23 Nov 1813): bride Margaretha Br[ü/u]nner, parents 'Caſpar / Brü[nn/nm]er et / Anna n.
Bä[nn/nu/um], / lein' - 'Anna' agreed and unhedged.

**READY BUT NOT FILLED (operator: no tree expansion) - the next session with permission to fill should weigh these:**
- 334/335 (ahn 167's parents): TWO documents now give the same names - register MR396-b-par (Joh. Schmi[tt/dt], Margaretha
  Glück[e]r[t]) and family book FB395-lower-hm (Johann Sch[m]i[tt/dt/ll], Marg. Gl[ü/ö/u]cker[t/d]). A GC needs: the
  register couple = the book's lower household = ahn 166 x 167 (both identifications, C031 update_30sep_2 step i and
  update_30sep step i), the excluded alternative (another Jacob/Margaretha couple), and what would overturn it.
- 332/333 (ahn 166's parents): register names the father 'Caſpar Brünne[r?]'; the mother's given name is UNREAD. Two
  tensions now recorded against identifying them with ahn 330/331 (C031 update_30sep_2): the unread run's stroke shape is
  not 'Anna', and 'pp. mm.' may mark both parents dead by July 1814 while entry 2 names Caspar and Anna in Nov 1813
  without it. Plus C020 (first cousins vs 'Ohne Disp.'). NOT ready for a GC until those are worked.

**MY ERRORS THIS SESSION, NAMED:** (a) I drafted the target as "entry 8" - it is entry 11 of 11; two reviewers counted
independently and I confirmed on my own preview; corrected everywhere before the write. (b) My first provenance check
read a field the sidecar does not have and reported 26 "problems" - my parser, not the runs; re-checked on the real
fields: 0 problems. (c) Round 1 found my `exhausted` block for MR396-g-par naming the unread mother 'Anna' and treating
'pp. mm.' as 'deceased' - both removed; and several identifications written as identities (C019, C031, C035) - rewritten.

**A LATENT GATE FAILURE FOUND AND GUARDED - READ THIS BEFORE THE NEXT publish.py.** The 12 FB395-* readings registered
by session 294d68b4 carry no `exhausted` block, so publish.py's EXHAUSTION GATE (Check T, rules/checks/check_exhaustion.py)
WILL REFUSE the next publish. integrity.py never ran Check T, which is why 294d68b4 saw 0 hard errors. TOOL CHANGE
(reported to Derek per RESUME rule 8): integrity.py gained section X, which calls the same module; nothing else in it
changed; it does not touch record data. Proven both ways on a scratch copy (/tmp/tmp.v3zfLODLeG): all 12 given blocks ->
0 [X]; one removed -> exactly 1 [X] naming it. integrity.py now reports 12 hard errors, all [X] FB395-*, and that is
TRUE. It will print "CHANGED integrity.py" on the tool-hash ledger at the next publish - this paragraph is the what/why.
THE FIX IS NOT MINE TO FAKE: an honest block needs the same-hand searches 294d68b4 listed as owed (its jobs 1-2, the 4/6
and 0/3 glyphs). This batch supplies the independent_route for two of them: FB395-lower-cop's year (register 18[1/4]4 +
index 1814, on the identification) and FB395-lower-hm's parents (MR396-b-par).

**THE NEXT SESSION'S FIRST JOBS, in order:**
0. The operator's cut-off instruction: "Next fresh session must first measure Transkribus pac[...]" - ask the operator
   for the rest; do not guess it. Related cut-off note: "API now free50, paid90; official policy paid-first. Credits
   bloc[...]". Never-list rule 8 stands (ink-profile check; tools/tk_broker.py only).
1. Exhausted blocks for the 12 FB395-* readings, from real searches (above), so publish can pass Check T.
2. German lane: a baptism of the family book's Joh. Jacob (FB395-upper-kids-birth '178[7/9] | De[c/r/z] | 17';
   FB395-lower-hv '1787 | De[c/r][.] | 1[7][.]') in vol. 03160 - names his mother; the second route to C031 step ii.
3. Two-family reads on media/396 (registered, no capture needed): one of entries 3-10's date cells (the year in full,
   by a reviewer's look - answers the heading's third digit in-register); entries 8 and 9's dispensation clauses
   (C020: consanguinity vs banns); entry 2's groom cell (never read - only a control word).
4. A Caspar Brünner or a Brünner wife née B-lein burial before 6 July 1814 (Mechenried death register) - tests 'pp. mm.'.
5. The Nicolaus Brünner 1815 entry (index line 19, p.109, frame 07_0029 EXTRAPOLATED) for C044.

**NOT RUN: publish.py** (operator: no public deploy; and it would fail at Check T - see above). Uncommitted by design:
scratch/_s0930c/frames/*.jpg (navigation copies; 07_0027's bytes are committed as scratch/matricula/03160_07_0027_RT0046.jpg
and the media/396 files). The 294d68b4 keep-awake helper releases at 12:15 and appends one line to
scratch/_s0930b/awake/awake.log - an expected uncommitted change. Committed and pushed with explicit paths;
night_owner --close is the last act.
