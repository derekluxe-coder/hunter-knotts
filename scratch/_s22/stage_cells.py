"""Re-ask the two 1906 parent names with the NEW EVIDENCE rule 26c allows.

WHY THIS IS NOT A RE-ROLL. Rule 26c permits a re-ask only on NEW EVIDENCE - a
sharper crop or same-page exemplars - and never on disappointment with the first
answer. Both are supplied here and neither existed on the first pass:

  SHARPER CROPS. The first pass showed each reader the whole five-row parents
  band at 2x. These targets are ONE FIELD each at 4x, so a name that occupied
  about 400 px on screen now occupies about 3400.

  SAME-PAGE, SAME-HAND EXEMPLARS. The disputed surname appears a SECOND time on
  each certificate, in the same clerk's hand, on the informant line - "Geo
  [surname]" at the foot of the page. Each is staged as its own blind target. No
  reader is told the two cells are related, or that any cell matters more than
  another; the comparison is the orchestrator's to make afterwards from what two
  independent families report about the letterforms.

THE QUESTION ASKS FOR SHAPES, NOT JUST LETTERS. It requires a description of how
each capital is formed. That is what makes cross-cell comparison possible while
keeping every single reading blind - a reader describing a loop has no idea it
will be set beside another cell's loop.

UNCONTROLLED, and recorded as such: the control-delivery defect is not fixed yet
(that repair comes after the document work, on Derek's instruction), so a staged
control would only void these runs as it voided eight earlier today.
"""
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MEDIA = os.path.join(ROOT, "deploy", "main", "media")

IMG = {
    "386": os.path.join(MEDIA, "386_1906_death_certificate_Delaware_Co_Harrison_Twp_rec268.jpg"),
    "387": os.path.join(MEDIA, "387_1906_death_certificate_Delaware_Co_Harrison_Twp_rec269.jpg"),
}

Q_CELL = (
    "This is a SINGLE LINE cut from a printed form. At the left is the form's own "
    "printed label, which may be partly cut off. To the right of it is ONE entry "
    "written in afterwards by hand. "
    "FIRST give the printed label exactly as printed. "
    "THEN transcribe the handwritten entry LETTER BY LETTER, in order, saying "
    "which letter you read at each position. Where a letter will not resolve, give "
    "the alternatives you can actually see in the ink, written like C[r?]o[o?]d, "
    "and do NOT pick between them to make a word you recognise - an unresolved "
    "letter is a finding. "
    "THEN, separately and in plain terms, describe the SHAPE of the first letter "
    "of each word: how the stroke starts, whether it loops, whether it is crossed "
    "or closed, where it finishes. For example: 'a tall loop open at the left, "
    "crossed low, finishing with a downstroke below the line'. Describe what is on "
    "the paper, not what letter you think it is. "
    "Also state how many separate words the entry contains. "
    "If the line is cut off at any edge, say which."
)

SCRIPT = ("one line of an American county certificate form of 1906, a printed "
          "label with an entry filled in by hand in cursive pen, photographed "
          "from microfilm")

TARGETS = [
    ("HUT386-father-cell",    "386", "1250,1725,800,120"),
    ("HUT386-mother-cell",    "386", "1300,1925,820,145"),
    ("HUT386-informant-cell", "386", "1270,2440,850,150"),
    ("GAR387-father-cell",    "387", "1230,1720,870,130"),
    ("GAR387-mother-cell",    "387", "1300,1950,900,165"),
    ("GAR387-informant-cell", "387", "1270,2440,850,150"),
]


def main():
    staged = []
    for tid, img, region in TARGETS:
        for reader in ["cowork-opus", "cowork-fable"]:
            cmd = [sys.executable, os.path.join(ROOT, "tools", "reading_engine.py"), "ask",
                   "--id", tid, "--image", IMG[img], "--region", region,
                   "--scale", "4", "--pad", "20",
                   "--question", Q_CELL, "--script", SCRIPT, "--reader", reader]
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
            out = (r.stdout or "") + (r.stderr or "")
            rid = ""
            for line in out.splitlines():
                if line.strip().startswith("PENDING"):
                    rid = line.strip().split()[-1]
            print("%-24s %-13s rc=%d %s" % (tid, reader, r.returncode, rid))
            if r.returncode != 0:
                for ln in out.splitlines()[-4:]:
                    if ln.strip():
                        print("      !", ln.strip()[:140])
            else:
                staged.append(rid)
    print("\nstaged", len(staged))


if __name__ == "__main__":
    main()
