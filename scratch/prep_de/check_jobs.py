#!/usr/bin/env python3
"""Prep-de pre-flight: what 03161_03_001x docs exist in collection 2495613,
and do they hold finished transcripts? (Handoff section 4: check before
re-running — re-running blind risks paying twice.)"""
import json
import os
import time
import urllib.request

API = 'https://transkribus.eu/TrpServer/rest'
COLID = 2495613
TOKPATH = os.path.join(os.environ.get('USERPROFILE', os.path.expanduser('~')),
                       '.zcode', 'tk_tokens.json')
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/128.0.0.0 Safari/537.36'


def hdr():
    t = json.load(open(TOKPATH))
    return {'Authorization': 'Bearer ' + t['at'], 'User-Agent': UA,
            'Accept': 'application/json'}


def get(url):
    req = urllib.request.Request(url, headers=hdr())
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


docs = get('%s/collections/%s/list' % (API, COLID))
hits = [d for d in docs if '03161_03_001' in d.get('title', '') or
        '03168_01_001' in d.get('title', '')]
hits.sort(key=lambda d: d.get('title', ''))
print('%d matching docs of %d total:' % (len(hits), len(docs)))
for d in hits:
    print('  docId=%s  title=%r  pages=%s  created=%s' % (
        d.get('docId'), d.get('title'), d.get('nrOfPages'),
        d.get('created', '')[:19]))

print()
for d in hits:
    t = d.get('title', '')
    if not any(k in t for k in ('0016', '0017', '0018')):
        continue
    try:
        fd = get('%s/collections/%s/%s/fulldoc' % (API, COLID, d['docId']))
        for p in fd['pageList']['pages']:
            ts = p.get('tsList', {}).get('transcripts', [])
            if not ts:
                print('docId=%s %r -> page %s: NO TRANSCRIPT (job never '
                      'produced one)' % (d['docId'], t, p.get('pageNr')))
                continue
            for tr in ts:
                print('docId=%s %r -> page %s: transcript %s/%s state=%s '
                      'url=%s' % (d['docId'], t, p.get('pageNr'),
                                  tr.get('transcriptId'), tr.get('parentTsId'),
                                  tr.get('state'), bool(tr.get('url'))))
    except Exception as e:
        print('docId=%s %r -> fulldoc error %r' % (d['docId'], t, e)[:300])
