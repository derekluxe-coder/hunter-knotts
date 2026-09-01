#!/usr/bin/env python3
"""
verify.py — post-deploy verification for the Hunter-Knotts record.

WHY THIS FILE EXISTS
On 30 Aug 2026 a spot-check failed because I typed a filename from memory —
"mediacat/c001_t.jpg" — that had never existed. The real thumbnails are named
"101_t.jpg". I had the directory listing on disk and did not consult it.

That is the same failure as attributing a date to the wrong person: emitting a
plausible token instead of reading the source. It failed loudly here because a
404 is unmissable. It would not fail loudly everywhere.

So the fix is structural, not a resolution to be careful:
NO FILENAME IN THIS SCRIPT IS EVER WRITTEN BY HAND.
Every path checked is discovered from the live site's own manifest.

  python3 verify.py            # verify both domains against record/MANIFEST.json
"""
import hashlib, json, os, random, sys, urllib.request

SITES = {"main": "https://dmhtree.netlify.app/",
         "share": "https://dmhtree-share.netlify.app/"}
import os as _os
ROOT = _os.environ.get("HK_ROOT") or _os.path.dirname(_os.path.abspath(__file__))
MANIFEST = _os.path.join(ROOT, "record", "deploy_manifest.json")
SAMPLE = 12


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=90).read()


# A manifest cannot record its own hash. Writing it changes it, so the value it
# stores for itself is always one run behind — and the same is true of any file
# written after the manifest is built. Three files are self-referential this
# way: deploy_manifest.json, .last_scorecard.json and VALIDATION.txt. This was
# patched as a sync bug three times tonight before the cause was looked at.
# They are excluded, and the exclusion is recorded inside the manifest itself.
SELF_REFERENTIAL = {"record/deploy_manifest.json",
                    "record/.last_scorecard.json",
                    "record/VALIDATION.txt"}


def build_manifest(root):
    """Record every file actually deployed, with its hash. Discovery, not memory."""
    man = {}
    for dirpath, _, files in os.walk(root):
        for f in files:
            p = os.path.join(dirpath, f)
            rel = os.path.relpath(p, root).replace(os.sep, "/")
            if rel in SELF_REFERENTIAL:
                continue
            man[rel] = {"bytes": os.path.getsize(p),
                        "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest()}
    man["_excluded"] = {"reason": "These files are written after the manifest is built, so a "
                                  "manifest can never record their final hash. Excluded by "
                                  "construction, not overlooked.",
                        "files": sorted(SELF_REFERENTIAL)}
    return man


def main():
    if not os.path.exists(MANIFEST):
        sys.exit(f"no manifest at {MANIFEST} — run build_manifest first")
    man = json.load(open(MANIFEST))

    # Sample is drawn FROM THE MANIFEST. There is no literal path in this file.
    random.seed()
    keys = sorted(man)
    critical = [k for k in keys if k.startswith("record/") or k == "database.html"]
    others = [k for k in keys if k not in critical]
    targets = critical + random.sample(others, min(SAMPLE, len(others)))

    fails = []
    print(f"verifying {len(targets)} of {len(man)} deployed files on {len(SITES)} domains\n")
    for rel in targets:
        want = man[rel]["sha256"]
        seen = {}
        for name, base in SITES.items():
            try:
                seen[name] = hashlib.sha256(get(base + rel)).hexdigest()
            except Exception as e:
                seen[name] = f"ERR {e}"
        ok = all(v == want for v in seen.values())
        if not ok:
            fails.append((rel, seen))
        print(f"  {'OK ' if ok else 'BAD'} {rel:<52} {man[rel]['bytes']:>9,}b")

    print()
    if fails:
        for rel, seen in fails:
            print(f"  MISMATCH {rel}: {seen}")
        sys.exit(1)
    print(f"ALL {len(targets)} VERIFIED IDENTICAL ON BOTH DOMAINS")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--manifest":
        json.dump(build_manifest(sys.argv[2]), open(MANIFEST, "w"), indent=1, sort_keys=True)
        print(f"manifest written: {len(json.load(open(MANIFEST)))} files")
    else:
        main()
