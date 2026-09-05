#!/usr/bin/env python3
"""NO-GUESS ENFORCEMENT: coverage ledger + skip audit.

Rule (Derek, 2 Sep 2026): nothing is skipped unless PROVEN empty; every skip
is logged with its measurements so any session can audit the judgment.

What this script does:
1. COVERAGE LEDGER: every frame label in every volume map vs what is on disk.
2. SKIP AUDIT: every file logged as skipped/failed in german_batch.log must
   either exist as a read transcript, or carry a dimension PROOF (film strip).
3. Exits nonzero and says so loudly if anything is skipped without proof.
"""
import json
import math
import os
import re
import sys

ROOT = 'C:/Users/derek/hunter-knotts'
CAL = ROOT + '/scratch/calibration'
RES = ROOT + '/scratch/tk_results'
MAPS = ROOT + '/record/archives'

VOLUMES = ['03158', '03159', '03160', '03161', '03168']

def main():
    failures = []
    # ---- 1. coverage ledger ----
    ledger = {}
    for vol in VOLUMES:
        m = json.load(open(f'{MAPS}/matricula_{vol}_frames.json'))
        for label in m:
            key = f'{vol}_{label}'
            disk = f'{CAL}/{vol}_{label}.jpg'
            txt = None
            for cand in (f'{RES}/{vol}_{label}.txt', f'{RES}/{vol}_{label}_deathindex.txt'):
                if os.path.exists(cand):
                    txt = cand
                    break
            ledger[key] = 'read' if txt else ('downloaded' if os.path.exists(disk) else 'not_fetched')

    counts = {}
    for v in ledger.values():
        counts[v] = counts.get(v, 0) + 1
    print('COVERAGE LEDGER (all mapped frames):')
    for k, v in sorted(counts.items()):
        print(f'  {k:12}: {v}')
    json.dump(ledger, open(f'{RES}/coverage_ledger.json', 'w'), indent=1, sort_keys=True)
    print('  written to scratch/tk_results/coverage_ledger.json')

    # ---- 2. skip audit ----
    print('\nSKIP AUDIT (from german_batch.log):')
    if os.path.exists(f'{ROOT}/scratch/german_batch.log'):
        for line in open(f'{ROOT}/scratch/german_batch.log', encoding='utf-8'):
            m = re.search(r'(?:skip|FAIL) (\d{5})_(\d{4})(?: \(cover/blank page, (\d+) bytes\))?', line)
            if not m:
                continue
            vol, lbl, size = m.group(1), m.group(2), m.group(3)
            path = f'{CAL}/{vol}_{lbl}.jpg'
            txt = f'{RES}/{vol}_{lbl}.txt'
            if os.path.exists(txt):
                continue  # eventually read - fine
            if not os.path.exists(path):
                failures.append(f'{vol}_{lbl}: skipped/failed and no image on disk')
                continue
            from PIL import Image
            im = Image.open(path)
            w, h = im.size
            px = list(im.convert('L').resize((200, 200)).getdata())
            mean = sum(px) / len(px)
            std = math.sqrt(sum((p - mean) ** 2 for p in px) / len(px))
            if h < 400:
                print(f'  {vol}_{lbl}: PROVEN FILM STRIP ({w}x{h}px) - nothing to miss')
            else:
                failures.append(f'{vol}_{lbl}: skipped WITHOUT dimension proof ({w}x{h}px, std {std:.0f})')

    # ---- verdict ----
    print()
    if failures:
        print('NO-GUESS VIOLATIONS (fix before continuing):')
        for f in failures:
            print('  !!', f)
        sys.exit(1)
    print('NO-GUESS AUDIT CLEAN: every skip carries proof, coverage is enumerated.')

if __name__ == '__main__':
    main()
