"""Collapse four sections that teach the same lesson into one, and add the
seventh instance of it.

WHY THIS IS THE RIGHT RESPONSE AND NOT A DODGE. Derek's original complaint on
17 Sep was bloat: 2,329 lines of operating file measured as a direct cause of
the project stalling. It was cut to 222. Two days later it is 790, and 155 of
those lines - sections 8, 11 and 11b - are the SAME instruction ("write plainly")
restated three times with fresh evidence each time. Appending a fourth telling
would be reproducing the exact failure the file was cut to fix. A rule that
needs four sections is not better enforced; it is just harder to find.

Nothing is lost: the three sections are written verbatim to
NEXT_SESSION_ARCHIVE/ first, and the consolidated section points at them.
"""
import io
import os
import re

SRC = "NEXT_SESSION.md"
ARCH = os.path.join("NEXT_SESSION_ARCHIVE",
                    "2026-09-18_writing-for-derek_sections-8-11-11b-verbatim.md")

text = io.open(SRC, encoding="utf-8").read()
lines = text.splitlines(keepends=True)

heads = [(i, l) for i, l in enumerate(lines) if l.startswith("## ")]


def span(prefix):
    for k, (i, l) in enumerate(heads):
        if l.startswith(prefix):
            end = heads[k + 1][0] if k + 1 < len(heads) else len(lines)
            return i, end
    raise SystemExit(f"section not found: {prefix}")


s8 = span("## 8.")
s11 = span("## 11.")
s11b = span("## 11b.")

# ---- archive the three verbatim, before touching anything
os.makedirs(os.path.dirname(ARCH), exist_ok=True)
io.open(ARCH, "w", encoding="utf-8", newline="").write(
    "# Writing for Derek — sections 8, 11 and 11b of NEXT_SESSION.md, verbatim\n\n"
    "Archived 18 Sep 2026. These three sections each taught the same lesson with\n"
    "different evidence, and together ran to 155 lines of a file that had just been\n"
    "cut from 2,329 to 222 because its length was measured as a cause of the stall.\n"
    "They are consolidated into a single section 8 in the live file. NOTHING HERE IS\n"
    "DELETED - the evidence in each is real and worth reading if you want the history\n"
    "of how the lesson was learned, request by request.\n\n"
    "---\n\n"
    + "".join(lines[s8[0]:s8[1]])
    + "\n---\n\n"
    + "".join(lines[s11[0]:s11[1]])
    + "\n---\n\n"
    + "".join(lines[s11b[0]:s11b[1]])
)
print(f"archived {s8[1]-s8[0]} + {s11[1]-s11[0]} + {s11b[1]-s11b[0]} lines -> {ARCH}")

NEW8 = '''## 8. HOW TO REPORT TO DEREK — seven requests, one rule, 18 Sep

**HE HAS ASKED SEVEN TIMES IN TWO DAYS** for the same thing in plain English.
Sections 8, 11 and 11b each recorded this lesson separately, with fresh evidence,
and it kept happening — so it is a STABLE PATTERN, not a slip, and a fourth
telling would just be more of the bloat this file was cut to fix. All three are
preserved verbatim in `NEXT_SESSION_ARCHIVE/2026-09-18_writing-for-derek_sections-8-11-11b-verbatim.md`.

**THE RULE. WRITE THE PLAIN VERSION FIRST AND SEND THAT ONE.** Not a plain
summary on top of a technical report — the plain version *is* the report.
Translating on request means he has already had to ask.

Three mechanical tests, all cheap:
1. **Every term is defined in the sentence that first uses it, or it does not
   appear.** This is where the 18 Sep report still failed even though it had no
   raw tool output in it: "engine read", "two-reader rule", "graded conclusion",
   "the ledger", "confirmed" are PROJECT VOCABULARY he never signed up for. Fluent
   prose full of house jargon reads as clearly to its author as it does opaquely
   to him.
2. **Never quote a tool's output without translating it in the same breath.** A
   gate name, a check letter, a count lifted off a warning line, an id, a window
   in minutes — that is machine output wearing a sentence's clothes. It caused
   two of the seven requests ("give it 45 minutes", "10 engine runs pending").
3. **Would a stranger understand this paragraph?** If no, it is not finished. He
   is the reader — not the archive, not the next session, not you.

**"ALL OF YOUR FINDINGS" MEANS CONSOLIDATE.** The seventh request came after
findings had been dribbled out across four separate messages. Even if each was
clear, he had no single place to see the whole picture. **End substantive work
with ONE complete list, in one message, in plain words.**

**AND THE MOST USEFUL THING LEARNED — HIS CONFUSION IS A BUG DETECTOR, NOT A
COMMUNICATION PROBLEM.** Twice, going to check a sentence he did not understand
found a real defect underneath it:
* *"I don't know what that means"* about a 45-minute wait → the one-writer check
  could not tell a live second writer from a session that had just finished, so
  every productive session locked out the next one. A defect recorded three times
  and never fixed.
* *"I have no idea what that means"* about ten owed transcripts → eight were
  deliberately abandoned folders the daily check was never taught to skip, and
  underneath that, the engine would file an answer from a run whose own folder
  says *do not answer this run*, with a finished transcript already sitting in it.

**SO WHEN HE SAYS HE DOES NOT UNDERSTAND, DO NOT RE-WORD IT. GO VERIFY THE
UNDERLYING CLAIM FIRST.** Twice in one evening that was an unexamined assertion
of yours being flagged. If it survives verification, then explain it plainly; if
it does not, fix it and say what was wrong.

**WEIGHED AGAINST THE GATES:** none of this conflicts with any gate or with the
record's rules. Plain language changes how work is REPORTED, never what clears a
gate. A slot still closes only through `tools/queue_ledger.py` with a validated
id, and a simpler sentence never lowers that bar.

'''

out = lines[:]
# replace 11b first (highest line numbers) so earlier indices stay valid
out[s11b[0]:s11b[1]] = []
out[s11[0]:s11[1]] = []
out[s8[0]:s8[1]] = [NEW8]
io.open(SRC, "w", encoding="utf-8", newline="").write("".join(out))
print(f"{SRC}: {len(lines)} -> {len(''.join(out).splitlines())} lines")
