#!/usr/bin/env python3
import sys as _sys
_sys.exit("RETIRED 14 Sep 2026: this script used the synchronous Transkribus path (no ink-profile check, no journal, no credit cap) - never-rule 8. Use: python tools/tk_broker.py submit <image> [--model N]; results collect via tk_broker.py collect.")
"""Batch 7: the p.111 and p.147 Brünner sheet targets + true M-section for Mehling."""
import base64
import json
import os
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tk_pipeline

ROOT = 'C:/Users/derek/hunter-knotts'
CAL = ROOT + '/scratch/calibration'
RES = ROOT + '/scratch/tk_results'
LOG = open(ROOT + '/scratch/german_batch.log', 'a', encoding='utf-8')

def say(msg):
    LOG.write(time.strftime('%H:%M:%S ') + msg + '\n')
    LOG.flush()
    print(msg, flush=True)

def fetch(volume, label):
    path = f'{CAL}/{volume}_{label}.jpg'
    if os.path.exists(path) and os.path.getsize(path) > 20000:
        return path
    m = json.load(open(f'{ROOT}/record/archives/matricula_{volume}_frames.json'))
    if label not in m:
        raise KeyError(label)
    url = base64.urlsafe_b64decode(m[label] + '==').decode()
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    data = urllib.request.urlopen(req, timeout=180).read()
    open(path, 'wb').write(data)
    say(f'downloaded {volume}_{label} ({len(data)} bytes)')
    return path

WORK = [
    ('03168', '02_0033'), ('03168', '02_0035'),   # sheets ~p.109-114 (the p.111 Brüner ref)
    ('03168', '03_0000'), ('03168', '03_0001'),   # sheets ~p.147-150 (the p.147 ref)
    ('03168', '01_0016'), ('03168', '01_0017'),   # index M-section (Mehling hunt)
]

say(f'batch7 start: {len(WORK)} frames')
for vol, lbl in WORK:
    out_txt = f'{RES}/{vol}_{lbl}.txt'
    if os.path.exists(out_txt) and os.path.getsize(out_txt) > 100:
        say(f'skip {vol}_{lbl}')
        continue
    try:
        path = fetch(vol, lbl)
        if os.path.getsize(path) < 100000:
            say(f'skip {vol}_{lbl} (cover/blank page, {os.path.getsize(path)} bytes)')
            open(out_txt, 'w', encoding='utf-8').write('[cover page]')
            continue
        xml, lines = tk_pipeline.read_image(path, title=f'{vol}_{lbl}.jpg')
        open(f'{RES}/{vol}_{lbl}.page.xml', 'w', encoding='utf-8').write(xml)
        open(out_txt, 'w', encoding='utf-8').write('\n'.join(lines))
        hit = any(k in ' '.join(lines).lower() for k in ['brün', 'brun', 'mehling', 'meling', 'mahling', 'schaffner', 'werb'])
        say(f'READ {vol}_{lbl}: {len(lines)} lines' + (' *** HIT ***' if hit else ''))
    except Exception as e:
        say(f'FAIL {vol}_{lbl}: {str(e)[:150]}')
say('batch7 complete')
