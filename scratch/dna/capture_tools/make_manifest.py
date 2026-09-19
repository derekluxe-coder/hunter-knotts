"""Manifest generator + record tamper-seal checker. Two jobs, zero hand-typed
numbers (the project's own law):
  python make_manifest.py            -> scan dna/gedmatch, dna/ftdna, dna/public
                                        and (re)write dna/gedmatch/MANIFEST.md
                                        with file, bytes, sha256, row/entry count,
                                        mtime per artifact.
  python make_manifest.py --seal     -> re-md5 record/ + dna/ and diff against
                                        the before-capture manifest; print
                                        VERDICT: SEAL INTACT or the drifted files.
Rows counted for .csv (lines-1), .json (top-level length or ['matches'] length),
.zip (entry count) — anything else reports '-'. Manifest itself excluded.
"""
import sys, os, json, hashlib, datetime, zipfile, argparse

ROOT = r"C:\Users\derek\hunter-knotts"
SCAN_DIRS = [os.path.join(ROOT, "dna", d) for d in ("gedmatch", "ftdna", "public")]
MANIFEST = os.path.join(ROOT, "dna", "gedmatch", "MANIFEST.md")
BEFORE = os.path.join(ROOT, "scratch", "dna", "_pre_gedmatch_capture_20260918.md5")

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def count_rows(p):
    ext = p.rsplit(".", 1)[-1].lower()
    try:
        if ext == "csv":
            with open(p, "r", encoding="utf-8-sig", errors="replace") as f:
                return max(sum(1 for _ in f) - 1, 0)
        if ext == "json":
            d = json.load(open(p, encoding="utf-8"))
            if isinstance(d, list):
                return len(d)
            if isinstance(d, dict):
                for k in ("matches", "results", "requests"):
                    if isinstance(d.get(k), list):
                        return len(d[k])
                return len(d)
        if ext == "zip":
            with zipfile.ZipFile(p) as z:
                return len(z.namelist())
    except Exception:
        return None
    return None

def scan():
    rows = []
    for d in SCAN_DIRS:
        if not os.path.isdir(d):
            continue
        for dp, _, fn in os.walk(d):
            for f in sorted(fn):
                p = os.path.join(dp, f)
                if os.path.abspath(p) == os.path.abspath(MANIFEST):
                    continue
                rel = os.path.relpath(p, ROOT)
                rows.append((rel, os.path.getsize(p), sha256(p),
                             count_rows(p),
                             datetime.datetime.utcfromtimestamp(os.path.getmtime(p)).strftime("%Y-%m-%dT%H:%M:%SZ")))
    with open(MANIFEST, "w", newline="\n") as f:
        f.write("# DNA capture manifest — generated, never hand-typed\n")
        f.write(f"# Regenerated {datetime.datetime.utcnow().isoformat()}Z by make_manifest.py\n\n")
        f.write("| file | bytes | sha256 (first 16) | rows/entries | captured (UTC) |\n|---|---|---|---|---|\n")
        for rel, b, h, r, t in rows:
            f.write(f"| {rel} | {b} | {h[:16]} | {r if r is not None else '-'} | {t} |\n")
    print(f"MANIFEST: {len(rows)} artifacts -> {MANIFEST}")
    return rows

def seal(baseline):
    now = {}
    for root in ("record", "dna"):
        for dp, _, fn in os.walk(os.path.join(ROOT, root)):
            for f in fn:
                p = os.path.join(dp, f)
                now[os.path.relpath(p, ROOT).replace("\\", "/")] = hashlib.md5(open(p, "rb").read()).hexdigest()
    before = {}
    for line in open(baseline, encoding="utf-8"):
        line = line.strip()
        if line.startswith("#") or not line:
            continue
        h, _, p = line.partition("  ")
        before[p.replace("\\", "/")] = h
    drift = [p for p, h in before.items() if now.get(p.replace("\\", "/")) != h]
    missing = [p for p in before if p.replace("\\", "/") not in now]
    if not drift and not missing:
        print("VERDICT: SEAL INTACT — every pre-capture record/dna file byte-identical "
              f"({len(before)} files checked)")
        return 0
    for p in drift:
        print("DRIFTED:", p)
    for p in missing:
        print("MISSING:", p)
    return 1

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seal", action="store_true")
    ap.add_argument("--baseline", default=None,
                    help="seal baseline md5 file; default = newest scratch/dna/_pre_gedmatch_capture*.md5")
    args = ap.parse_args()
    if args.seal:
        if not args.baseline:
            import glob
            cands = sorted(glob.glob(os.path.join(ROOT, "scratch", "dna", "_pre_gedmatch_capture*.md5")))
            assert cands, "no baseline manifest found"
            args.baseline = cands[-1]
        print("baseline:", args.baseline)
        sys.exit(seal(args.baseline))
    scan()
