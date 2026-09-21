"""Fast leak check limited to what git actually tracks - i.e. what can be PUSHED.

Reads the needle from stdin line 1. Prints paths and counts only, never the
secret and never a matching line. Contains no secret. Safe to commit.

Checks two surfaces, because they fail differently:
  1. the working tree of every tracked file  - what a push would upload now
  2. the full commit history via `git log -S` - whether it was EVER committed,
     which a working-tree scan cannot see and which rewriting history is the
     only cure for.
"""
import os
import subprocess
import sys

REPO = r"C:\users\derek\hunter-knotts"
needle = sys.stdin.readline().rstrip("\n")
if len(needle) < 6:
    print("REFUSED: needle too short")
    sys.exit(2)
nb = needle.encode("utf-8", "ignore")


def sh(*cmd, **kw):
    return subprocess.run(cmd, cwd=REPO, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=300, **kw).stdout


tracked = [l for l in sh("git", "ls-files").splitlines() if l.strip()]
hits = []
for rel in tracked:
    p = os.path.join(REPO, rel)
    try:
        with open(p, "rb") as f:
            data = f.read()
    except (OSError, PermissionError):
        continue
    n = data.count(nb)
    if n:
        hits.append((rel, n))

print(f"tracked files scanned          : {len(tracked)}")
print(f"tracked files containing needle: {len(hits)}")
for rel, n in sorted(hits):
    print(f"   x{n}  {rel}")

# Was it ever committed, even if since removed?
out = sh("git", "log", "--all", "--oneline", "-S", needle)
commits = [l for l in out.splitlines() if l.strip()]
print(f"commits whose diff adds/removes the needle: {len(commits)}")
for c in commits[:20]:
    print(f"   {c}")
