# -*- coding: utf-8 -*-
import re
lines=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')[:-1]
MON='JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC'
DATE=re.compile(r'^(?:(?:\d{1,2} )?(?:'+MON+r') )?\d{3,4}(?:/\d{2})?$')
MOD=re.compile(r'^(?:ABT|EST|CAL|BEF|AFT|FROM|TO) (.+)$')
BET=re.compile(r'^BET (.+) AND (.+)$'); FT=re.compile(r'^FROM (.+) TO (.+)$')
def ok(v):
    m=BET.match(v) or FT.match(v)
    if m: return DATE.match(m.group(1)) and DATE.match(m.group(2))
    m=MOD.match(v)
    if m: return bool(DATE.match(m.group(1)))
    return bool(DATE.match(v))
bad=[(i,l) for i,l in enumerate(lines,1) if l.startswith(('1 DATE ','2 DATE ')) and not ok(l.split(' ',2)[2])]
print('ILLEGAL DATE lines:',bad)
for n in (787,796,953,952,954,1306,1307,1308,1309):
    print(n,'|',lines[n-1])
