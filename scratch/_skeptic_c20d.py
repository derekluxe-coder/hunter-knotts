import json, os, re, glob
root = r"C:\Users\derek\.claude\projects\C--Users-derek-hunter-knotts"
needle = "write target " + chr(39) + "1:"
hits = []
for dp, dn, fn in os.walk(root):
    for f in fn:
        if not f.endswith(".jsonl"):
            continue
        p = os.path.join(dp, f)
        try:
            txt = open(p, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        if needle not in txt:
            continue
        for line in txt.splitlines():
            if needle not in line:
                continue
            try:
                j = json.loads(line)
            except Exception:
                continue
            ts = j.get("timestamp", "?")
            typ = j.get("type", "?")
            # pull the denial snippet
            s = line
            i = s.find(needle)
            snip = s[max(0, i - 120): i + 160].replace("\\n", " ")
            hits.append((ts, os.path.relpath(p, root), typ, snip))
hits.sort()
print("occurrences of a guard denial naming a target starting 1: --", len(hits))
for ts, p, typ, snip in hits:
    print("\n", ts, "|", typ, "|", p)
    print("   ...", snip, "...")
