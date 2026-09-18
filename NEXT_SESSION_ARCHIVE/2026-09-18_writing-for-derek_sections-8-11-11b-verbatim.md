# Writing for Derek — sections 8, 11 and 11b of NEXT_SESSION.md, verbatim

Archived 18 Sep 2026. These three sections each taught the same lesson with
different evidence, and together ran to 155 lines of a file that had just been
cut from 2,329 to 222 because its length was measured as a cause of the stall.
They are consolidated into a single section 8 in the live file. NOTHING HERE IS
DELETED - the evidence in each is real and worth reading if you want the history
of how the lesson was learned, request by request.

---

## 8. HOW TO WRITE FOR DEREK — a standing correction, 17 Sep

He asked for plain English **three times in one session**: "explain in plain
English, kindly", then "I'm still confused. What is happening right now,
friend?", then "Please explain all of this to me simply and plain english
without skipping anything." Three requests is not a preference, it is a defect
report about how this project communicates.

**The rule:** plain English. Define every term the first time — "slot", "control
card", "the gates" mean nothing to a reader who did not build them. Short
sentences. Lead with the answer. Say what it means for the tree, not what the
tool did. Never skip the bad news, and never pad the good news.

**And this is not separate from the bloat — it IS the bloat.** The same habit
that produced a 2,329-line operating file and 1,988 lines of notes-about-notes
produces paragraphs Derek has to decode. If a finding cannot be said plainly it
is probably not understood yet. Write the short version first; if the long
version is needed, it goes in the archive.

**What he measures.** Not activity, not gates passed, not tokens spent: whether
the chart moved. "The only thing that matters is completing the project."
Report closures first, blockers second, machinery last or not at all.

**Say the honest bottom line out loud.** On 17 Sep the machinery was fixed and
ZERO slots closed, and he was told exactly that in those words. A green board is
not a finished job. He can act on bad news; he cannot act on a clean-looking
report that hides it.

**The gate that fired to record this was RIGHT.** The same session had just
narrowed the corrections gate so questions and one-word answers no longer
trigger it (3 of his 6 messages now count, down from 6 of 6). This message
counted, correctly, because it was a real catch. That is the fix working, not
over-suppressing.


---

## 11. THE PLAIN-ENGLISH RULE DID NOT TAKE — 17 Sep, fourth request

**He asked a fourth time:** *"Explain everything you just said in very basic,
plain english without skipping any of the material."*

Section 9 above was written earlier the same evening, after his third request. It
says: define every term, short sentences, lead with the answer. **Then the very
next report I wrote was dense enough that he had to ask again.** So the rule was
recorded and not followed, which makes it worth more than a rule - it is
evidence about how this failure actually happens.

**What went wrong, concretely.** I wrote the report for someone who had been in
the room all day. It used "check Q", "tier B", "dangling pointer", "band",
"slot", "gate" with no explanation, packed three clauses into every sentence, and
led with mechanism instead of consequence. Each sentence was true. The whole
thing was unreadable to the person it was for.

**THE OPERATIONAL RULE, which is stronger than "write plainly":**
WRITE THE PLAIN VERSION FIRST, AND SEND THAT ONE. Do not draft the technical
version and then translate on request - translation on request means he has
already had to ask. Before sending any report, take every term a stranger would
not know and either define it in the sentence or delete it. If a sentence has
three clauses, make it three sentences. Say what it means for the tree before
saying what the tool did.

**A useful test that costs nothing:** would this paragraph make sense to someone
who has never opened this repository? If no, it is not finished. He is the reader
- not the archive, not the next session, not me.


---

## 11b. HIS CONFUSION IS A BUG DETECTOR, NOT A COMMUNICATION PROBLEM — 17 Sep, fifth and sixth requests

**This is the most useful thing learned today. Read it before section 8.**

He said it twice more, after section 11 was already written:

> *"You said 'Give it about 45 minutes first, or just tell it the recent file
> activity was my own publishing run.' — I don't know what that means."*

> *"You said '10 engine runs pending over 4 hours — transcripts owed.' … I have
> no idea what that means."*

Six requests for plain English in one day. Sections 8, 9 and 11 all already said
"write plainly", and it kept happening, so **"try harder to write plainly" is a
failed prescription and must be replaced by a mechanical one.**

