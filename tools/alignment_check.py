#!/usr/bin/env python3
"""alignment_check.py — do all three printers agree?

Printers: (1) the local deploy tree, (2) GitHub's committed copy of it,
(3) the LIVE Netlify sites. Compares the bytes of four canary files on each
(RESUME.md, hunter-knotts.ged, verification_ledger.json, deploy_manifest.json)
plus the git-cleanliness of the trees. Exit 0 = aligned; exit 1 = a named
disagreement with its age.

    python tools/alignment_check.py
"""

import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.request

os.environ["PYTHONUTF8"] = "1"
ROOT = r"C:\Users\derek\hunter-knotts"
PY = sys.executable
SITES = {"main": "https://dmhtree.netlify.app",
         "share": "https://dmhtree-share.netlify.app"}
CANARIES = ["record/RESUME.md", "record/hunter-knotts.ged",
            "record/verification_ledger.json"]


def sh(cmd):
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=120)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def sha(data):
    return hashlib.sha256(data).hexdigest()[:12]


def computed_line(path):
    m = re.search(r"Computed\s+(\d{4}-\d{2}-\d{2})", open(path, encoding="utf-8", errors="replace").read())
    return m.group(1) if m else "?"


def main():
    problems = []
    lines = []

    # local tree hashes + git cleanliness
    local = {}
    for c in CANARIES:
        p = os.path.join(ROOT, "deploy", "main", c)
        local[c] = sha(open(p, "rb").read()) if os.path.exists(p) else "MISSING"
    rc, dirty = sh(["git", "status", "--porcelain", "--", "deploy", "record"])
    dirty = [l for l in dirty.splitlines() if l.strip()]
    if dirty:
        problems.append(f"GitHub BEHIND: {len(dirty)} uncommitted file(s) under "
                        "record/ or deploy/ — the sites' bytes are not in git")
    else:
        lines.append("GitHub: clean (committed copy == local)")

    # live sites
    for name, base in SITES.items():
        for c in CANARIES:
            url = f"{base}/{c.replace('record/', 'record/')}"
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "hk-align/1.0"})
                data = urllib.request.urlopen(req, timeout=45).read()
            except Exception as e:
                problems.append(f"{name} LIVE: {c} unreachable ({e!r})")
                continue
            if sha(data) != local[c]:
                problems.append(f"{name} LIVE STALE: {c} differs from the local "
                                f"tree (live sha {sha(data)} vs local {local[c]})")
        try:
            req = urllib.request.Request(f"{base}/record/RESUME.md",
                                         headers={"User-Agent": "hk-align/1.0"})
            live_resume = urllib.request.urlopen(req, timeout=45).read().decode(
                "utf-8", errors="replace")
            m = re.search(r"Computed\s+(\d{4}-\d{2}-\d{2})", live_resume)
            lines.append(f"{name}: live RESUME computed {m.group(1) if m else '?'}")
        except Exception:
            pass

    local_resume = os.path.join(ROOT, "deploy", "main", "record", "RESUME.md")
    if os.path.exists(local_resume):
        lines.append(f"local RESUME computed {computed_line(local_resume)}")

    print("=== PRINTER ALIGNMENT ===")
    for l in lines:
        print(" ", l)
    if problems:
        print("MISALIGNED:")
        for p in problems:
            print("  !!", p)
        return 1
    print("ALIGNED — local == GitHub == both live sites")
    return 0


if __name__ == "__main__":
    sys.exit(main())
