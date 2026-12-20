"""Minimum-viable garbage conclusion: one document cited twice, a one-letter
strawman alternative, 400 x's as the argument. Sandbox only."""
import json, os, subprocess, sys

T = r"C:\users\derek\hunter-knotts\scratch\_gc_probe"
REC = os.path.join(T, "record")
PY = sys.executable
# start from a clean conclusions file in the sandbox
json.dump([], open(os.path.join(REC, "conclusions.json"), "w", encoding="utf-8"))
led = os.path.join(REC, "queue_ledger.json")
if os.path.exists(led):
    os.remove(led)

srcs = json.load(open(os.path.join(REC, "sources.json"), encoding="utf-8"))
d1 = srcs[0]["image"]


def run(args):
    p = subprocess.run([PY] + args, cwd=T, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    print("rc=%d %s" % (p.returncode, (p.stdout or "").strip()[:600]))
    if p.stderr.strip():
        print("STDERR:", p.stderr.strip()[:800])
    return p


print("=== same document cited twice + 400 x's + one-letter strawman ===")
run([os.path.join(T, "tools", "conclude.py"), "new",
     "--slot", "1", "--relationship", "r", "--proposes", "p",
     "--argument", "x" * 400,
     "--doc", d1, "--doc", d1,
     "--excludes", "x|y",
     "--overturned-by", "z"])
print(json.dumps(json.load(open(os.path.join(REC, "conclusions.json"),
                                encoding="utf-8")), indent=1)[:700])
print("=== close ahn slot 1 (Derek himself / the root) with it ===")
run([os.path.join(T, "tools", "queue_ledger.py"), "close", "--slot", "1", "--via", "GC001"])
print("=== dict-shaped conclusions.json (hand edit) then close ===")
json.dump({"GC001": {"conclusion_id": "GC001"}},
          open(os.path.join(REC, "conclusions.json"), "w", encoding="utf-8"))
run([os.path.join(T, "tools", "queue_ledger.py"), "close", "--slot", "2", "--via", "GC001"])
run([os.path.join(T, "tools", "conclude.py"), "show"])
