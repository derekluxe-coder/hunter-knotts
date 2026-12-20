"""Mark the eight DUPLICATE runs inert before anything is ingested.

WHAT HAPPENED, recorded plainly because it is my error and it is the kind that
manufactures fake corroboration if it is not caught.

scratch/_s22/stage_ident.py did `from stage import Q_ROWS, SCRIPT_PEN` to reuse
the question text. stage.py's staging loop sits at MODULE LEVEL, not under an
`if __name__ == "__main__"` guard, so the import RE-RAN THE WHOLE STAGING LOOP
and staged a second copy of all four parents targets for both readers. Twenty
runs were dispatched where twelve were intended.

WHY THEY MUST NOT BE INGESTED. Two runs of the SAME model on the SAME crop with
the SAME prompt are not two witnesses. Counting them would present one reader as
two and would break the one-vote-per-reader-per-target rule that the whole
two-family method rests on - the same defect class the project already found in
agree.py on 18 Sep, when a banned reader was being counted as an independent
family.

WHY THEY ARE KEPT ON DISK RATHER THAN DELETED. They are a free and genuinely
useful measurement OF THE RIG rather than of the document: they show how stable
each reader is on the same pixels. That reading is written into this session's
notes and is labelled a consistency probe everywhere it appears. It is never a
vote and it never resolves a disagreement.

The first-staged run of each (target, reader) pair is kept; the second is marked
here. Which one is kept was decided by STAGING ORDER, before any transcript was
read, so no answer influenced the choice.
"""
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ENGINE = os.path.join(ROOT, "scratch", "vision_test", "engine")

DUPES = [
    ("r0548_20260918_173844", "HAT385-parents", "cowork-opus"),
    ("r0549_20260918_173844", "HAT385-parents", "cowork-fable"),
    ("r0548_20260918_173845", "HUT386-parents", "cowork-opus"),
    ("r0549_20260918_173845", "HUT386-parents", "cowork-fable"),
    ("r0548_20260918_173846", "GAR387-parents", "cowork-opus"),
    ("r0549_20260918_173846", "GAR387-parents", "cowork-fable"),
    ("r0548_20260918_173847", "MCD388-parents", "cowork-opus"),
    ("r0548_20260918_173848", "MCD388-parents", "cowork-fable"),
]

TEXT = """DISCARDED 18 Sep 2026 - DO NOT ANSWER THIS RUN.

It is a DUPLICATE. Target {target}, reader {reader} - the same reader, the same
crop and the same prompt were already staged and dispatched earlier in this same
session, and that earlier run is the one vote this reader gets on this target.

CAUSE, stated so it cannot recur silently: scratch/_s22/stage_ident.py imported
scratch/_s22/stage.py to reuse its question text, and stage.py's staging loop is
at module level rather than behind an `if __name__ == "__main__"` guard, so the
import re-executed the loop and staged everything a second time.

WHY ANSWERING IT WOULD BE WORSE THAN LOSING IT: two runs of one model on one crop
are ONE witness, not two. Filing both would present a single reader as a
corroborating pair and break the one-vote-per-reader-per-target rule that the
entire two-family method depends on.

The transcript is deliberately left in place. It is used ONLY as a measurement of
how stable this reader is on these pixels - a fact about the rig, not about the
document - and it is labelled a consistency probe wherever it is cited. It is
never a vote and it never resolves a disagreement between the families.
"""

for run_id, target, reader in DUPES:
    d = os.path.join(ENGINE, run_id)
    if not os.path.isdir(d):
        print("MISSING run dir (nothing marked):", run_id)
        continue
    p = os.path.join(d, "DISCARDED.txt")
    if os.path.exists(p):
        print("already marked:", run_id)
        continue
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(TEXT.format(target=target, reader=reader))
    print("marked DISCARDED: %-30s %-16s %s" % (run_id, target, reader))
