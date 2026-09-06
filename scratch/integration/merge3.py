#!/usr/bin/env python3
"""merge3.py — 3-way merge of the off-line build onto the laptop's current files (5 Sep 2026).

The build (commit 3bcad4a in the cloud snapshot) was made on snapshot adb840c while another
session kept working the laptop. For every TRACKED file the build modified, the laptop's
current copy may also have changed. This merges, file by file:

    base   = adb840c:<path>          (what both started from)
    ours   = HEAD:<path>             (the build)
    theirs = <theirs_dir>/<path>     (the laptop's current copy, staged with device_stage_files)

    python scratch/integration/merge3.py --theirs-dir /mnt/user-data/uploads/hunter-knotts

Writes scratch/integration/merged/<path> for each file and prints CLEAN / CONFLICT / UNCHANGED-THEIRS
(the laptop copy equals base -> the build's version is taken verbatim). A CONFLICT is resolved by
hand and re-checked; nothing goes to the laptop with conflict markers in it. Line endings: each
file is merged in the line ending of the laptop copy (publish.py is CRLF; the rest LF).
"""
import argparse, os, subprocess, sys, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BASE = "adb840c"


def git_show(rev, path):
    return subprocess.run(["git", "show", f"{rev}:{path}"], cwd=ROOT, capture_output=True).stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--theirs-dir", required=True)
    ap.add_argument("--files", default=os.path.join(HERE, "tracked_modified.txt"))
    a = ap.parse_args()
    out_dir = os.path.join(HERE, "merged")
    os.makedirs(out_dir, exist_ok=True)
    status = {}
    for path in [l.strip() for l in open(a.files, encoding="utf-8") if l.strip()]:
        base = git_show(BASE, path)
        ours = git_show("HEAD", path)
        tp = os.path.join(a.theirs_dir, path)
        if not os.path.exists(tp):
            status[path] = "MISSING-THEIRS (laptop copy not staged)"
            continue
        theirs = open(tp, "rb").read()
        crlf = b"\r\n" in theirs
        norm = lambda b: b.replace(b"\r\n", b"\n")
        dest = os.path.join(out_dir, path)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        if norm(theirs) == norm(base):
            merged, st = norm(ours), "UNCHANGED-THEIRS (build taken verbatim)"
        elif norm(theirs) == norm(ours):
            merged, st = norm(ours), "IDENTICAL"
        else:
            tmp = [os.path.join(out_dir, f"_{i}.tmp") for i in range(3)]
            for f, b in zip(tmp, (norm(ours), norm(base), norm(theirs))):
                open(f, "wb").write(b)
            r = subprocess.run(["git", "merge-file", "-p", "-L", "build", "-L", "base", "-L", "laptop"] + tmp,
                               cwd=ROOT, capture_output=True)
            merged = r.stdout
            st = "CLEAN" if r.returncode == 0 else f"CONFLICT ({r.returncode} hunk(s)) - resolve by hand in {dest}"
            for f in tmp:
                os.remove(f)
        if crlf:
            merged = merged.replace(b"\n", b"\r\n")
        open(dest, "wb").write(merged)
        status[path] = st + f"  md5 {hashlib.md5(merged).hexdigest()}"
    w = max(len(p) for p in status)
    for p, s in status.items():
        print(f"{p:{w}s}  {s}")
    return 1 if any("CONFLICT" in s or "MISSING" in s for s in status.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
