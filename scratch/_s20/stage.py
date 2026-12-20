"""Stage the session's blind reads. Staging only - dispatch is a separate step.

Six targets, two required reader families each (cowork-opus + cowork-fable).
Every region was aimed by rendering the band and looking at it; none was
derived by pitch arithmetic. The two census bands additionally include a few
pixels of the printed rule above and below the cell, so the reader can SEE
that the writing is wholly contained - the previous run on that sheet was
voided with every crop bisected by its own boundary.

Controls: none. This certificate was measured on 17 Sep to be incapable of
supplying a control-grade single-word card (scratch/RT0033_STAGING.md), and
control cards became optional on 17 Sep on Derek's word. Every run here will
record uncontrolled=true and print UNCONTROLLED READ.

No question below names a candidate word, a place, or a person. The
orchestrator has seen these bands; the readers have not, and the prompt must
not leak what the orchestrator suspects.
"""
import subprocess
import sys

CERT_SCRIPT = ("a printed Indiana state death-certificate form of the nineteen-tens "
               "or nineteen-twenties, filled in by hand in American cursive")
CENSUS_SCRIPT = ("a printed 1900 United States federal census population schedule, "
                 "filled in by hand in American cursive")

C382 = "deploy/main/media/382_1917_death_certificate_Randolph_Co_Nettle_Creek_Twp_reg104.jpg"
C384 = "deploy/main/media/384_1922_death_certificate_Madison_Co_Monroe_Twp_no35934_native.jpg"
CENSUS = "deploy/main/media/351_1900_census_Monroe_Twp_Madison_IN_sheet8B_Knotts_hh160.jpg"

TARGETS = [
    dict(
        id="in1922-cert35934-parents", image=C384, region="520,1480,1160,550",
        scale=2, script=CERT_SCRIPT,
        question=(
            "Transcribe every handwritten entry in this crop, verbatim, line by line. "
            "Each handwritten entry sits to the right of a printed label; give the printed "
            "label and then your reading of the handwriting beside it. Letter by letter "
            "wherever a word is uncertain. If a word will not resolve from the strokes, "
            "write it as illegible rather than settling on a familiar-looking name or "
            "place. Finally say whether the top or the bottom edge of the image cuts "
            "through any line of writing."),
    ),
    dict(
        id="in1917-cert104-physician", image=C382, region="1630,1150,1475,1110",
        scale=2, script=CERT_SCRIPT,
        question=(
            "Transcribe every handwritten entry in this crop, verbatim, line by line, "
            "including every date, numeral and abbreviation. For each entry say which "
            "printed phrase it completes. Letter by letter wherever uncertain; mark any "
            "stroke that will not resolve and do not force a familiar word onto ambiguous "
            "strokes. Finally say whether the top or the bottom edge of the image cuts "
            "through any line of writing."),
    ),
    dict(
        id="in1917-cert104-burial", image=C382, region="1630,2600,1475,600",
        scale=2, script=CERT_SCRIPT,
        question=(
            "Transcribe every handwritten entry in this crop, verbatim, line by line, "
            "including every date, numeral and abbreviation. For each entry say which "
            "printed label it answers. Letter by letter wherever uncertain; mark any "
            "stroke that will not resolve. Finally say whether the top or the bottom edge "
            "of the image cuts through any line of writing."),
    ),
    dict(
        id="in1917-cert104-parent-birthplaces", image=C382, region="560,2230,920,395",
        scale=4, script=CERT_SCRIPT,
        question=(
            "This crop holds three lines of handwriting. Transcribe each line separately, "
            "letter by letter, marking every letter that will not resolve from the strokes. "
            "Then, on stroke evidence alone, state whether the FIRST line and the THIRD "
            "line are the same words as one another or different words, and name the "
            "specific strokes that decide it. Do not settle on a familiar-looking word, "
            "and do not let either line influence your reading of the other beyond the "
            "comparison you are asked for. Finally say whether the top or the bottom edge "
            "of the image cuts through any line of writing."),
    ),
    dict(
        id="kn1900-line70-relation", image=CENSUS, region="915,1916,210,62",
        scale=8, script=CENSUS_SCRIPT,
        question=(
            "This crop is one cell of a ruled column, bounded above and below by a printed "
            "horizontal rule. Read the handwritten word inside it, letter by letter. State "
            "explicitly whether the writing is wholly contained between the two printed "
            "rules or whether it is cut by the edge of the image. If the ink will not "
            "resolve into letters, say unresolvable and describe what survives, rather "
            "than completing it into a plausible word."),
    ),
    dict(
        id="kn1900-line70-birth", image=CENSUS, region="1195,1916,285,62",
        scale=8, script=CENSUS_SCRIPT,
        question=(
            "This crop is a run of cells from one ruled row, bounded above and below by a "
            "printed horizontal rule. Transcribe every handwritten mark inside it verbatim, "
            "cell by cell from left to right, including any month abbreviation and every "
            "numeral, digit by digit. State explicitly whether the writing is wholly "
            "contained between the two printed rules. Mark every digit that will not "
            "resolve; do not complete a partial numeral into a plausible one."),
    ),
]

READERS = ["cowork-opus", "cowork-fable"]

staged = []
for t in TARGETS:
    for reader in READERS:
        cmd = [sys.executable, "tools/reading_engine.py", "ask",
               "--id", t["id"], "--image", t["image"], "--region", t["region"],
               "--scale", str(t["scale"]), "--script", t["script"],
               "--question", t["question"], "--reader", reader]
        out = subprocess.run(cmd, capture_output=True, text=True)
        line = (out.stdout + out.stderr).strip().splitlines()
        tail = line[-1] if line else "(no output)"
        print("%-38s %-13s %s" % (t["id"], reader, tail))
        for ln in line:
            if ln.startswith("PENDING "):
                staged.append(ln.split()[1])

with open("scratch/_s20/staged_runs.txt", "w") as fh:
    fh.write("\n".join(staged))
print("\nstaged %d run(s) -> scratch/_s20/staged_runs.txt" % len(staged))
