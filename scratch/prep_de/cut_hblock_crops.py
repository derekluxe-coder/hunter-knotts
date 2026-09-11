#!/usr/bin/env python3
"""Prep-de: cut H-block evidence crops for the record session (free, local).

1. Row bands around every Heinlein-shape machine candidate on
   03161_03_0018 (fresh Sep-10 read) and 03161_03_0019 (Sep-2 finding aid),
   cut at 2x from the full-res frames using PAGE-XML line coords.
2. The 03168_01_0012 H-block: right half (the H surname list) at native
   scale and the bottom-left H-heading strip at 2x.

All crops logged to scratch/mcp_crops/manifest.jsonl. base_id is a source
reference (matricula:/tk:), not a reading-server IIIF key — noted in the
handoff. Prep lane: lead material only, nothing here is a fact."""
import datetime
import json
import os
import xml.etree.ElementTree as ET
from PIL import Image

SCRATCH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CROPS = os.path.join(SCRATCH, 'mcp_crops')
MANIFEST = os.path.join(CROPS, 'manifest.jsonl')

JOBS = [
    {   # fresh Sep-10 read, coords absolute over the 3096x2748 spread
        'frame': 'calibration/03161_03_0018.jpg',
        'xml': 'tk_results/03161_03_0018.page.xml',
        'base_id': 'tk:03161_03_0018',
        'want': ['hilsmandel', 'hilfwandel', 'haffeter', 'hüwich'],
        'x0': 1550, 'x1': 3096,          # right page, full row width
        'pad': 90, 'scale': 2,
        'purpose': 'prep_de: Heinlein-candidate cell, 03161_03_0018 H block '
                   '(right page, Familien-Namen column), Titan II read=%r',
    },
    {   # Sep-2 finding-aid read; imageFilename differs but same frame scan
        'frame': 'calibration/03161_03_0019.jpg',
        'xml': 'tk_results/03161_03_0019_deathindex7783.page.xml',
        'base_id': 'tk:03161_03_0019',
        'want': ['hüllmendt', 'Hilmendel', 'husslin', 'Husslein'],
        'x0': 150, 'x1': 1528,           # left page, full row width
        'pad': 90, 'scale': 2,
        'purpose': 'prep_de: Heinlein-candidate cell, 03161_03_0019 H block '
                   '(left page), Sep-2 finding-aid read=%r',
    },
]


def line_regions(xml_path):
    root = ET.parse(os.path.join(SCRATCH, xml_path)).getroot()
    out = []
    for tl in root.iter():
        if not tl.tag.endswith('TextLine'):
            continue
        got = ''
        for u in tl.iter():
            if u.tag.endswith('Unicode') and u.text:
                got = u.text.strip()
                break
        coords = ''
        for c in tl.iter():
            if c.tag.endswith('Coords'):
                coords = c.attrib.get('points', '')
                break
        if got and coords:
            pts = [tuple(int(v) for v in p.split(',')) for p in coords.split()]
            out.append((got, min(x for x, y in pts), max(x for x, y in pts),
                        min(y for x, y in pts), max(y for x, y in pts)))
    return out


def log(rec):
    with open(MANIFEST, 'a', encoding='utf-8') as f:
        f.write(json.dumps(rec) + '\n')


stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
cut = 0
for job in JOBS:
    img_path = os.path.join(SCRATCH, job['frame'])
    with Image.open(img_path) as im:
        W, H = im.size
        for want in job['want']:
            hits = [r for r in line_regions(job['xml']) if r[0] == want]
            if not hits:
                print('MISS %s on %s' % (want, job['frame']))
                continue
            for (text, x0, x1, y0, y1) in hits:
                rx0 = max(0, min(job['x0'], x0 - 40))
                rx1 = min(W, job['x1'])
                ry0 = max(0, y0 - job['pad'])
                ry1 = min(H, y1 + job['pad'])
                rw, rh = rx1 - rx0, ry1 - ry0
                with Image.open(img_path) as src:
                    band = src.crop((rx0, ry0, rx1, ry1))
                dw, dh = rw * job['scale'], rh * job['scale']
                band = band.resize((dw, dh), Image.LANCZOS)
                fn = os.path.join(CROPS, 'crop_%s_%02d.jpg' % (stamp, cut))
                band.save(fn, quality=92)
                log({'ts': datetime.datetime.now().isoformat(timespec='seconds'),
                     'base_id': job['base_id'],
                     'region': [rx0, ry0, rw, rh],
                     'scale': job['scale'], 'native': [rw, rh],
                     'delivered': [dw, dh], 'file': fn,
                     'purpose': job['purpose'] % text})
                print('CUT %-12s %s y%d-%d -> %s' % (text, job['frame'], ry0, ry1, os.path.basename(fn)))
                cut += 1

# 03168_01_0012 H-block: right half (H list) native + bottom-left H heading 2x
f12 = os.path.join(SCRATCH, 'matricula', '03168_01_0012.jpg')
with Image.open(f12) as im:
    W, H = im.size
    regions = [
        ('right-half H surname list', 1660, 0, W - 1660, H, 1),
        ('bottom-left H heading + first H rows', 0, 1950, 1660, H - 1950, 2),
    ]
    for label, rx0, ry0, rw, rh, sc in regions:
        with Image.open(f12) as src:
            band = src.crop((rx0, ry0, rx0 + rw, ry0 + rh))
        dw, dh = rw * sc, rh * sc
        band = band.resize((dw, dh), Image.LANCZOS)
        fn = os.path.join(CROPS, 'crop_%s_%02d.jpg' % (stamp, cut))
        band.save(fn, quality=92)
        log({'ts': datetime.datetime.now().isoformat(timespec='seconds'),
             'base_id': 'matricula:03168_01_0012',
             'region': [rx0, ry0, rw, rh], 'scale': sc, 'native': [rw, rh],
             'delivered': [dw, dh], 'file': fn,
             'purpose': 'prep_de: 03168 family-book surname index H block, '
                        'frame 0012 (%s); frame 0013 starts I/J' % label})
        print('CUT 0012 %-38s -> %s' % (label, os.path.basename(fn)))
        cut += 1
print('DONE', cut, 'crops')
