#!/usr/bin/env python3
"""Stage the blind reads that certify the surname block on the five index pages.

Two question shapes, both written so the crop alone answers them and neither
names the surname being certified (a question that names its target is the
contamination channel the blind folder exists to close):

  ROWS  - a band of the table wide enough to hold the name column and the
          book/page pairs beside it. Every row is transcribed, not a chosen
          one, so the reader cannot tell which row the record cares about.
  CHAIN - one book/page column pair, cut so it runs from a line that carries
          an explicit book letter down past the lines that carry ditto marks.
          The reader is told NOT to resolve a ditto. Resolving it is the
          record's job, and a reader that resolves it has destroyed the very
          evidence the crop was cut to preserve - which is how the cite that
          is already known to be wrong got written.

Crop widths are held at or under ~1560 px and padding at 20 px so the reader
sees the page at native resolution; the default 35%-of-short-side pad would
have widened a 1520 px band to 2136 and shown it at 73% of native.
"""
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MEDIA = os.path.join(ROOT, "deploy", "main", "media")

PAGE = {
    "346": "346_Jessamine_KY_General_Index_Wills_H_p1_frame038_Hunter_Henry.jpg",
    "347": "347_Jessamine_KY_General_Index_Wills_H_p2_frame039_Hunter_John_F.jpg",
    "348": "348_Jessamine_KY_General_Index_Wills_H_p3_frame040_Hunter_Jno_Saml.jpg",
    "349": "349_Jessamine_KY_General_Index_Wills_H_p4_frame041_Hunter_Nathl_Moses.jpg",
    "350": "350_Jessamine_KY_General_Index_Wills_H_p5_frame042_Hunter_JtoL.jpg",
}

SCRIPT = ("a typewritten 20th-century county-court index book, ruled into "
          "columns and photographed from microfilm")

Q_ROWS = (
    "This is a band cut from a ruled index table. The wide column on the left "
    "holds a name. To its right are repeated pairs of narrow columns; each "
    "pair is a BOOK column followed by a PAGE column. "
    "Transcribe EVERY row you can see, top to bottom, including rows whose "
    "cells are all empty. For each row give: the name exactly as typed, then, "
    "left to right, each book/page pair as BOOK=<what is in the book cell> "
    "PAGE=<what is in the page cell>. For the book cell write the letter if a "
    "letter is typed (say whether it is upper or lower case), write DITTO if a "
    "ditto mark is typed, and write BLANK if the cell is empty. For the page "
    "cell write the number exactly as typed, or BLANK. "
    "If one cell holds two stacked entries, give both, upper line first. "
    "Do not expand, interpret or correct anything. Report only what is typed, "
    "and say plainly of any character you cannot resolve that you cannot "
    "resolve it."
)

Q_CHAIN = (
    "This is one narrow column-pair cut from a ruled index table: a BOOK "
    "column on the left and a PAGE column on the right. "
    "Read every line top to bottom, in order, including blank lines. For each "
    "line report BOOK=<what is in the left cell> PAGE=<what is in the right "
    "cell>. For the book cell write the letter if a letter is typed and say "
    "whether it is upper or lower case; write DITTO if a ditto mark is typed; "
    "write BLANK if the cell is empty. "
    "If one line holds two stacked entries, give both, upper line first. "
    "DO NOT resolve, expand or guess what a ditto mark stands for - report it "
    "as a ditto. Say plainly of any character you cannot resolve that you "
    "cannot resolve it."
)

# (target id, page, region, scale, question)
TARGETS = [
    # --- page 4: the page whose recorded cite is already known to be wrong ---
    ("gi349-rows-a",  "349", "700,1250,1520,880",  1, Q_ROWS),
    ("gi349-rows-b",  "349", "700,2100,1520,940",  1, Q_ROWS),
    ("gi349-right-a", "349", "1950,1250,950,880",  1, Q_ROWS),
    ("gi349-right-b", "349", "1950,2100,950,940",  1, Q_ROWS),
    ("gi349-chain-1", "349", "2880,780,320,1000",  2, Q_CHAIN),
    ("gi349-chain-2", "349", "3800,1150,340,1000", 2, Q_CHAIN),
    # --- page 1 ---
    ("gi346-rows-a",  "346", "640,700,1420,820",   1, Q_ROWS),
    ("gi346-right-a", "346", "1900,700,900,820",   1, Q_ROWS),
    # --- page 2 ---
    ("gi347-rows-a",  "347", "720,2900,1460,1000", 1, Q_ROWS),
    ("gi347-right-a", "347", "1950,2900,950,1000", 1, Q_ROWS),
    # --- page 3 ---
    ("gi348-rows-a",  "348", "680,2050,1480,1300", 1, Q_ROWS),
    ("gi348-right-a", "348", "1950,2050,950,1300", 1, Q_ROWS),
    # --- page 5 ---
    ("gi350-rows-a",  "350", "680,620,1480,1300",  1, Q_ROWS),
    ("gi350-right-a", "350", "1950,620,950,1300",  1, Q_ROWS),
    ("gi350-rows-c",  "350", "680,3200,1480,560",  1, Q_ROWS),
    ("gi350-right-c", "350", "1950,3200,950,560",  1, Q_ROWS),
]

READERS = ("cowork-opus", "cowork-fable")


def main():
    staged = []
    for tid, page, region, scale, question in TARGETS:
        for reader in READERS:
            cmd = [sys.executable, os.path.join(ROOT, "tools", "reading_engine.py"),
                   "ask", "--id", tid,
                   "--image", os.path.join(MEDIA, PAGE[page]),
                   "--region", region, "--scale", str(scale), "--pad", "20",
                   "--question", question, "--script", SCRIPT,
                   "--reader", reader]
            p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
            line = (p.stdout or "").strip().splitlines()
            head = line[0] if line else (p.stderr or "").strip()[:200]
            print("%-16s %-13s %s" % (tid, reader, head))
            if head.startswith("PENDING"):
                staged.append(head.split()[1])
    out = os.path.join(ROOT, "scratch", "_s21", "staged_runs.txt")
    open(out, "w").write("\n".join(staged) + "\n")
    print("\nSTAGED %d runs -> %s" % (len(staged), out))


if __name__ == "__main__":
    main()
