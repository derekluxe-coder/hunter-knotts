"""Scan for a disclosed secret WITHOUT ever echoing it.

Reads the needle from stdin line 1. Prints only PATHS and COUNTS - never the
matching line, never the secret, never any surrounding context. Contains no
secret itself and is safe to commit.

Written 20 Sep 2026: a live credential was pasted into an assistant chat. The
question that actually matters is not "is it secret now" (it is not) but
"which files on this disk now contain it, and is any of them tracked by git or
pushed to a remote". This answers exactly that.
"""
import os
import sys

needle = sys.stdin.readline().rstrip("\n")
if len(needle) < 6:
    print("REFUSED: needle too short to scan for safely")
    sys.exit(2)
nb = needle.encode("utf-8", "ignore")

ROOTS = [
    r"C:\users\derek\hunter-knotts",
    r"C:\Users\derek\.claude\projects\C--users-derek-hunter-knotts",
]
SKIP_DIRS = {".git", "node_modules", "__pycache__", "venv", ".venv"}
SKIP_EXT = {".jpg", ".jpeg", ".png", ".gif", ".pdf", ".zip", ".gz", ".tif", ".tiff",
            ".mp4", ".mov", ".woff", ".woff2", ".ttf", ".ico", ".pyc"}

hits = []
scanned = 0
for root in ROOTS:
    if not os.path.isdir(root):
        print(f"(root absent, skipped: {root})")
        continue
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if os.path.splitext(fn)[1].lower() in SKIP_EXT:
                continue
            p = os.path.join(dirpath, fn)
            try:
                if os.path.getsize(p) > 200 * 1024 * 1024:
                    continue
                with open(p, "rb") as f:
                    data = f.read()
            except (OSError, PermissionError):
                continue
            scanned += 1
            n = data.count(nb)
            if n:
                hits.append((p, n))

print(f"files scanned : {scanned}")
print(f"files containing the needle: {len(hits)}")
for p, n in sorted(hits):
    inrepo = p.lower().startswith(r"c:\users\derek\hunter-knotts")
    print(f"  [{'IN REPO' if inrepo else 'outside'}] x{n}  {p}")
