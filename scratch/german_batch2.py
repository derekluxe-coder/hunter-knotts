#!/usr/bin/env python3
import sys as _sys
_sys.exit("RETIRED 14 Sep 2026: this script used the synchronous Transkribus path (no ink-profile check, no journal, no credit cap) - never-rule 8. Use: python tools/tk_broker.py submit <image> [--model N]; results collect via tk_broker.py collect.")
"""Batch 2: deep volumes (03158/03159, 1641-1746) structure probes + the 1703 marriage."""
import base64
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tk_pipeline

ROOT = 'C:/Users/derek/hunter-knotts'
CAL = ROOT + '/scratch/calibration'
RES = ROOT + '/scratch/tk_results'
LOG = open(ROOT + '/scratch/german_batch.log', 'a', encoding='utf-8')

def say(msg):
    LOG.write(__import__('time').strftime('%H:%M:%S ') + msg + '\n')
    LOG.flush()
    print(msg, flush=True)

def fetch(volume, label):
    path = f'{CAL}/{volume}_{label}.jpg'
    if os.path.exists(path) and os.path.getsize(path) > 20000:
        return path
    m = json.load(open(f'{ROOT}/record/archives/matricula_{volume}_frames.json'))
    url = base64.urlsafe_b64decode(m[label] + '==').decode()
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    data = urllib.request.urlopen(req, timeout=180).read()
    open(path, 'wb').write(data)
    say(f'downloaded {volume}_{label} ({len(data)} bytes)')
    return path

WORK = [
    ('03159', '04_0011'),  # the 1703 Lang x Eva Baumeinin marriage (existing image_pending debt, E0203)
    ('03158', '01_0001'), ('03158', '01_0003'), ('03158', '01_0006'),
    ('03159', '01_0001'), ('03159', '01_0004'), ('03159', '01_0008'),
]

say(f'batch2 start: {len(WORK)} frames')
for vol, lbl in WORK:
    out_txt = f'{RES}/{vol}_{lbl}.txt'
    if os.path.exists(out_txt) and os.path.getsize(out_txt) > 100:
        say(f'skip {vol}_{lbl} (exists)')
        continue
    try:
        path = fetch(vol, lbl)
        xml, lines = tk_pipeline.read_image(path, title=f'{vol}_{lbl}.jpg')
        open(f'{RES}/{vol}_{lbl}.page.xml', 'w', encoding='utf-8').write(xml)
        open(out_txt, 'w', encoding='utf-8').write('\n'.join(lines))
        say(f'READ {vol}_{lbl}: {len(lines)} lines | first: ' + ' / '.join(lines[:4])[:150])
    except Exception as e:
        say(f'FAIL {vol}_{lbl}: {str(e)[:150]}')
say('batch2 complete')
