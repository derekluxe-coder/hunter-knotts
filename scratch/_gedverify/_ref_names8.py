# -*- coding: utf-8 -*-
# Adversarial re-verification of finding "names #8"
import re, sys, json, io

def load(p):
    return io.open(p, encoding='utf-8').read()

PAT = re.compile(u'^1 NAME ([^/]*["“”‘’(][^/]*) /([^/]*)/\\s*$', re.M)

for path in [r'scratch\_gedverify\_audited_59bd9eb.ged', r'record\hunter-knotts.ged']:
    g = load(path)
    lines = g.split('\n')
    print('=== ' + path)
    hits = []
    for i, ln in enumerate(lines, 1):
        m = re.match(u'^1 NAME ([^/]*["“”‘’(][^/]*) /([^/]*)/\\s*$', ln.rstrip('\r'))
        if m:
            hits.append((i, m.group(1).strip(), m.group(2)))
    print('count =', len(hits))
    for i, giv, sur in hits:
        print('  L%-5d given=%s  surn=/%s/' % (i, repr(giv), sur))
    print('  NICK tags:', len(re.findall(r'^\d NICK\b', g, re.M)),
          ' SURN tags:', len(re.findall(r'^\d SURN\b', g, re.M)),
          ' GIVN tags:', len(re.findall(r'^\d GIVN\b', g, re.M)),
          ' total 1 NAME:', len(re.findall(r'^1 NAME ', g, re.M)))
    print()
