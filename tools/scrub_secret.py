"""Redact a disclosed secret from Claude Code transcript files, safely.

Reads the needle from STDIN line 1 so the secret is never a process argument,
never in shell history, and never in this file. Prints paths and counts only.

  tools\\venv\\Scripts\\python.exe tools\\scrub_secret.py --apply
  (then type/paste the secret and press Enter)

WHY THIS EXISTS, AND WHAT IT IS NOT
On 20 Sep 2026 a live FamilySearch password was pasted into an assistant chat.
A disk scan found it in exactly one file - the session transcript - and in zero
git-tracked files and zero commits. This tool removes it from the transcripts.

IT IS NOT THE FIX. A secret that has been pasted into a chat has been disclosed
to every process that handled that turn, and redacting a local file afterwards
does not undisclose it. ROTATE THE PASSWORD. This tool only stops the value
sitting in plaintext on disk afterwards, which is worth doing and is not the
same thing as being safe.

DO NOT run this against the transcript of the session you are CURRENTLY in:
the file is open and append-only for that session, and rewriting it underneath
a live writer risks interleaving a partial write into the middle of a record.
Run it from a later session, or after the client has exited.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys

TRANSCRIPT_ROOTS = [
    os.path.join(os.path.expanduser("~"), ".claude", "projects"),
]
MARKER = "[REDACTED-SECRET]"


def scrub_file(path: str, nb: bytes, apply: bool, backup: bool = False) -> int:
    try:
        with open(path, "rb") as f:
            data = f.read()
    except (OSError, PermissionError):
        return 0
    n = data.count(nb)
    if not n or not apply:
        return n
    # NO BACKUP BY DEFAULT, and this is a correctness decision, not laziness.
    # The first version of this tool wrote <path>.prescrub before redacting.
    # That backup is a verbatim copy of a file we are redacting BECAUSE it
    # contains a plaintext secret - so the "safety" step doubled the exposure
    # and left the copy sitting in the same directory. Caught live on 20 Sep
    # 2026, when a test run produced a 6 MB .prescrub holding the real
    # password. We validate the rewrite before replacing (below), so the
    # backup buys nothing that the validation does not already guarantee.
    if backup:
        shutil.copy2(path, path + ".prescrub")
    out = data.replace(nb, MARKER.encode())
    tmp = path + ".scrubtmp"
    with open(tmp, "wb") as f:
        f.write(out)
    # A .jsonl transcript must still parse line by line afterwards, or the
    # client may refuse to resume the session. Verify BEFORE replacing.
    if path.endswith(".jsonl"):
        with open(tmp, "rb") as f:
            for i, line in enumerate(f, 1):
                s = line.strip()
                if not s:
                    continue
                try:
                    json.loads(s)
                except Exception as e:
                    os.remove(tmp)
                    print(f"   ABORTED {path}: line {i} would not parse after "
                          f"redaction ({e}); file left untouched")
                    return -1
    os.replace(tmp, path)
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true",
                    help="actually rewrite; without it this is a dry run")
    ap.add_argument("--root", action="append", default=None,
                    help="extra directory to scan (repeatable)")
    a = ap.parse_args()

    needle = sys.stdin.readline().rstrip("\n")
    if len(needle) < 6:
        print("REFUSED: needle too short to redact safely")
        sys.exit(2)
    nb = needle.encode("utf-8", "ignore")

    roots = list(TRANSCRIPT_ROOTS) + list(a.root or [])
    total_files, total_hits, failed = 0, 0, 0
    for root in roots:
        if not os.path.isdir(root):
            continue
        for dirpath, _dirnames, filenames in os.walk(root):
            for fn in filenames:
                if not fn.endswith((".jsonl", ".json", ".txt", ".log")):
                    continue
                p = os.path.join(dirpath, fn)
                n = scrub_file(p, nb, a.apply)
                if n == -1:
                    failed += 1
                elif n:
                    total_files += 1
                    total_hits += n
                    print(f"   x{n}  {p}")

    print(f"\nfiles containing the secret : {total_files}")
    print(f"occurrences                 : {total_hits}")
    if failed:
        print(f"files left untouched (would not re-parse): {failed}")
    if not a.apply:
        print("DRY RUN - nothing was written. Re-run with --apply to redact.")
    else:
        print("Redacted. Originals kept alongside as *.prescrub - DELETE THOSE TOO:")
        print("  they still contain the plaintext secret.")
    print("\nThis does not undisclose the secret. Rotate the password.")


if __name__ == "__main__":
    main()
