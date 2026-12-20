import json, subprocess, sys, os
HOOK = r"C:\users\derek\hunter-knotts\.claude\hooks\pre-tool-guard.py"
GT = chr(62)
Q = chr(39)

cases = {
    # plain `python -c` with a quoted no-space literal containing >1: , no space after comma
    "A python -c  print('n" + GT + "1:',sum(1 for ...))":
        'python -c "print(' + Q + 'n' + GT + '1:' + Q + ',sum(1 for b in [1,2,3] if b ' + GT + ' 1))"',
    # same but space after the comma
    "B python -c  print('n" + GT + "1:', sum(1 ...))":
        'python -c "print(' + Q + 'n' + GT + '1:' + Q + ', sum(1 for b in [1,2,3]))"',
    # bare comparison, no quoted literal
    "C python -c  [v for v in x if v" + GT + "1]":
        'python -c "x=[1,2,3]; print(len([v for v in x if v' + GT + '1]))"',
    # bare comparison with spaces around >
    "D python -c  v " + GT + " 1 (spaces)":
        'python -c "x=[1,2,3]; print(len([v for v in x if v ' + GT + ' 1]))"',
    # 22.20(6) recorded form: heredoc to an interpreter with  if v > 0:
    "E heredoc to python:  if v " + GT + " 0:":
        "python - " + chr(60)*2 + "'EOF'\nv=1\nif v " + GT + " 0:\n    print(1)\nEOF",
    # 22.20(6) recorded form: heredoc to cat (data)
    "F heredoc to cat:  if v " + GT + " 0:":
        "cat " + GT + " scratch/_zz.py " + chr(60)*2 + "'EOF'\nif v " + GT + " 0:\n    print(1)\nEOF",
    # control: a real outside-project redirect must still be denied
    "G control  echo x " + GT + " C:/Windows/x.txt":
        'echo x ' + GT + ' C:/Windows/_skeptic_should_deny.txt',
    # control: in-project redirect must be allowed
    "H control  echo x " + GT + " scratch/_zz.txt":
        'echo x ' + GT + ' scratch/_zz.txt',
}

for name, cmd in cases.items():
    payload = {"session_id": "skeptic-c20", "transcript_path": "", "cwd": r"C:\users\derek\hunter-knotts",
               "hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": cmd}}
    p = subprocess.run([sys.executable, HOOK], input=json.dumps(payload),
                       capture_output=True, text=True, cwd=r"C:\users\derek\hunter-knotts")
    out = p.stdout.strip()
    verdict = "ALLOW(no output)"
    if out:
        try:
            j = json.loads(out)
            hso = j.get("hookSpecificOutput", {})
            verdict = hso.get("permissionDecision", "?") .upper() + " :: " + str(hso.get("permissionDecisionReason", ""))[:200]
        except Exception:
            verdict = "RAW:" + out[:200]
    print("[" + name + "]")
    print("   cmd  :", cmd.replace("\n", "\\n"))
    print("   rc   :", p.returncode)
    print("   guard:", verdict)
    if p.stderr.strip():
        print("   err  :", p.stderr.strip()[:200])
    print()
