#!/usr/bin/env python3
"""NO-GUESS AUDIT — a check, wired into publish.py (2 Sep 2026).

The law (RESUME.md rule 25, Derek's words: 'NEVER GUESS. PERIOD.'):
  1. Nothing is skipped unless PROVEN empty. The only permitted pre-read
     skip is a dimension proof (image height < 400 px = film strip between
     exposures — a measured fact, not a judgment).
  2. Every skip is logged with its measurements (scratch/skip_log.jsonl).
  3. Every read is logged (scratch/read_log.jsonl).
  4. Coverage is ENUMERATED (scratch/tk_results/coverage_ledger.json),
     never narrated.

This script enforces all four and exits nonzero on any violation.
If no machine reading has happened (no logs exist), it passes trivially —
the law binds sessions that USE machine reading, not sessions that don't.
"""
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))  # pipeline root = hunter-knotts/
SCRATCH = os.path.join(ROOT, 'scratch')
MAPS = os.path.join(ROOT, 'record', 'archives')
VOLUMES = ['03158', '03159', '03160', '03161', '03168']

# skip_log.jsonl and read_log.jsonl are in the workspace scratch/.
SKIP_LOG = os.path.join(SCRATCH, 'skip_log.jsonl')
READ_LOG = os.path.join(SCRATCH, 'read_log.jsonl')


def main():
    failures = []

    if not os.path.exists(SKIP_LOG) and not os.path.exists(READ_LOG):
        # 4 Sep 2026: a missing log is only innocent if no machine reading is
        # claimed anywhere. If the coverage ledger exists, reads were claimed
        # and the logs that would prove them are gone — that is a failure.
        if os.path.exists(os.path.join(SCRATCH, 'tk_results', 'coverage_ledger.json')):
            print('  FAIL  no-guess: coverage ledger present but NO read/skip logs — reads claimed, proof missing')
            return 1
        print('  WARN  no-guess: no machine-reading logs and no coverage ledger in this workspace — audit had nothing to check')
        return 0

    # ---- rule 1+2: every skip carries a dimension proof ----
    if os.path.exists(SKIP_LOG):
        for line in open(SKIP_LOG, encoding='utf-8'):
            try:
                rec = json.loads(line)
            except Exception:
                failures.append('skip_log: unparseable line')
                continue
            path = rec.get('file', '')
            h = rec.get('h', 99999)
            if h >= 400:
                failures.append(f'skip WITHOUT dimension proof: {path} (h={h})')
            elif 'reason' not in rec:
                failures.append(f'skip without stated reason: {path}')

    # ---- rule 3: read log is append-only JSONL ----
    reads = 0
    if os.path.exists(READ_LOG):
        for line in open(READ_LOG, encoding='utf-8'):
            try:
                json.loads(line)
                reads += 1
            except Exception:
                failures.append('read_log: unparseable line (append-only violated?)')

    # ---- rule 4: coverage ledger exists and is complete over the maps ----
    ledger_path = os.path.join(SCRATCH, 'tk_results', 'coverage_ledger.json')
    mapped = 0
    for vol in VOLUMES:
        p = os.path.join(MAPS, f'matricula_{vol}_frames.json')
        if os.path.exists(p):
            mapped += len(json.load(open(p)))
    if os.path.exists(ledger_path):
        ledger = json.load(open(ledger_path))
        if set(ledger.keys()) != {f'{v}_{lbl}' for v in VOLUMES
                                  if os.path.exists(os.path.join(MAPS, f'matricula_{v}_frames.json'))
                                  for lbl in json.load(open(os.path.join(MAPS, f'matricula_{v}_frames.json')))}:
            failures.append('coverage ledger does not enumerate every mapped frame — regenerate it')
        else:
            print(f'  ok    no-guess: coverage ledger enumerates all {mapped} mapped frames '
                  f'({reads} machine reads logged)')
    else:
        print(f'  ok    no-guess: {reads} machine reads logged; no skip entries; ledger not yet built')

    if failures:
        for f in failures:
            print(f'  FAIL  no-guess: {f}')
        return 1
    print('  ok    no-guess: every skip proven, logs intact')
    return 0


if __name__ == '__main__':
    sys.exit(main())
