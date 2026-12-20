"""Locate which SCAN LEAF holds each Henry Hunter entry.

The djvu text layer separates pages with form feeds, so the leaf index is
counted from the file rather than guessed from the printed folio.
"""
import re

txt = open("scratch/_hw1810/vol.txt", encoding="utf-8", errors="replace").read()
pages = txt.split("\f")
print("pages in text layer:", len(pages))

targets = ["A-304", "A-345", "Hunter,  Henry", "HUNTER"]
for i, p in enumerate(pages):
    up = p.upper()
    if "HUNTER" in up and "TODHUNTER" not in up.replace("HUNTER, HENRY", ""):
        hits = []
        if "A-304" in p:
            hits.append("A-304 WILL")
        if "A-345" in p:
            hits.append("A-345 INV")
        marks = re.findall(r"HUNTER[^\n]{0,40}", up)
        print(f"--- text page index {i} (leaf ~{i+1}) {hits}")
        for m in marks[:6]:
            print("     ", m.strip()[:70])
        # show the printed folio number if the page prints one
        head = p.strip().splitlines()[:2]
        print("      head:", [h.strip()[:60] for h in head])
