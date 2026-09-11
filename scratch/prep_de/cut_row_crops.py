#!/usr/bin/env python3
"""Prep-de: generalized row-band cropper. Cuts 2x row bands around every
PAGE-XML line matching a wanted substring, full frame width, logged to the
mcp_crops manifest. Substring match (not exact) so garbles still hit.

Usage (edit JOBS below): python scratch/prep_de/cut_row_crops.py
"""
import datetime
import json
import os
import sys
import xml.etree.ElementTree as ET
from PIL import Image

SCRATCH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CROPS = os.path.join(SCRATCH, 'mcp_crops')
MANIFEST = os.path.join(CROPS, 'manifest.jsonl')

# (frame path, page.xml path, base_id, wanted substrings, purpose template)
JOBS = [
    ('matricula/03168_01_0004.jpg', 'tk_results/03168_01_0004.page.xml',
     'matricula:03168_01_0004',
     ['Brünner Lorenz', 'Bäinlin', 'Brückner Kaspar', 'Humpfner',
      'Bäuerlein', 'Brunner Barbara', 'Hemerich', 'Bänntin'],
     'prep_de 11 Sep: family-book B-index row (0004), Titan read=%r - '
     'household-table page refs + spouse names for blind readers'),
    ('matricula/03168_01_0005.jpg', 'tk_results/03168_01_0005.page.xml',
     'matricula:03168_01_0005',
     ['Brunner Kaspar', 'Heimich', 'Bäunlein Julin', 'Brückner Peter'],
     'prep_de 11 Sep: family-book B-index row (0005), Titan read=%r - '
     'household-table page refs + spouse names for blind readers'),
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


def main():
    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    cut = 0
    for frame, xml, base_id, wants, purpose in JOBS:
        img_path = os.path.join(SCRATCH, frame)
        with Image.open(img_path) as im:
            W, H = im.size
        regions = line_regions(xml)
        for want in wants:
            # match as substring, case-insensitive, umlaut-insensitive
            def hit(r):
                a, b = r[0].lower(), want.lower()
                for u, v in (('ü', 'u'), ('ä', 'a'), ('ö', 'o'), ('ß', 'ss')):
                    a = a.replace(u, v)
                    b = b.replace(u, v)
                return b in a
            hits = [r for r in regions if hit(r)]
            if not hits:
                print('MISS %r on %s' % (want, frame))
                continue
            for (text, x0, x1, y0, y1) in hits:
                # full row band: whole width, generous vertical pad to catch
                # the adjacent spouse/page-ref lines of the same entry
                ry0 = max(0, y0 - 150)
                ry1 = min(H, y1 + 150)
                with Image.open(img_path) as src:
                    band = src.crop((0, ry0, W, ry1))
                dw, dh = W * 2, (ry1 - ry0) * 2
                band = band.resize((dw, dh), Image.LANCZOS)
                fn = os.path.join(CROPS, 'crop_%s_%02d.jpg' % (stamp, cut))
                band.save(fn, quality=92)
                log({'ts': datetime.datetime.now().isoformat(timespec='seconds'),
                     'base_id': base_id,
                     'region': [0, ry0, W, ry1 - ry0],
                     'scale': 2, 'native': [W, ry1 - ry0],
                     'delivered': [dw, dh], 'file': fn,
                     'purpose': purpose % text})
                print('CUT %-24s y%d-%d -> %s' % (text[:24], ry0, ry1, os.path.basename(fn)))
                cut += 1
    print('DONE', cut, 'crops')


if __name__ == '__main__':
    main()
