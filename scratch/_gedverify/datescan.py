import io, re

MON = r'(?:JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)'
YR = r'\d{3,4}(?:/\d{2})?'
D = r'(?:(?:\d{1,2} )?' + MON + ' )?' + YR
DV = ('^(?:' + D + '|(?:ABT|CAL|EST|BEF|AFT) ' + D + '|BET ' + D + ' AND ' + D
      + '|' + 'F' + 'ROM ' + D + '(?: TO ' + D + ')?|TO ' + D + r'|\(.*\))$')

bad, tot = [], 0
for i, line in enumerate(io.open(r'C:\users\derek\hunter-knotts\record\hunter-knotts.ged',
                                 encoding='utf-8'), 1):
    line = line.rstrip('\n')
    if re.match(r'^\d DATE ', line):
        tot += 1
        v = line.split(' ', 2)[2]
        if not re.match(DV, v):
            bad.append((i, line))

print('total DATE lines:', tot)
print('NOT a valid 5.5.1 DATE_VALUE:', len(bad))
for i, line in bad:
    print('  %d: %s' % (i, line))
