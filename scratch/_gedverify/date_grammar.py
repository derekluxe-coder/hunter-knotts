import re,io
# GEDCOM 5.5.1 DATE_VALUE grammar (Gregorian only, which is all this file uses)
D   = r'(?:0?[1-9]|[12][0-9]|3[01])'
MON = r'(?:JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)'
YR  = r'(?:\d{1,4}(?:/\d{2})?)'                      # YEAR_GREG: NUMBER | NUMBER/DD
DATE= rf'(?:(?:{D}\s+)?(?:{MON}\s+)?{YR})'
DV  = [ rf'^{DATE}$',
        rf'^(?:ABT|CAL|EST)\s+{DATE}$',
        rf'^(?:BEF|AFT)\s+{DATE}$',
        rf'^BET\s+{DATE}\s+AND\s+{DATE}$',
        rf'^FROM\s+{DATE}(?:\s+TO\s+{DATE})?$',
        rf'^TO\s+{DATE}$',
        rf'^INT\s+{DATE}\s+\(.*\)$',
        r'^\(.*\)$' ]
RX=[re.compile(p) for p in DV]
bad=[];tot=0
for n,l in enumerate(io.open('record/hunter-knotts.ged',encoding='utf-8-sig').read().split('\n'),1):
    m=re.match(r'^\d+ DATE (.*)$', l.rstrip('\r'))
    if not m: continue
    tot+=1; v=m.group(1)
    if not any(r.match(v) for r in RX): bad.append((n,v))
print(f'DATE lines total: {tot}')
print(f'illegal: {len(bad)}')
for n,v in bad: print(f'  line {n}: {v!r}')
