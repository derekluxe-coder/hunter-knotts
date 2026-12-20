"""Pull the adversarial attack's per-reading findings out of the workflow journal."""
import json

JOURNAL = (r"C:\Users\derek\.claude\projects\C--users-derek-hunter-knotts"
           r"\0f3fe5d7-55a3-438f-bc2b-8686824255fb\subagents\workflows"
           r"\wf_4a929959-98c\journal.jsonl")

SKIP = "E0332-physician"      # already read in full

for line in open(JOURNAL, encoding="utf-8", errors="replace"):
    try:
        row = json.loads(line)
    except ValueError:
        continue
    if row.get("type") != "result":
        continue
    val = row.get("value") or row.get("result") or {}
    if isinstance(val, str):
        print("=" * 70)
        print(val[:5000])
        continue
    if not isinstance(val, dict):
        continue
    reading = val.get("reading")
    if reading == SKIP:
        continue
    print("=" * 70)
    print("READING:", reading, "| overstated:", val.get("overstated"))
    for f in val.get("findings", []):
        print("  [%s] %s" % (f.get("severity"), f.get("problem", "")[:700]))
        print("      RECORD SAYS : %s" % str(f.get("quote_from_record"))[:200])
        print("      READERS SAID: %s" % str(f.get("quote_from_transcript"))[:300])
        print("      FIX         : %s" % str(f.get("fix"))[:300])
        print()
    if val.get("what_holds"):
        print("  WHAT HELD:", str(val["what_holds"])[:700])
