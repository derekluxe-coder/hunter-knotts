"""Insert 22.25 into section 5, and a short POINTER at the top of the file.

The pointer exists because the forecast measured that 22.24 is unreachable in
practice: it sits at line 2106 of 2153 and neither force-injected file mentions
it. Without a pointer the correction would need catching twice, which is the
one thing the corrections gate exists to prevent. No rule, policy or gate is
touched here.
"""
import io

POINTER = """\
>> BEFORE YOU ACT ON ANYTHING BELOW, READ 22.24 AND 22.25 AT THE END OF SECTION 5.
>> They were written 17 Sep and they change WHERE the work should go and WHY the
>> chart stopped growing. Measured there: the chart grew for seven days, the
>> reliability machinery was built on 11 Sep, and record/events.json has not
>> changed since. Two structural fixes are PROPOSED AND AWAITING DEREK'S WORD
>> (a graded-conclusion closure state; optional control cards) - until he says
>> yes, CONFIDENCE_POLICY and every gate stand exactly as written below. The
>> standing dig's county is also wrong: the bond it hunts is already held and
>> says MADISON. Do not start the Jessamine hour before reading those entries.

"""

BLOCK = """\
22.25 (17 Sep, later still - the forecast Derek asked for BEFORE authorising)

    DEREK'S INPUT, and the first half must not be misread by a later session:
    "I'm inclined to take all of your recommendations. Before you MAKE the
    recommended fixes, what can I expect to happen when I run a new session in a
    new window? Again, explain in plain English, kindly."
    THAT IS AN INCLINATION, NOT AN AUTHORISATION. Nothing in 22.24(1) or
    22.24(2) is approved. CONFIDENCE_POLICY is unchanged, control cards remain
    mandatory, and NO SESSION MAY ACT AS THOUGH EITHER HAD BEEN RELAXED. He
    asked for the forecast BEFORE the change - his standing pattern and the
    correct order. A session that proposes a change should expect to be asked
    what it will feel like before it is allowed to make it, and should answer
    with measurements rather than reassurance.

    (1) *** THE FORECAST FOUND THAT 22.24 IS ITSELF UNREACHABLE, WHICH IS THE
        SAME FAILURE THIS PROJECT KEEPS MAKING: WRITING IMPORTANT THINGS WHERE
        NOBODY READS THEM. *** Measured: 22.24 sits at line 2106 of 2153, and
        the ONLY files force-injected into every session are .claude/PIN.md (13
        lines) and CLAUDE.md (53 lines). grep finds ZERO mentions of it in
        either. A session that reads the top of this file and begins work -
        which is exactly what the file's own first line invites - starts the day
        believing the OLD picture: that Jessamine is the right county, that
        control cards are mandatory, that PROBABLE can never extend the chart.
        The catch would have needed catching twice.
        ACTED ON, minimally, and only inside the gate's own order to write here:
        a POINTER now sits at the top of this file, above section 0. No rule, no
        policy and no gate was touched. Putting the live state into PIN.md and
        CLAUDE.md - the two files a session cannot miss - is the right fix and
        is part of the PENDING authorisation, not a session's call.
    (2) THE START-UP COST, MEASURED: CLAUDE.md + NEXT_SESSION.md + RESUME.md +
        PIN.md = 194 KB, about 49,700 tokens read before the first search -
        roughly a third of a comfortable working context spent before any work
        begins. On top of that, publish.py must report READY before research, at
        8-14 minutes a run.
    (3) FORECAST GIVEN FOR AN UNCHANGED NEW WINDOW, recorded so it can be
        checked against what actually happens: another negative or another
        capture, ZERO slots closed, and a few hundred more lines of notes about
        notes. If a session reads this and that is NOT what happened, say so -
        a wrong forecast is worth more than a vague one.
    (4) THE ACCURACY TRADE WAS PUT TO HIM PLAINLY BEFORE HE DECIDED, and is
        recorded so whoever implements it knows what was knowingly accepted.
        Graded conclusions move the chart from "essentially impossible to be
        wrong" to the ordinary professional standard: a provisional ancestor MAY
        later prove wrong, shown in a distinct colour, with the argument and the
        excluded alternatives written down, and reversible. Optional control
        cards make a misread slightly more likely; two independent readers,
        verbatim disagreement and an eye tiebreak on the image remain. Items 3,
        4 and 5 - short rulebook, one gate run per session, drive slot 128 to a
        close - carry NO accuracy risk and cost nothing.
    (5) RECOMMENDED AND NOT DONE: make the fixes in the session that HOLDS the
        diagnosis rather than a fresh window, because a new session would spend
        ~50k tokens rediscovering it and would probably never reach line 2106.
        Stated so that if a fresh window does end up doing the work, it knows to
        read 22.24 and 22.25 FIRST.

"""

with io.open("NEXT_SESSION.md", "r", encoding="utf-8") as fh:
    text = fh.read()
assert "22.25" not in text, "22.25 already present"
assert ">> BEFORE YOU ACT ON ANYTHING BELOW" not in text, "pointer already present"

lines = text.splitlines(keepends=True)

# pointer goes above section 0
anchor0 = next(i for i, l in enumerate(lines) if l.startswith("## 0. THE STANDING ORDER"))
# 22.25 goes at the end of section 5, before section 6
anchor6 = next(i for i, l in enumerate(lines) if l.startswith("## 6. Debts and ledgers"))

out = (lines[:anchor0] + [POINTER] + lines[anchor0:anchor6]
       + [BLOCK] + lines[anchor6:])
with io.open("NEXT_SESSION.md", "w", encoding="utf-8", newline="") as fh:
    fh.writelines(out)

joined = "".join(out)
print("pointer inserted above section 0 at line", anchor0 + 1)
print("22.25 inserted before section 6")
print("file lines:", joined.count("\n") + 1)
bad = [c for c in POINTER + BLOCK if ord(c) > 127]
print("non-ASCII in new text:", len(bad))
