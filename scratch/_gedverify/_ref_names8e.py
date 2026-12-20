# -*- coding: utf-8 -*-
# Run the FINDING'S EXACT regex, verbatim, on both the audited snapshot and the live file.
import re, io
pat = u'^1 NAME ([^/]*["“‘\'(][^/]*) /[^/]*/$'
for path in [r'scratch\_gedverify\_audited_59bd9eb.ged', r'record\hunter-knotts.ged']:
    raw = io.open(path, 'rb').read()
    print('=== %s   CRLF=%d  bare-LF=%d' % (path, raw.count(b'\r\n'), raw.count(b'\n') - raw.count(b'\r\n')))
    g = io.open(path, encoding='utf-8').read()          # universal newlines (as open() default does)
    hits = [m.group(1).strip() for m in re.finditer(pat, g, re.M)]
    print('  hits with THEIR exact regex: %d' % len(hits))
    for h in hits: print(u'    %s' % repr(h))
    print('  NICK:', len(re.findall(r'^\d NICK\b', g, re.M)),
          'SURN:', len(re.findall(r'^\d SURN\b', g, re.M)))
    print()
