import json, os
root = r"C:\Users\derek\.claude\projects\C--Users-derek-hunter-knotts"
targets = [
    (r"b0aa425b-26fb-4aa4-818c-1935b8154024\subagents\workflows\wf_28b129c9-642\agent-a60fea1a5bfb7ef54.jsonl",
     "2026-09-17T09:59:14"),
    (r"b2496894-7b13-4241-b9b8-0b01b3d951f7\subagents\workflows\wf_88235000-0b1\agent-aebf2fac0a84233fc.jsonl",
     "2026-09-14T07:27:03"),
]
needle = "write target " + chr(39) + "1:"
for rel, ts in targets:
    p = os.path.join(root, rel)
    print("=" * 70)
    print(rel, "|", ts)
    for line in open(p, encoding="utf-8", errors="replace"):
        if needle not in line or not line.startswith("{"):
            continue
        j = json.loads(line)
        if j.get("type") != "user" or not str(j.get("timestamp", "")).startswith(ts[:19]):
            continue
        for c in j["message"]["content"]:
            if c.get("type") == "tool_result":
                txt = c["content"] if isinstance(c["content"], str) else json.dumps(c["content"])
                print("  TIMESTAMP:", j.get("timestamp"))
                print("  DENIAL   :", txt[:1400])
                print()
