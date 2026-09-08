# -*- coding: utf-8 -*-
import io, os
p = r"C:\Users\derek\hunter-knotts\NEXT_SESSION.md"
t = io.open(p, encoding="utf-8").read()
OLD_HEAD = "### THE WILL DOES NOT SAY \"SON\", AND THAT IS THE FINDING"
assert OLD_HEAD in t, "section 14 heading not found"
i = t.index(OLD_HEAD)
j = t.index("### THE ROUTE THAT COMES OUT OF IT", i)
NEW = '''### THE WILL'S DISPUTED WORD - WHAT I GOT WRONG, AND THE CHECK THAT CAME OUT OF IT
FIRST WRITTEN, AND WRONG: "four independent strong readers over two rounds read the word before
'Saml Hunter' as 'Law' or 'saw' and every one of them affirmatively excluded 'son'." That exclusion
is WITHDRAWN. Not one of those four readers had been shown a single example of this clerk writing
the word. They excluded their own model of a terminal n, not the word.
DEREK PUSHED - "you gave up" - and the obvious next move, never made, was made: an exemplar hunt on
the FACING OPENING. Benjamine Mitchell's will, Will Book G pp. 524-525 (frame 643), same December
1848 court, same clerk, holds SIX standalone instances of "son", three of them immediately before a
capital letter and one isolated at the start of a line. Round 3, with those in front of the readers:
  - cowork-opus, given the p.525 instance as an UNLABELLED control, transcribed BOTH the control and
    the target as the same word - it read the known "son" as "Law" as well - and also turned
    "Mitchell" into "Hitchell". Its model of this hand is not calibrated, and it says outright that
    the target and a known "son" are indistinguishable.
  - cowork-fable, shown the isolated instance and the p.524 instance beside the target, read both
    exemplars CORRECTLY ("son", "my son William J Mitchell") and then measured the target's terminal
    at 23 percent below the x-height line against 78 and 90 percent for the exemplars' terminal n -
    one whole extra stroke - and reads the target "sow".
So: one reader cannot tell the target from a known "son"; the other reads the exemplars correctly and
measures a difference. THE WORD DOES NOT RESOLVE ON THE INK. Nothing is claimed from it either way -
no parent-child link is taken, and none is refused. What matters is that the question does not need
the word: see the route below.

### CHECK T - NO DISPUTE WITHOUT AN EXHAUSTION RECORD (new, live, fixture-proven)
The failure was not the reading. It was stopping. A dispute was recorded, written up as a finding and
handed on while the search that would have settled it had never been run - and the gates said nothing,
because every gate in this record polices what may be CLAIMED and none of them police whether the work
is finished. That gap is now closed. rules/checks/check_exhaustion.py refuses to publish any reading
after the media cutoff whose text or note carries a dispute marker unless it also carries an
`exhausted` block with three non-empty fields:
    same_hand_search   which other pages in the SAME HAND were searched, and what was found.
                       "No exemplar exists" is a legal answer. Not having looked is not.
    second_instance    whether the same word occurs elsewhere in THIS document, and what it shows.
    independent_route  the route that settles the underlying question WITHOUT the disputed word.
Fixture-proven in rules_gate.py (fires on a missing block and on an empty field, ignores pre-cutoff
readings and undisputed ones), live in publish.py, registered as T-EXHAUSTION in record/rules.json.
All seven disputed readings in the record now carry the block, written retrospectively; three of them
turned out to have real exemplar evidence nobody had written down.

'''
t = t[:i] + NEW + t[j:]
io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("section 14 corrected,", os.path.getsize(p), "bytes")
