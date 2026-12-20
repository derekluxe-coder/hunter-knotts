"""Insert 22.26 — short by design. See the entry's own first paragraph."""
import io

BLOCK = """\
22.26 (17 Sep, close of session - the agreed plan, and the gate firing on a
    message that contained no correction)

    DELIBERATELY SHORT. The correction being served is that this file is too
    long; a hundred lines about a two-line clarification would be the disease,
    not the cure.

    (1) STILL NOT AUTHORISED. Read this before acting on 22.24 or 22.25. His
        words were "I'm inclined to take all of your recommendations" and
        "Just making sure we're on the same page before you act." That is
        alignment on a PLAN, not permission to execute it. CONFIDENCE_POLICY
        stands, control cards stay mandatory, every gate stands. A session that
        reads the 22.24-26 block must not infer consent from enthusiasm.
    (2) THE SEQUENCING HE CONFIRMED, and it is now the plan of record: the
        fixes are made by the session that HOLDS the diagnosis, not a fresh
        window; then a NEW session does the research. REFINEMENT agreed in the
        same exchange: the new session, not the fixing session, is the one that
        should drive slot 128 to a close - because a fresh session with a short
        rulebook and no memory of today closing a slot is a real test of the
        fix, whereas the fixing session closing it with everything already in
        context proves almost nothing.
    (3) THIS GATE FIRED ON A MESSAGE CONTAINING NO CORRECTION, FOR THE THIRD
        TIME IN ONE SESSION. His fourth message was a clarifying question
        confirming a plan. corrections-gate.py keys on the COUNT of human
        messages beyond the opening prompt (its own docstring, line 8), not on
        whether anything corrective was said. 22.9, 22.10 and 22.12 each
        recorded the same false fire; with today's three, the count is high
        enough that it should be treated as a defect and not as bad luck. It
        also blocks the hand-back: the session cannot stop to ASK for the
        permission it is waiting on without first filing paperwork. Scoping it
        is part of the pending cleanup, and Derek has been told so.
    (4) AND THE CHECKPOINT HOOK ATE THE REASONING, MEASURED THIS SESSION.
        22.24's careful commit message was discarded because checkpoint.py had
        already committed NEXT_SESSION.md under the subject "checkpoint:
        NEXT_SESSION.md" before the orchestrator's own commit could run. That is
        the mechanism behind "596 of 735 commits are checkpoints and only 32
        ever touched record data": the durability layer wins the race and the
        explanation is thrown away. Also in the pending cleanup.
    (5) WHAT THE CLEANUP WILL NOT TOUCH, stated now so no later session thinks
        the standards were gutted: two independent readers, blind folders with
        neutral filenames, route written BEFORE capture (check P), never a
        member tree, never a plausible name, every citation gets its image,
        illegible recorded as illegible. Those are why this record is
        trustworthy. What is being removed is the machinery that blocks output
        WITHOUT adding trust - not the machinery that earns it.

"""

with io.open("NEXT_SESSION.md", "r", encoding="utf-8") as fh:
    text = fh.read()
assert "22.26" not in text, "22.26 already present"
lines = text.splitlines(keepends=True)
anchor = next(i for i, l in enumerate(lines) if l.startswith("## 6. Debts and ledgers"))
out = lines[:anchor] + [BLOCK] + lines[anchor:]
with io.open("NEXT_SESSION.md", "w", encoding="utf-8", newline="") as fh:
    fh.writelines(out)
print("22.26 inserted before section 6; new length:", "".join(out).count("\n") + 1)
print("non-ASCII in new text:", len([c for c in BLOCK if ord(c) > 127]))
