
## 22. DEREK'S CORRECTIONS AND STANDING CLARIFICATIONS - 9 to 11 SEP 2026

WRITTEN BY THE 11 SEP 01:33 NIGHTLY, WHICH STOOD DOWN (night_owner ACTIVE) AND DID NO RESEARCH.
This section is NOT that session's work log - it made no changes to record/. It exists because
Derek's catches are load-bearing and must never need catching twice. Each entry below says what he
said, what was done, whether it is SATISFIED or OWED, and - where it collides with the gates - which
one wins and why. THE GATES WIN, every time; the conflict is recorded, not resolved in his favour.

### 22.1 "Do not ask me questions; my answers are already in the procedure." (9 Sep, ~20:17)
STANDING, SATISFIED, and it stays standing. Nothing in three sessions has required a question: every
judgement call the work threw up was already answered in section 0's loop, in CONFIDENCE_POLICY, or
in the checks. The one thing this does NOT license is silence about a substitution - see 20.3. Asking
is forbidden; REPORTING a departure is still required.

### 22.2 "Keep working until the session gates let you stop." (9 Sep, ~20:17)
STANDING. WEIGHED AGAINST THE GATES, AND THE GATES WON TWICE:
  - 10 Sep 01:33 and 11 Sep 01:33: the nightly fired into a live session. On 10 Sep night_owner
    wrongly said QUIET and the collision was caught by hand from file mtimes; on 11 Sep night_owner
    correctly said ACTIVE. BOTH nights ended with zero work and zero changes to record/.
  - That is the instruction being OBEYED, not broken. "Until the gates let you stop" cuts both ways:
    when a gate says stop before anything starts, the session is over. One night owner is the rule
    that protects the record from the only thing that can corrupt it.
  - THE REAL PROBLEM IS NOT THE RULE, IT IS THE CLOCK. Three consecutive 01:03 fires have produced
    nothing because Derek's own sessions are running at that hour. The fix is the schedule, not the
    gate. See 20.3.

### 22.3 "Re-enable the paused cloud task ... and surface the approval card" (9 Sep, mid-session)
** OWED. NOT SATISFIED. DO NOT LET THIS DROP. **
He asked for the paused CLOUD task "Hunter-Knotts: complete the chart (nightly)"
(trig_014ETCVgmnvK6rhSv3ZZBEES) to be re-enabled and its laptop-binding approval card surfaced.
It could not be done from the Claude Code CLI: that trigger belongs to the Claude Desktop / Cowork
cloud task system, and Claude Code has no tool that can read, unpause or bind it. The approval card
is emitted by that system to Desktop.
WHAT WAS DONE INSTEAD, and it is a SUBSTITUTION he has never accepted: a durable LOCAL Claude Code
schedule (job 48fc75ea, 01:03 daily, .claude/scheduled_tasks.json). The difference was reported at
the time and is repeated here because it now matters more than it did:
  - it fires only while a Claude Code REPL is open and idle on the laptop;
  - it AUTO-EXPIRES SEVEN DAYS AFTER CREATION - i.e. about 16 Sep 2026;
  - it is not a cloud task and will not run if the CLI is closed.
THE EVIDENCE FROM THREE FIRES: 9 Sep (created), 10 Sep (stood down - collision), 11 Sep (stood down -
collision). The substitute has delivered zero research in three nights. That is not an argument that
the nightly is wrong; it is an argument that 01:03 is the wrong hour, because that is exactly when
Derek works. NEXT SESSION SHOULD PUT BOTH OPTIONS IN FRONT OF HIM RATHER THAN CHOOSE: (a) move the
local job off his working hours (e.g. 09:07 or 14:07, when the laptop is up and he is not mid-run);
(b) drop the clock entirely and have him fire it on demand; (c) he re-enables the real cloud task in
Claude Desktop himself, which is the only thing that gets a run that does not need the CLI open.
This is his call and has been left to him; it has NOT been silently decided.

