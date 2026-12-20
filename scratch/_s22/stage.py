"""Stage the blind reads for the four certificates captured 18 Sep 2026.

QUESTION DESIGN. Not one question names the thing being looked for. A question
that names its target is the contamination channel the blind folder exists to
close, so every question asks for EVERY row in the band, in order, printed label
and handwritten entry alike. The reader cannot tell which row the record cares
about, and a row we did not anticipate gets transcribed too.

CONTROLS. Optional since 17 Sep, and used here exactly where the rule says to:
where the page offers a clean, isolated, same-hand word. 386 and 387 each do -
the Sex cell - and both were cut and LOOKED AT before being trusted as controls.
385 is typewritten and 388 is a low-contrast 6.79 MP scan whose isolated words
would not cut cleanly after three attempts; both run UNCONTROLLED, which the
engine records as uncontrolled=true and prints as UNCONTROLLED READ. Accepted,
never invisible.

PADDING is pinned at 20 px. The default (35% of the short side) would widen a
1330 px band to over 1700 and show the reader the page below native resolution.
"""
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MEDIA = os.path.join(ROOT, "deploy", "main", "media")

IMG = {
    "385": os.path.join(MEDIA, "385_1919_death_certificate_Madison_Co_Monroe_Twp_reg61_no10483.jpg"),
    "386": os.path.join(MEDIA, "386_1906_death_certificate_Delaware_Co_Harrison_Twp_rec268.jpg"),
    "387": os.path.join(MEDIA, "387_1906_death_certificate_Delaware_Co_Harrison_Twp_rec269.jpg"),
    "388": os.path.join(MEDIA, "388_1926_death_certificate_Marion_Co_Indianapolis_reg24395.jpg"),
}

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
SCRIPT_TYPE = ("an American county certificate form of 1919, printed labels with "
               "entries filled in on a typewriter, photographed from microfilm")

TARGETS = [
    {"id": "HAT385-parents", "img": "385", "region": "1330,1830,1420,600",
     "scale": "2", "script": SCRIPT_TYPE, "controls": []},
    {"id": "HUT386-parents", "img": "386", "region": "880,1650,1330,620",
     "scale": "2", "script": SCRIPT_PEN,
     "controls": [("sex", "980,790,320,140", "Male")]},
    {"id": "HUT386-ident", "img": "386", "region": "830,585,2520,890",
     "scale": "1.5", "script": SCRIPT_PEN,
     "controls": [("sex", "980,790,320,140", "Male")]},
    {"id": "GAR387-parents", "img": "387", "region": "880,1650,1330,620",
     "scale": "2", "script": SCRIPT_PEN,
     "controls": [("sex", "960,770,620,165", "Female")]},
    {"id": "GAR387-ident", "img": "387", "region": "830,585,2520,890",
     "scale": "1.5", "script": SCRIPT_PEN,
     "controls": [("sex", "960,770,620,165", "Female")]},
    {"id": "MCD388-parents", "img": "388", "region": "260,1570,1180,400",
     "scale": "3", "script": SCRIPT_PEN, "controls": []},
]

READERS = ["cowork-opus", "cowork-fable"]

def _run_staging():
    staged = []
    for t in TARGETS:
        for reader in READERS:
            cmd = [sys.executable, os.path.join(ROOT, "tools", "reading_engine.py"), "ask",
                   "--id", t["id"],
                   "--image", IMG[t["img"]],
                   "--region", t["region"],
                   "--scale", t["scale"],
                   "--pad", "20",
                   "--question", Q_ROWS,
                   "--script", t["script"],
                   "--reader", reader]
            for name, region, expect in t["controls"]:
                cmd += ["--control",
                        "name=%s;image=%s;region=%s;expect=%s" % (name, IMG[t["img"]], region, expect)]
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
            out = (r.stdout or "") + (r.stderr or "")
            run_id = None
            for line in out.splitlines():
                if "run" in line.lower() and ("r0" in line or "PENDING" in line):
                    run_id = line.strip()
            print("=" * 74)
            print("%s / %s  -> rc=%d" % (t["id"], reader, r.returncode))
            for line in out.splitlines()[-8:]:
                if line.strip():
                    print("   ", line.strip()[:160])
            if r.returncode == 0:
                staged.append((t["id"], reader, run_id or ""))

    print("\nSTAGED %d runs" % len(staged))
    with open(os.path.join(ROOT, "scratch", "_s22", "staged.txt"), "w", encoding="utf-8") as fh:
        for tid, reader, rid in staged:
            fh.write("%s\t%s\t%s\n" % (tid, reader, rid))


if __name__ == "__main__":
    _run_staging()
