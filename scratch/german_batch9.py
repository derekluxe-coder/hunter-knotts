#!/usr/bin/env python3
import sys as _sys
_sys.exit("RETIRED 14 Sep 2026: this script used the synchronous Transkribus path (no ink-profile check, no journal, no credit cap) - never-rule 8. Use: python tools/tk_broker.py submit <image> [--model N]; results collect via tk_broker.py collect.")
"""Batch 9: COMPLETE the death index — every remaining fiche-03 frame.
The right path after the Agnes false trail (rule 25 companion): if Agnes
Heinlein died in the lost months, the indexer may have seen them — her row
belongs under HEINLEIN (H) or BRÜNER. All letters get read; nothing skipped
without a dimension proof."""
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

WORK = []
for i in list(range(13, 19)) + [22] + list(range(26, 36)):
    WORK.append(('03161', '03_%04d' % i))

say(f'batch9 start: {len(WORK)} frames — completing the death index')
for vol, lbl in WORK:
    out_txt = f'{RES}/{vol}_{lbl}.txt'
    if os.path.exists(out_txt) and os.path.getsize(out_txt) > 100:
        say(f'skip {vol}_{lbl}')
        continue
    try:
        path = fetch(vol, lbl)
        if os.path.getsize(path) < 100000:
            from PIL import Image
            with Image.open(path) as im:
                w, h = im.size
            if h < 400:
                say(f'skip {vol}_{lbl} (film strip {w}x{h} — dimension proof)')
                open(out_txt, 'w', encoding='utf-8').write('[film strip]')
                continue
        xml, lines = tk_pipeline.read_image(path, title=f'{vol}_{lbl}.jpg')
        open(f'{RES}/{vol}_{lbl}.page.xml', 'w', encoding='utf-8').write(xml)
        open(out_txt, 'w', encoding='utf-8').write('\n'.join(lines))
        hit = any(k in ' '.join(lines).lower() for k in ['heinl', 'hainl', 'einle', 'brün', 'brun', 'agn'])
        say(f'READ {vol}_{lbl}: {len(lines)} lines' + (' *** HEINLEIN/AGNES HIT ***' if hit else ''))
    except Exception as e:
        say(f'FAIL {vol}_{lbl}: {str(e)[:150]}')
say('batch9 complete — index coverage check:')
os.system(f'python {ROOT}/scratch/no_guess.py || true')
