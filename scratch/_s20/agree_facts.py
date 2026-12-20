"""Print exactly what tools/agree.py establishes, per target, per field.

Written because a note registered today claimed the comparator had agreed on
VALUES that it had not. On the burial band its per-word AGREE list was
['undertaker', 'embalmed', 'address'] - the printed LABEL words, which both
readers happened to type out - while every field's `value` came back null.
A label is not a value. This prints both so the distinction cannot be blurred
again.
"""
import json
import subprocess
import sys

TARGETS = ["in1917-cert104-physician", "in1917-cert104-burial",
           "in1917-cert104-parent-birthplaces", "in1922-cert35934-parents",
           "kn1900-line70-relation", "kn1900-line70-birth"]

for t in TARGETS:
    p = subprocess.run([sys.executable, "tools/agree.py", "--target", t, "--json"],
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=300)
    try:
        d = json.loads(p.stdout)
    except ValueError:
        print("### %s -- no JSON (%s)" % (t, (p.stdout + p.stderr)[:120]))
        continue
    print("### %s" % t)
    print("   overall=%s counts=%s" % (d.get("overall"), d.get("counts")))
    values = []
    for f in d.get("fields", []):
        if f.get("value"):
            values.append(("field %d" % f["index"], f["value"]))
        for w in f.get("words", []) or []:
            if w.get("verdict") == "AGREE" and w.get("value"):
                values.append(("field %d word %s" % (f["index"], w["pos"]),
                               w["value"]))
    if values:
        print("   values the MACHINE established:")
        for where, v in values:
            print("      %-18s %r" % (where, v))
    else:
        print("   values the MACHINE established: NONE")
    hedged = [f["index"] for f in d.get("fields", []) if f.get("hedged")]
    if hedged:
        print("   fields flagged HEDGED: %s" % hedged)
    print()
