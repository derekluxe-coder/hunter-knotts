"""Re-stage the four VOIDED targets, uncontrolled.

WHY THEY VOIDED, diagnosed rather than re-rolled. Eight runs came back VOID on
control failure. The readers did not fail the control - THEY WERE NEVER SHOWN IT.
`tools/reader_isolation.py` takes a single `--image`, so the dispatch handed each
reader only the target crop t1.jpg; the control c1.jpg stayed in the run folder.
Every reader said so unprompted ("no control paths were supplied"), which is
correct behaviour and is what makes the diagnosis certain rather than probable.

This is a KNOWN, ALREADY-RECORDED defect: NEXT_SESSION.md notes that
sh1848-will-relword "carries FOUR control cards, and reader_isolation.py takes a
single --image, so the dispatch path for a controlled multi-image run does not
exist yet." Today it cost eight runs, which is the first time it has been
measured rather than described.

THE WORKAROUND, and why it is legitimate rather than convenient: control cards
became OPTIONAL on 17 Sep 2026 on Derek's word, after control-card failures were
measured as the largest single source of halts. A control-free run is recorded
`uncontrolled=true` and the engine prints UNCONTROLLED READ - accepted, never
invisible. Everything else is unchanged: two required reader families, blind
folders, one vote per reader, disagreements recorded verbatim and never averaged.

NOT DONE HERE, and named so it is not mistaken for done: reader_isolation.py is
NOT being fixed in this session. Rebuilding tooling mid-research is what the
operating file's rule 14 forbids, and this session's job is documents. The fix is
small and it is written up in the hand-off as the highest-value tooling item.
"""
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MEDIA = os.path.join(ROOT, "deploy", "main", "media")

Q_ROWS = (
    "This is a band cut from a printed certificate form. Each row has the form's "
    "own PRINTED label at the left and, to the right of it, an entry filled in "
    "afterwards. "
    "Transcribe EVERY row you can see, top to bottom, in order, including rows "
    "whose entry line is empty. For each row give: LABEL=<the printed label "
    "exactly as printed> ENTRY=<the filled-in entry exactly as it appears>. "
    "Write ENTRY=BLANK if nothing is filled in on that line. "
    "Do not expand an abbreviation, do not correct a spelling, do not tidy a "
    "name, and do not supply anything that is not on the page. "
    "Where you cannot resolve a character, say so letter by letter and give the "
    "alternatives you can actually see, like this: C[r?]o[o?]d. Do not choose "
    "between alternatives to make a word look like a word you recognise. "
    "If any part of the band is cut off at an edge, say which."
)

SCRIPT_PEN = ("an American county certificate form of the 1900s-1920s, printed "
              "labels with entries filled in by hand in cursive pen, photographed "
              "from microfilm")

IMG = {
    "386": os.path.join(MEDIA, "386_1906_death_certificate_Delaware_Co_Harrison_Twp_rec268.jpg"),
    "387": os.path.join(MEDIA, "387_1906_death_certificate_Delaware_Co_Harrison_Twp_rec269.jpg"),
}

NEW_EVIDENCE = (
    "The four prior runs on this target were VOIDED on control failure, and the "
    "cause is measured rather than assumed: reader_isolation.py takes a single "
    "--image, so the control crop was never delivered to either reader and both "
    "reported unprompted that no control images were supplied. The readers did "
    "not fail a control; they were never shown one. Re-asked UNCONTROLLED, which "
    "record/policy.json has permitted since 17 Sep 2026 and which the engine "
    "records as uncontrolled=true. This is not a re-ask prompted by "
    "disappointment with an answer - no answer is being replaced."
)

TARGETS = [
    {"id": "HUT386-parents", "img": "386", "region": "880,1650,1330,620", "scale": "2"},
    {"id": "HUT386-ident", "img": "386", "region": "830,585,2520,890", "scale": "2"},
    {"id": "GAR387-parents", "img": "387", "region": "880,1650,1330,620", "scale": "2"},
    {"id": "GAR387-ident", "img": "387", "region": "830,585,2520,890", "scale": "2"},
]


def main():
    staged = []
    for t in TARGETS:
        for reader in ["cowork-opus", "cowork-fable"]:
            cmd = [sys.executable, os.path.join(ROOT, "tools", "reading_engine.py"), "ask",
                   "--id", t["id"], "--image", IMG[t["img"]], "--region", t["region"],
                   "--scale", t["scale"], "--pad", "20",
                   "--question", Q_ROWS, "--script", SCRIPT_PEN, "--reader", reader,
                   "--new-evidence", NEW_EVIDENCE]
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
            out = (r.stdout or "") + (r.stderr or "")
            run_id = ""
            for line in out.splitlines():
                if line.strip().startswith("PENDING"):
                    run_id = line.strip().split()[-1]
            print("%-16s %-13s rc=%d  %s" % (t["id"], reader, r.returncode, run_id))
            if r.returncode != 0:
                for line in out.splitlines()[-5:]:
                    if line.strip():
                        print("      !", line.strip()[:150])
            else:
                staged.append(run_id)
    print("\nstaged:", len(staged))
    with open(os.path.join(ROOT, "scratch", "_s22", "restaged.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(staged) + "\n")


if __name__ == "__main__":
    main()
