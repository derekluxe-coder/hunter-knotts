#!/usr/bin/env python3
"""Pull the COMPLETED Sep-10 MCP transcripts for 03161_03_0016/0017 from
collection 2495613 (free — no re-run, no credits). Saves PAGE-xml + txt to
scratch/tk_results/ in the established naming, appends read_log.jsonl.
Also verifies the local 03161_03_0016.* (pulled 17:10) matches the server
transcript of docId 18784726."""
import datetime
import json
import os
import sys
import urllib.request
import xml.etree.ElementTree as ET

API = 'https://transkribus.eu/TrpServer/rest'
COLID = 2495613
HOME = os.environ.get('USERPROFILE', os.path.expanduser('~'))
TOKPATH = os.path.join(HOME, '.zcode', 'tk_tokens.json')
SCRATCH = os.path.join(HOME, 'hunter-knotts', 'scratch')
RESULTS = os.path.join(SCRATCH, 'tk_results')
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/128.0.0.0 Safari/537.36'
DOCS = {'03161_03_0016': 18784726, '03161_03_0017': 18784795}


def hdr():
    t = json.load(open(TOKPATH))
    return {'Authorization': 'Bearer ' + t['at'], 'User-Agent': UA,
            'Accept': 'application/json'}


def get(url, binary=False):
    req = urllib.request.Request(url, headers=hdr())
    with urllib.request.urlopen(req, timeout=90) as r:
        b = r.read()
        return b if binary else json.loads(b)


def lines_from_page_xml(xml_bytes):
    root = ET.fromstring(xml_bytes)
    lines = []
    for tl in root.iter():
        if tl.tag.endswith('TextLine'):
            got = ''
            for u in tl.iter():
                if u.tag.endswith('Unicode') and u.text:
                    got = u.text.strip()
                    break
            if got:
                lines.append(got)
    return lines


def log_read(path, nlines):
    rec = {'file': os.path.abspath(path), 'lines': nlines, 'doc_id': None,
           'ts': datetime.datetime.now().isoformat(timespec='seconds')}
    with open(os.path.join(SCRATCH, 'read_log.jsonl'), 'a', encoding='utf-8') as f:
        f.write(json.dumps(rec) + '\n')


for name, doc_id in DOCS.items():
    fd = get('%s/collections/%s/%s/fulldoc' % (API, COLID, doc_id))
    trs = fd['pageList']['pages'][0]['tsList']['transcripts']
    ts = max(trs, key=lambda t: t.get('transcriptId') or 0)  # latest version
    url = ts.get('url')
    if not url:
        print('%s: docId %s has NO transcript url — job never produced one'
              % (name, doc_id))
        continue
    xml = get(url, binary=True)
    if b'<TextLine' not in xml:
        print('%s: transcript has no TextLine content (still processing?)' % name)
        continue
    lines = lines_from_page_xml(xml)
    txt_path = os.path.join(RESULTS, name + '.txt')
    xml_path = os.path.join(RESULTS, name + '.page.xml')
    existed = os.path.exists(xml_path)
    if existed:
        old = open(xml_path, 'rb').read()
        same = (old == xml)
        print('%s: local file existed — server transcript %s'
              % (name, 'IDENTICAL (already pulled)' if same else 'DIFFERS'))
        if same:
            continue
        # keep both: park the new one under _mcp suffix rather than overwrite
        txt_path = os.path.join(RESULTS, name + '_mcp.txt')
        xml_path = os.path.join(RESULTS, name + '_mcp.page.xml')
    open(xml_path, 'wb').write(xml)
    open(txt_path, 'w', encoding='utf-8').write('\n'.join(lines))
    log_read(txt_path, len(lines))
    print('%s: PULLED docId=%s transcriptId=%s -> %s (%d lines)'
          % (name, doc_id, ts.get('transcriptId'),
              os.path.basename(txt_path), len(lines)))
