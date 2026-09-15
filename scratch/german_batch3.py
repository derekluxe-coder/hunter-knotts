#!/usr/bin/env python3
import sys as _sys
_sys.exit("RETIRED 14 Sep 2026: this script used the synchronous Transkribus path (no ink-profile check, no journal, no credit cap) - never-rule 8. Use: python tools/tk_broker.py submit <image> [--model N]; results collect via tk_broker.py collect.")
"""Batch 3: fiche 09+ identification + the Agnes page re-read."""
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
    url = base64.urlsafe_b64decode(m[label] + '==').decode()
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    data = urllib.request.urlopen(req, timeout=180).read()
    open(path, 'wb').write(data)
    say(f'downloaded {volume}_{label} ({len(data)} bytes)')
    return path

WORK = [
    ('03160', '09_0001'), ('03160', '09_0006'), ('03160', '09_0012'),   # unknown fiche 09
    ('03160', '10_0001'),                                                 # unknown fiche 10
]

say(f'batch3 start: index-page re-read + fiche 09/10 probes')
# local file first (Agnes page right half)
try:
    xml, lines = tk_pipeline.read_image(f'{RES}/crop_030009_rightpage.jpg', title='p128_agnes_half.jpg')
    open(f'{RES}/p128_agnes_half.page.xml', 'w', encoding='utf-8').write(xml)
    open(f'{RES}/p128_agnes_half.txt', 'w', encoding='utf-8').write('\n'.join(lines))
    say(f'READ p128_agnes_half: {len(lines)} lines | first: ' + ' / '.join(lines[:5])[:200])
except Exception as e:
    say(f'FAIL p128_agnes_half: {str(e)[:150]}')

for vol, lbl in WORK:
    out_txt = f'{RES}/{vol}_{lbl}.txt'
    if os.path.exists(out_txt) and os.path.getsize(out_txt) > 100:
        say(f'skip {vol}_{lbl}')
        continue
    try:
        path = fetch(vol, lbl)
        xml, lines = tk_pipeline.read_image(path, title=f'{vol}_{lbl}.jpg')
        open(f'{RES}/{vol}_{lbl}.page.xml', 'w', encoding='utf-8').write(xml)
        open(out_txt, 'w', encoding='utf-8').write('\n'.join(lines))
        say(f'READ {vol}_{lbl}: {len(lines)} lines | first: ' + ' / '.join(lines[:5])[:200])
    except Exception as e:
        say(f'FAIL {vol}_{lbl}: {str(e)[:150]}')
say('batch3 complete')
