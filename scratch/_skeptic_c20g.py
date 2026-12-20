import json, os, importlib.util
root = r"C:\Users\derek\.claude\projects\C--Users-derek-hunter-knotts"
p = os.path.join(root, r"b0aa425b-26fb-4aa4-818c-1935b8154024\subagents\workflows\wf_28b129c9-642\agent-a60fea1a5bfb7ef54.jsonl")
GT = chr(62)
found = None
for line in open(p, encoding="utf-8", errors="replace"):
    if "build_deck.py" not in line or not line.startswith("{"):
        continue
    j = json.loads(line)
    if j.get("type") != "assistant":
        continue
    for c in j["message"]["content"]:
        if c.get("type") == "tool_use" and c.get("name") == "Bash":
            cmd = c["input"].get("command", "")
            if "python -c" in cmd and "build_deck.py" in cmd:
                print("TS:", j.get("timestamp"))
                print("FULL COMMAND AS ISSUED:")
                print(cmd)
                print("-" * 60)
                for ln in cmd.splitlines():
                    if GT + "1:" in ln:
                        print("LINE WITH", GT + "1:", "->", repr(ln))
                found = cmd
                print("=" * 70)
if found:
    HOOK = r"C:\users\derek\hunter-knotts\.claude\hooks\pre-tool-guard.py"
    spec = importlib.util.spec_from_file_location("guard", HOOK)
    g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
    segs = g.split_segments(g.strip_heredoc_bodies(found))
    print("REPLAY of the ORIGINAL command through the live guard:")
    print("offenses:", g.bash_write_offenses(found, segs))
else:
    print("original tool_use command not found in transcript")
