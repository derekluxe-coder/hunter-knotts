import json, subprocess, sys, importlib.util
GT = chr(62); Q = chr(39)
HOOK = r"C:\users\derek\hunter-knotts\.claude\hooks\pre-tool-guard.py"
PY310 = r"C:\Users\derek\AppData\Local\Programs\Python\Python310\python.exe"

cmd = 'python -c "print(' + Q + 'n' + GT + '1:' + Q + ',sum(1 for b in [1,2,3] if b ' + GT + ' 1))"'
payload = {"session_id": "skeptic-c20b", "cwd": r"C:\users\derek\hunter-knotts",
           "hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": cmd}}
for label, exe in (("python-on-PATH " + sys.version.split()[0], sys.executable), ("settings.json Python310", PY310)):
    p = subprocess.run([exe, HOOK], input=json.dumps(payload), capture_output=True, text=True,
                       cwd=r"C:\users\derek\hunter-knotts")
    print(label, "->", p.stdout.strip()[:260] or "(allow)")
print()

# --- mechanism: load the guard as a module and step through its own functions
spec = importlib.util.spec_from_file_location("guard", HOOK)
g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
segs = g.split_segments(g.strip_heredoc_bodies(cmd))
print("segments      :", segs)
for s in segs:
    t = g.strip_multiline_literals(g.strip_wrappers(s))
    print("after wrappers/literal-strip:", repr(t))
    for m in g.REDIRECT_RE.finditer(t.replace(">&", ">").replace("&>", ">")):
        tgt = m.group(1).strip("'\"")
        print("  REDIRECT_RE captured   :", repr(m.group(1)), "-> target", repr(tgt))
        print("  PROVIDER_PATH matches? :", bool(g.PROVIDER_PATH.match(tgt)))
        print("  _is_literal_path       :", g._is_literal_path(tgt, False))
        try:
            print("  resolve_candidate      :", repr(str(g.resolve_candidate(tgt))))
        except Exception as e:
            print("  resolve_candidate raised:", e)
        print("  check_write_target     :", repr(g.check_write_target(tgt)))
print()
print("bash_write_offenses:", g.bash_write_offenses(cmd, segs))
