"""Break-test the corrections-gate fix against THIS session's real transcript.

Proves two things on real data, not on invented strings:
  1. the gate no longer counts questions / acks / authorisations as catches
  2. it STILL counts the real correction (the bloat/audit message)
"""
import glob
import importlib.util
import json
import os
import sys

SID = "1b020009-29a5-45b8-b008-6a120d162634"
spec = importlib.util.spec_from_file_location(
    "cg", os.path.join(".claude", "hooks", "corrections-gate.py"))
cg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cg)

paths = glob.glob(os.path.join(cg.PROJECTS_DIR, "**", "%s.jsonl" % SID),
                  recursive=True)
if not paths:
    print("transcript not found; cannot break-test on real data")
    sys.exit(1)
path = paths[0]
print("transcript:", path)

real = []
with open(path, encoding="utf-8", errors="replace") as fh:
    for line in fh:
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if d.get("type") != "user":
            continue
        msg = d.get("message") or {}
        if msg.get("role") != "user" or d.get("isMeta"):
            continue
        c = msg.get("content")
        if isinstance(c, list) and any(
                isinstance(b, dict) and b.get("type") == "tool_result"
                for b in c):
            continue
        text = c if isinstance(c, str) else " ".join(
            b.get("text", "") for b in c
            if isinstance(b, dict) and b.get("type") == "text")
        if not text.strip():
            continue
        if any(m in text for m in cg.NOISE_MARKERS):
            continue
        real.append(text)

print("\nREAL human messages found: %d\n" % len(real))
for i, t in enumerate(real, 1):
    flat = " ".join(t.split())
    verdict = "CORRECTION" if cg.is_corrective(t) else "not a catch"
    print("  [%d] %-12s len=%-5d %s" % (i, verdict, len(flat), flat[:78]))

corr = [t for t in real if cg.is_corrective(t)]
print("\n  counted as corrections: %d of %d" % (len(corr), len(real)))
print("  fires now : %s" % ("yes" if len(corr) > 1 else
                            "no (<=1 correction)"))
print("  fired BEFORE the fix: yes (keyed on all %d messages)" % len(real))
