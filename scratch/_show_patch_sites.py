#!/usr/bin/env python3
"""Show the exact lines the id fix will touch, with line numbers and uniqueness counts. READ-ONLY."""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

for rel, needles in (
    ("record/idmap.json", ['"next": 197', 'caspar br', 'anna br', '"charles m. leer"']),
    ("record/persons.json", ['"father_id": "P0195"', '"mother_id": "P0196"',
                             '"id": "P0195"', '"id": "P0196"', 'P0195', 'P0196']),
):
    path = os.path.join(ROOT, rel)
    raw = open(path, "rb").read()
    text = raw.decode("utf-8")
    nl = "\r\n" if b"\r\n" in raw else "\n"
    lines = text.split(nl)
    print(f"##### {rel}   ({len(lines)} lines, {'CRLF' if nl == chr(13)+chr(10) else 'LF'})")
    for n in needles:
        cnt = text.count(n)
        print(f"   occurrences of {n!r}: {cnt}")
    print("   --- context ---")
    for i, l in enumerate(lines):
        if any(n in l for n in needles[:4]):
            lo, hi = max(0, i - 2), min(len(lines), i + 3)
            for j in range(lo, hi):
                mark = ">>" if j == i else "  "
                print(f"   {mark} {j+1:>5}: {lines[j]}")
            print("   " + "-" * 40)
    print()
