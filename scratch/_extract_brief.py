#!/usr/bin/env python3
"""Pull the synthesis text out of the workflow journal (read-only)."""
import json, sys, os

J = r"C:\Users\derek\.claude\projects\C--users-derek-hunter-knotts\7268bd49-bcb2-4c2c-be32-e65dbe25b59a\subagents\workflows\wf_ecff23c3-51b\journal.jsonl"

text = None
for line in open(J, encoding="utf-8", errors="replace"):
    line = line.strip()
    if not line:
        continue
    try:
        o = json.loads(line)
    except Exception:
        continue
    if o.get("type") != "result":
        continue
    lbl = str(o.get("label") or o.get("agentLabel") or "")
    val = o.get("result") if "result" in o else o.get("value")
    if "synthes" in lbl.lower():
        text = val
        break

if text is None:
    # fall back: the longest string result in the journal
    best = ""
    for line in open(J, encoding="utf-8", errors="replace"):
        try:
            o = json.loads(line.strip())
        except Exception:
            continue
        v = o.get("result") if "result" in o else o.get("value")
        if isinstance(v, str) and len(v) > len(best) and "DECISION BRIEF" in v:
            best = v
    text = best

if not text:
    print("NO SYNTHESIS FOUND")
    sys.exit(1)

if isinstance(text, dict):
    text = text.get("synthesis") or json.dumps(text)

start = sys.argv[1] if len(sys.argv) > 1 else "## D."
i = text.find(start)
print(f"[total synthesis chars: {len(text)}]")
print(text[i if i >= 0 else 0:])
