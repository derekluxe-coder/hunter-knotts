"""Break-test: does daily_check.py actually FAIL on a forged queue ledger?

The new check is only worth having if it can fail, so this forges the ledger,
runs the real daily_check, and asserts it reports FAIL - then restores the
original bytes and proves the restore by sha256. The original is read once,
held in memory, and written back in a finally block; the hash is compared
before the script will report success, so a crash mid-test cannot leave the
record altered without saying so.
"""
import hashlib
import json
import os
import subprocess
import sys

ROOT = r"C:\Users\derek\hunter-knotts"
LEDGER = os.path.join(ROOT, "record", "queue_ledger.json")

original = open(LEDGER, "rb").read()
before = hashlib.sha256(original).hexdigest()
print("original ledger sha256 %s (%d bytes)" % (before[:16], len(original)))

results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(("PASS" if cond else "FAIL"), "|", name)


def run_daily():
    p = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "daily_check.py")],
                       cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=600)
    return p.returncode, (p.stdout or "") + (p.stderr or "")

try:
    # baseline: the real, intact ledger must NOT report a chain break
    rc, out = run_daily()
    check("intact ledger: no chain-break FAIL", "chain" not in out.lower()
          or "CHAIN BREAK" not in out)

    # forge it: flip a via-id, leaving the recorded chain hashes untouched
    led = json.loads(original.decode("utf-8"))
    if not led.get("movements"):
        raise SystemExit("REFUSED: ledger has no movements to forge - test is "
                         "meaningless, and silently passing it would be worse.")
    led["movements"][0]["via"] = "E9999"
    open(LEDGER, "w", encoding="utf-8").write(json.dumps(led, indent=1))

    rc, out = run_daily()
    check("forged ledger: daily_check FAILS", rc == 2)
    check("forged ledger: names the chain break", "CHAIN BREAK" in out)
    if "CHAIN BREAK" in out:
        for line in out.splitlines():
            if "CHAIN BREAK" in line:
                print("   ->", line.strip()[:150])
finally:
    open(LEDGER, "wb").write(original)
    after = hashlib.sha256(open(LEDGER, "rb").read()).hexdigest()
    check("original ledger restored byte-for-byte", after == before)
    if after != before:
        print("   *** THE LEDGER WAS NOT RESTORED. Expected %s got %s" % (before, after))

bad = [n for n, ok in results if not ok]
print("CHAIN-FAIL BREAK-TEST PASS" if not bad
      else "CHAIN-FAIL BREAK-TEST: %d FAILURE(S)" % len(bad))
sys.exit(1 if bad else 0)
