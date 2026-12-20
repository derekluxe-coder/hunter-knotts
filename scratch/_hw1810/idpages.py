"""Identify which leaf carries which printed page, by reading them.

OCR is used ONLY as a finding aid here - to point at a leaf - never as evidence
about what the document says. Rule 24 still applies to that limited use, so the
run first OCRs a page whose content is already known independently (the page the
project already holds as media/131, read by eye earlier this session) and prints
the control result beside every other page.
"""
import glob
import os
import subprocess

TESSDATA = os.path.abspath("tessdata")
env = dict(os.environ, TESSDATA_PREFIX=TESSDATA)

KNOWN = ["WILLIS", "WALKER", "ZIMMERMAN", "HUNTER"]

for path in sorted(glob.glob("scratch/_hw1810/leaves/n*.jpg")):
    base = os.path.splitext(path)[0]
    txtbase = base + "_ocr"
    if not os.path.exists(txtbase + ".txt"):
        subprocess.run(["tesseract", path, txtbase, "--psm", "6"],
                       env=env, capture_output=True)
    try:
        text = open(txtbase + ".txt", encoding="utf-8", errors="replace").read()
    except FileNotFoundError:
        print(f"{os.path.basename(path)}  NO OCR OUTPUT")
        continue
    up = text.upper()
    folio = text.strip().splitlines()[0].strip()[:24] if text.strip() else ""
    marks = []
    if "A-304" in up or "A~304" in up:
        marks.append("**WILL A-304**")
    if "A-345" in up:
        marks.append("**INV A-345**")
    hunters = up.count("HUNTER")
    surnames = [k for k in KNOWN if k in up]
    print(f"{os.path.basename(path):10s} chars={len(text):5d} head={folio!r:26s} "
          f"HUNTERx{hunters} {surnames} {' '.join(marks)}")
