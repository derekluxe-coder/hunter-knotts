#!/usr/bin/env python3
"""verify_all.py - ONE command: is the whole record correct, and live on BOTH sites?

Runs every mechanical correctness + application check there is and prints PASS or
FAIL for each, then a single final verdict. Nothing here is a spot-check: every
filename is read from the record or the live manifest, never typed.

  1. ATTRIBUTION (record)  - no document sits on a person it is not attributed to
                             (rules/checks/check_attribution.py)
  2. INTEGRITY             - structure sound: ahnentafel, dates, sources resolve
                             (integrity.py)
  3. LIVE == RECORD        - both dmhtree + dmhtree-share carry the record
                             byte-for-byte (verify.py, hash per deployed file)
  4. ATTRIBUTION (LIVE)    - the guard re-run against the data actually downloaded
                             from both live sites (belt and suspenders on 1 + 3)

Exit 0 only if all pass.

  python3 verify_all.py             full run (stages 3-4 need network)
  python3 verify_all.py --offline   skip the two live-network stages
"""
import json, os, subprocess, sys, urllib.request

ROOT = os.environ.get("HK_ROOT") or os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
SITES = {"main": "https://dmhtree.netlify.app/", "share": "https://dmhtree-share.netlify.app/"}
results = []


def stage(name, ok, detail=""):
    results.append((name, ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f"   {detail}" if detail else ""))


def last_line(s):
    ls = [x for x in (s or "").strip().splitlines() if x.strip()]
    return ls[-1].strip() if ls else ""


r = subprocess.run([PY, os.path.join(ROOT, "rules", "checks", "check_attribution.py"),
                    os.path.join(ROOT, "out", "persons_joined.json"),
                    os.path.join(ROOT, "record", "sources.json")], capture_output=True, text=True)
stage("attribution (record)", r.returncode == 0, last_line(r.stdout))

r = subprocess.run([PY, os.path.join(ROOT, "integrity.py")], capture_output=True, text=True,
                   env={**os.environ, "HK_ROOT": ROOT})
stage("structural integrity", r.returncode == 0, "integrity.py exit %d" % r.returncode)

if "--offline" not in sys.argv:
    r = subprocess.run([PY, os.path.join(ROOT, "verify.py")], capture_output=True, text=True,
                       env={**os.environ, "HK_ROOT": ROOT})
    stage("live == record (both sites)", r.returncode == 0, last_line(r.stdout))

    def get(url):
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        return urllib.request.urlopen(req, timeout=90).read()
    sys.path.insert(0, os.path.join(ROOT, "rules", "checks"))
    import check_attribution as attr
    live_ok, detail = True, []
    for label, base in SITES.items():
        try:
            pj = json.loads(get(base + "record/persons_joined.json"))
            sc = json.loads(get(base + "record/sources.json"))
            errs = attr.evaluate(pj, sc)
            live_ok = live_ok and not errs
            detail.append(f"{label}={len(errs)}")
        except Exception as e:
            live_ok = False
            detail.append(f"{label}=ERR:{e}")
    stage("attribution (LIVE both sites)", live_ok, " ".join(detail) + " violations")

allok = all(ok for _, ok in results)
print("\n" + "=" * 56)
print("VERDICT: " + ("ALL PASS - record is correct and live on both sites"
                     if allok else "FAIL - fix the [FAIL] line(s); nothing is trustworthy until green"))
sys.exit(0 if allok else 1)
