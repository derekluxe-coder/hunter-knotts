#!/usr/bin/env python3
"""Prep-de: wait for an in-flight Transkribus doc and pull its transcript when
ready. Re-mints the token whenever it expires (the Sep-10 lesson: judge by
content, not status; IN_PROGRESS jobs can hold full text, and the queue can
lag minutes behind concurrent lanes).

Usage: python scratch/prep_de/wait_pull.py <docId> <out_stem>
Writes <out_stem>.txt and <out_stem>.page.xml under scratch/tk_results/.
"""
import json
import os
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mint_token

API = 'https://transkribus.eu/TrpServer/rest'
COLID = 2495613
TOKPATH = os.path.join(os.environ.get('USERPROFILE', os.path.expanduser('~')),
                       '.zcode', 'tk_tokens.json')


def hdr():
    t = json.load(open(TOKPATH))
    if t.get('exp', 0) < time.time() * 1000 + 30000:
        mint_token.mint()
        t = json.load(open(TOKPATH))
    return {'Authorization': 'Bearer ' + t['at'], 'User-Agent': 'Mozilla/5.0',
            'Accept': 'application/json'}


def get_raw(url):
    req = urllib.request.Request(url, headers=hdr())
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.read()


def pull(doc_id, out_stem):
    deadline = time.time() + 1200  # 20 min patient wait
    while time.time() < deadline:
        try:
            fd = json.loads(get_raw('%s/collections/%s/%s/fulldoc'
                                    % (API, COLID, doc_id)))
            url = None
            for p in fd['pageList']['pages']:
                for tr in p.get('tsList', {}).get('transcripts', []):
                    if tr.get('url') and tr.get('parentTsId') != -1:
                        url = tr['url']
            if url:
                xml = get_raw(url)
                if b'<TextLine' in xml:
                    root = ET.fromstring(xml)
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
                    out = os.path.join(os.path.dirname(os.path.dirname(
                        os.path.abspath(__file__))), 'tk_results', out_stem)
                    open(out + '.txt', 'w', encoding='utf-8').write('\n'.join(lines))
                    open(out + '.page.xml', 'w', encoding='utf-8').write(
                        xml.decode('utf-8', 'replace'))
                    return len(lines), out
        except Exception as e:
            print('poll err %r' % e, flush=True)
        time.sleep(20)
    raise TimeoutError('no transcript content for doc %s in 20 min' % doc_id)


if __name__ == '__main__':
    n, out = pull(sys.argv[1], sys.argv[2])
    print('PULLED %d lines -> %s.txt' % (n, out))
