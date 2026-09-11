#!/usr/bin/env python3
"""ledger_status.py — the applied-work ledger on one line (plus warnings).

    python tools/ledger_status.py
    X items prepped | Y certified | Z registered | W deployed
    WARNING: N items prepped but unapplied for >24 hours
"""

import json
import os
import sys
import time
from pathlib import Path

os.environ["PYTHONUTF8"] = "1"
LEDGER = Path(r"C:\Users\derek\hunter-knotts\record\work_ledger.json")


def main() -> int:
    if not LEDGER.exists():
        print("work ledger MISSING — run tools/build_work_ledger.py")
        return 1
    items = json.loads(LEDGER.read_text(encoding="utf-8")).get("items", [])
    counts = {}
    for it in items:
        counts[it.get("status", "?")] = counts.get(it.get("status", "?"), 0) + 1
    print(" | ".join(f"{counts.get(k, 0)} {k}"
                     for k in ("prepped", "certified", "registered", "deployed")))
    old = [it for it in items
           if it.get("status") in ("prepped", "certified")
           and time.time() - float(it.get("created_ts", time.time())) > 86400]
    if old:
        print(f"WARNING: {len(old)} items prepped/certified but unapplied for >24 hours")
        for it in sorted(old, key=lambda i: float(i.get("created_ts", 0)))[:10]:
            age_d = (time.time() - float(it.get("created_ts", 0))) / 86400
            print(f"  {it['id']} [{it.get('status')}] {age_d:5.1f}d  {it.get('key', '')[:60]}")
        if len(old) > 10:
            print(f"  ... and {len(old) - 10} more")
    return 0


if __name__ == "__main__":
    sys.exit(main())