### 22.4 "Ingest the German prep in scratch/prep_de/ through the full reading procedure" (11 Sep 01:33)
** OWED. NOT STARTED. ** Added by Derek to the nightly prompt; it was not in the prompt this session
authored, so it is a new instruction and the first item of the next clear window.
WHY IT WAS NOT DONE: night_owner ACTIVE. Ingesting the prep means writing sources and readings into
record/, which is precisely what an ACTIVE owner forbids. No conflict with the gates in substance -
only in timing.
WHAT IS THERE (read-only inspection only, nothing run): scratch/prep_de/HANDOFF.md, ~16 KB, updated
11 Sep ~00:40 ET by the ZCode PREP lane, plus check_jobs.py, cut_hblock_crops.py, mint_token.py,
pull_0017.py. Its own first lines state the lane rules it obeyed - "nothing under record/ touched, no
publish, no commit, no night_owner" - and, importantly, it classifies itself correctly:
    "Everything in this folder is LEAD MATERIAL for the record session to certify through the
     reading engine. Nothing here is a fact until it passes the blind readers."
THAT MATCHES THE GATES EXACTLY and is the right way for a prep lane to hand over. It also means the
ingestion is NOT a shortcut: every prepped target still needs its route line written first, two
strong blind readers with hand-verified padded controls, an identity block where a link is claimed,
and a blind review with a decoy. Transkribus output is a LEAD, in the same class as an index entry -
it is a machine transcription, not a controlled read, and check Q does not accept it as a reading.
Its section 1 also records a real fix worth keeping: the Transkribus API key mints on a PASSWORD
GRANT against client `transkribus-api-client` (the 3 Sep scripts used `transkribus-webui-app`, whose
grants were disabled - that was the whole bug); keys live ~300 s and carry a refresh token.

### 22.5 Derek fixed the pre-tool-guard himself (9 Sep 21:59, commit 20039c6) - SATISFIED
Section 18 reported that the guard rejected bash heredocs whose body contained a token like
`if tw > maxw:`, reading it as a PowerShell provider path. He fixed it the same night: heredoc
bodies are now treated as data, not command lines, while heredocs feeding an interpreter and every
deletion check still scan the full command; he also closed a pre-existing PowerShell gap the new
test battery exposed. 13/13 battery green. Section 18's workaround note ("write scripts with the
Write tool, not cat > file") is now ADVISORY ONLY, not a necessity.

### 22.6 THE CONTAMINATION CHANNEL, and who owns it
Not a Derek correction, but it belongs beside them because it changes how his instructions must be
carried out. The Claude Code harness injects the repository's LAST FIVE COMMIT MESSAGES into every
subagent's start-up context, so blind readers are not blind by default (section 19). The commit that
leaked a subject's name and death date into the 10 Sep readers was 18's own close-out message. The
same channel fed the RT0020 readers of 9 Sep from commits 0e6a65c ("Nathaniel Hunter ... Will Book
H 575 / I 237") and 7ce4457 ("No Thomas Hunter on any page").
THE STANDING CONSEQUENCE: N046's headline claim - no Thomas Hunter among Nathan Hunter's
distributees - is the one claim its readers were also told by the injected text. The distributee
NAMES (Fain, Gibney, Burdine, Cobb, Atha Hunter, Wm Hunter) are unguessable from any commit and all
four readers agreed on them, their order and their voucher numbers, so the reading itself stands;
the NEGATIVE's headline is what is weakened. N046 should be re-read under a clean harness before the
chart leans on it, and that is on the record as a debt, not as a settled closure.
Writing dense, fact-bearing commit messages is right for this record and should not stop. The rule
is in section 2 and it is the reader-side one that matters: a reader that discloses foreknowledge is
working correctly, and a reading that agrees with a name already in the reader's head is marked
DOWN, not up.

### 22.7 WHAT THE NEXT SESSION DOES FIRST, in order
1. night_owner, and the two CLI-native checks it still cannot make: `git status --porcelain record/`
   and the newest mtime under record/. On 10 Sep the engine-run signal had aged out while a session
   was actively running publish.py, and the check said QUIET; both of those extra signals were
   positive. Add them to tools/night_owner.py - it is the cheapest fix in the project and it guards
   the only failure that can corrupt the record.
2. The German prep (20.4), through the full procedure, route lines first.
3. Put the three scheduling options (20.3) in front of Derek. The local job expires ~16 Sep on its
   own; do not let that be how it ends.
4. Then the growth queue as normal: the standing dig, then the top open slot of each priority line.
