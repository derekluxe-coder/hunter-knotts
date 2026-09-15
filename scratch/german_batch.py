#!/usr/bin/env python3
import sys as _sys
_sys.exit("RETIRED 14 Sep 2026: this script used the synchronous Transkribus path (no ink-profile check, no journal, no credit cap) - never-rule 8. Use: python tools/tk_broker.py submit <image> [--model N]; results collect via tk_broker.py collect.")
"""Continuous German-records batch worker.

Downloads Matricula frames, runs each through the Transkribus pipeline
(Text Titan II), saves transcripts. Runs until the worklist is done.
Progress log: scratch/german_batch.log
"""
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

def frame_url(volume, label):
    m = json.load(open(f'{ROOT}/record/archives/matricula_{volume}_frames.json'))
    return base64.urlsafe_b64decode(m[label] + '==').decode()

def fetch(volume, label):
    path = f'{CAL}/{volume}_{label}.jpg'
    if os.path.exists(path) and os.path.getsize(path) > 50000:
        return path
    req = urllib.request.Request(frame_url(volume, label), headers={'User-Agent': 'Mozilla/5.0'})
    data = urllib.request.urlopen(req, timeout=180).read()
    open(path, 'wb').write(data)
    say(f'downloaded {volume}_{label} ({len(data)} bytes)')
    return path

WORK = []
for lbl in ['%04d' % i for i in range(0, 10)]:
    WORK.append(('03161', '03_' + lbl))
for lbl in ['02_0003', '02_0005', '02_0034', '02_0052']:
    WORK.append(('03168', lbl))
for lbl in ['08_0023', '08_0024']:
    WORK.append(('03160', lbl))

say(f'batch start: {len(WORK)} frames')
for vol, lbl in WORK:
    out_txt = f'{RES}/{vol}_{lbl}.txt'
    if os.path.exists(out_txt) and os.path.getsize(out_txt) > 100:
        say(f'skip {vol}_{lbl} (transcript exists)')
        continue
    try:
        path = fetch(vol, lbl)
        xml, lines = tk_pipeline.read_image(path, title=f'{vol}_{lbl}.jpg')
        open(f'{RES}/{vol}_{lbl}.page.xml', 'w', encoding='utf-8').write(xml)
        open(out_txt, 'w', encoding='utf-8').write('\n'.join(lines))
        say(f'READ {vol}_{lbl}: {len(lines)} lines')
    except Exception as e:
        say(f'FAIL {vol}_{lbl}: {str(e)[:150]}')
say('batch complete')
