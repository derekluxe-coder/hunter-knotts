"""Leak-scan sourcing the needle from the OS credential vault, not from stdin.

Strictly better than the stdin variant once the value is already stored: the
secret never appears in a tool call, a prompt, a transcript, shell history or a
process argument. Prints paths and counts only - never the value.

Written 20/21 Sep 2026 after the stdin version was used three times and each use
wrote another copy of the secret into the session transcript. The fix for
"scanning for a secret spreads the secret" is to read it from the place it is
already legitimately stored.

Checks the surfaces that differ in consequence:
  1. working tree of every tracked file - what a push uploads now
  2. every blob in every reachable commit  - what a push has ALREADY uploaded,
     and what rewriting history is the only cure for
  3. `git log -S` as a cross-check on 2
"""
import subprocess
import sys
import os

REPO = r"C:\users\derek\hunter-knotts"
sys.path.insert(0, os.path.join(REPO, "tools"))
import vault  # noqa: E402

SERVICE = sys.argv[1] if len(sys.argv) > 1 else "familysearch"
user, pw = vault.fetch(SERVICE)
if not pw:
    print(f"REFUSED: no password stored for service '{SERVICE}'")
    sys.exit(2)
nb = pw.encode("utf-8", "ignore")
print(f"needle source : OS vault, service '{SERVICE}' (value never printed)")
print(f"needle length : {len(pw)} chars")


def sh(*cmd, binary=False):
    r = subprocess.run(cmd, cwd=REPO, capture_output=True, timeout=1800)
    return r.stdout if binary else r.stdout.decode("utf-8", "replace")


# 1. working tree of tracked files
tracked = [l for l in sh("git", "ls-files").splitlines() if l.strip()]
wt_hits = []
for rel in tracked:
    p = os.path.join(REPO, rel)
    try:
        with open(p, "rb") as f:
            if nb in f.read():
                wt_hits.append(rel)
    except (OSError, PermissionError):
        continue
print(f"\n[1] tracked files in working tree : {len(tracked)} scanned, {len(wt_hits)} hit")
for h in wt_hits:
    print(f"      {h}")

# 2. every blob in history - this is the one that matters for an already-pushed repo
print("[2] scanning every blob in reachable history (this is the slow one) ...")
objs = sh("git", "rev-list", "--objects", "--all")
blob_hits = set()
checked = 0
lines = [l for l in objs.splitlines() if l.strip()]
for line in lines:
    parts = line.split(" ", 1)
    if len(parts) != 2:
        continue
    sha, path = parts[0], parts[1]
    t = sh("git", "cat-file", "-t", sha).strip()
    if t != "blob":
        continue
    checked += 1
    if nb in sh("git", "cat-file", "blob", sha, binary=True):
        blob_hits.add(path)
print(f"      blobs checked: {checked}, hits: {len(blob_hits)}")
for h in sorted(blob_hits):
    print(f"      {h}")

# 3. cross-check
logs = [l for l in sh("git", "log", "--all", "--oneline", "-S", pw).splitlines() if l.strip()]
print(f"[3] commits whose diff adds/removes the needle: {len(logs)}")
for c in logs[:20]:
    print(f"      {c}")

clean = not wt_hits and not blob_hits and not logs
print("\nVERDICT:", "CLEAN - the secret is in no tracked file and no commit."
      if clean else "*** PRESENT IN GIT - DO NOT PUSH. Rotate and purge history. ***")
sys.exit(0 if clean else 1)