**THE SHARED MECHANISM, which is narrower than section 11 guessed.** Both times I
did not write dense prose. I **pasted a tool's own output into a sentence
addressed to him** and let the machine's phrasing stand as English. "Give it
about 45 minutes" is the night-owner window. "10 engine run(s) pending >4h —
transcripts owed" is a literal `daily_check` warning line. Both are fine as
machine output and both are meaningless to a reader who is not holding the
source file.

**THE RULE:** NEVER QUOTE A TOOL'S OUTPUT TO HIM WITHOUT TRANSLATING IT IN THE
SAME BREATH. If a sentence contains a gate name, a check letter, a count from a
warning line, an id, or a window in minutes, it is machine output wearing a
sentence's clothes. Translate it or cut it. A status line is evidence *for me*;
it is never a report *to him*.

**AND THE PART THAT ACTUALLY MATTERS — BOTH TIMES HIS CONFUSION WAS POINTING AT
A REAL DEFECT, NOT AT MY WORDING.**

* *"I don't know what that means"* about the 45 minutes → the one-writer check
  could not tell a live second writer from a session that had just finished, so
  every productive session locked the next one out. Recorded as a defect three
  times and never fixed. Result: `night_owner.py --close`.
* *"I have no idea what that means"* about the ten owed transcripts → **eight of
  the ten were deliberately abandoned folders** the daily check was never taught
  to skip (one of their own notes says the marker "exists so daily_check stops
  counting this folder as a stale pending run" — never wired up). Underneath it:
  the engine's `answer` path would happily file a run whose folder says *"Do NOT
  answer this run"*, and one such folder **still had a finished transcript in
  it** — a control patch had handed the reader the answer, and that vote would
  have counted toward two-family agreement.

Neither was a writing problem. **In both cases the correct response to "I don't
understand that sentence" was to go read the thing the sentence described, and
in both cases there was a bug at the bottom of it.** The jargon was not merely
unclear — it was *concealing* something, because I had accepted a machine's
summary without checking whether the summary was true.

**SO THE OPERATIONAL ORDER IS:** when he says he does not understand something,
do not re-word it. **Go and verify the underlying claim first.** If it survives
verification, then explain it plainly; if it does not, fix it and say what was
wrong. Treat every "what does that mean?" as an unexamined assertion of mine that
has just been flagged — because twice in one evening, that is exactly what it
was. His catches must never need catching twice; this one needed catching twice
already, which is why it is written as a procedure and not as an aspiration.

### Weighed against the standing order and the gates

The hook requires every correction be weighed, and that **where a correction
conflicts with the gates, the gates win.** Three of today's fixes came out of
these two catches and two of them touch gate behaviour, so they are recorded
here with their reasoning and their residual risk.

1. **`night_owner.py --close` vs NEVER-LIST RULE 5** ("never let two sessions
   write record/ at once — ACTIVE means stop, touch nothing"). **NO CONFLICT, and
   rule 5 is untouched.** ACTIVE still means stop. What changed is that the check
   now distinguishes a *finished* session from a *live* one, which is what it
   always claimed to do and never did. It cannot be used to silence a real
   collision: a crashed or still-running session never reaches its last act and
   still reports ACTIVE, and a session that closes and then keeps editing makes
   its own record/ touch newer than the marker, which fires the gate again.
   Break-tested 15 ways. **If you see ACTIVE, rule 5 applies in full — believe it.**
2. **The engine's new refusal STRENGTHENS the gates** and conflicts with nothing.
   It closes a contamination channel that the blind two-family protocol exists to
   prevent, and it aligns the `answer` path with `certify.py`, which already
   honoured those markers. Verified in both directions: a marked run refuses with
   exit 2, an unmarked run still passes through to its own honest failure.
3. **The `daily_check` filter makes a warning quieter, so it earns scrutiny.**
   RESIDUAL RISK, recorded honestly: **anyone can now silence a genuinely owed
   run by dropping a `DISCARDED.txt` into its folder.** Three things hold it
   honest — inert folders are *counted and displayed* (`3 stale pending runs
   (7 inert, marked discarded/superseded)`), never hidden; the markers are
   tracked in git, so silencing one is a visible, attributable commit; and the
   `answer` path now reads the same markers, so marking a folder *forfeits* the
   run rather than merely hiding it. **Do not write one of these markers to make
   a number go down.** Write it only when the run is genuinely dead, and say why
   in the file.

