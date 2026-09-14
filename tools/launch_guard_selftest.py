#!/usr/bin/env python3
"""launch_guard_selftest.py — prove the blind-reader pinhole is a pinhole.

The global front-door guard gained exactly one exception on 13 Sep 2026: the
Read tool, inside a reader_isolation hk_blind_* temp folder. A widening of a
safety guard is only worth having if the narrowness is TESTED, so every case
that must still be DENIED is triggered here deliberately.

    python tools/launch_guard_selftest.py [path-to-guard.py]

Defaults to the staged copy (tools/launch_guard.patched.py); pass the
installed path to verify what is actually live:

    python tools/launch_guard_selftest.py C:\\Users\\derek\\.claude\\hooks\\launch-guard.py
"""

import json
import os
import subprocess
import sys
import tempfile

ROOT = r"C:\Users\derek\hunter-knotts"
GUARD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    ROOT, "tools", "launch_guard.patched.py")
TMP = tempfile.gettempdir()
BLIND = os.path.join(TMP, "hk_blind_selftest")
NOTBLIND = os.path.join(TMP, "some_other_dir")


def verdict(cwd, tool):
    """ALLOW if the hook stays silent, DENY if it emits a deny decision."""
    p = subprocess.run([sys.executable, GUARD],
                       input=json.dumps({"tool_name": tool, "cwd": cwd,
                                         "tool_input": {}}),
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=60)
    out = (p.stdout or "").strip()
    if not out:
        return "ALLOW"
    try:
        d = json.loads(out)
        dec = d["hookSpecificOutput"]["permissionDecision"]
    except (ValueError, KeyError, TypeError):
        return "ALLOW"          # unparseable output = fails open = allow
    return "DENY" if dec == "deny" else "ALLOW"


CASES = [
    # (cwd, tool, expected) — the exception
    (BLIND,        "Read",  "ALLOW", "blind reader may Read in its own temp folder"),
    # the exception must not widen to other tools
    (BLIND,        "Bash",  "DENY",  "blind folder may NOT run Bash"),
    (BLIND,        "Write", "DENY",  "blind folder may NOT Write"),
    (BLIND,        "Edit",  "DENY",  "blind folder may NOT Edit"),
    (BLIND,        "Glob",  "DENY",  "blind folder may NOT even Glob"),
    # ...nor to other folders
    (NOTBLIND,     "Read",  "DENY",  "Read denied from a non-blind temp folder"),
    (os.path.expanduser("~"), "Read", "DENY", "Read denied from the home folder"),
    (TMP,          "Read",  "DENY",  "Read denied from the temp root itself"),
    # a name that merely CONTAINS the prefix is not a blind folder
    (os.path.join(TMP, "not_hk_blind_x"), "Read", "DENY",
     "prefix must start the folder name, not appear inside it"),
    # unchanged behaviour inside the project
    (ROOT,                          "Bash", "ALLOW", "project root still allowed"),
    (os.path.join(ROOT, "tools"),   "Bash", "ALLOW", "project subdir still allowed"),
]


def main():
    print(f"guard under test: {GUARD}\n")
    fails = []
    for cwd, tool, want, why in CASES:
        got = verdict(cwd, tool)
        ok = got == want
        if not ok:
            fails.append(why)
        print(f"  {'PASS' if ok else 'FAIL'} | {want:5} {tool:6} {why}")
        if not ok:
            print(f"         got {got} for cwd={cwd}")
    print()
    if fails:
        print(f"LAUNCH GUARD SELFTEST: {len(fails)} FAILURE(S)")
        return 1
    print("LAUNCH GUARD SELFTEST PASS — the exception is Read-only, "
          "hk_blind_*-only, and nothing else moved.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
