import json, subprocess, sys
GT = chr(62); Q = chr(39)
HOOK = r"C:\users\derek\hunter-knotts\.claude\hooks\pre-tool-guard.py"
base = 'python -c "print(' + Q + 'n' + GT + '1:' + Q + ',sum(1 for b in [1,2,3]))"'
cases = {
    "plain": base,
    "with a cd in the line": 'cd scratch && ' + base,
    "quoted literal has a space  " + Q + "n " + GT + " 1:" + Q:
        'python -c "print(' + Q + 'n ' + GT + ' 1:' + Q + ',sum(1 for b in [1,2,3]))"',
    "f-string  f" + Q + "{n}" + GT + "1: {k}" + Q:
        'python -c "n=1;k=2;print(f' + Q + '{n}' + GT + '1: {k}' + Q + ')"',
    "dict-ish  {" + Q + "a" + GT + "1:" + Q + ": 3}": 'python -c "print({' + Q + 'a' + GT + '1:' + Q + ': 3})"',
}
for name, cmd in cases.items():
    payload = {"session_id": "skeptic-c20c", "cwd": r"C:\users\derek\hunter-knotts",
               "hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": cmd}}
    p = subprocess.run([sys.executable, HOOK], input=json.dumps(payload), capture_output=True,
                       text=True, cwd=r"C:\users\derek\hunter-knotts")
    out = p.stdout.strip()
    if out:
        j = json.loads(out)["hookSpecificOutput"]
        v = j["permissionDecision"].upper() + " :: " + j["permissionDecisionReason"].split(". File")[0]
    else:
        v = "allow"
    print("[" + name + "]")
    print("   ", cmd)
    print("   ", v)
