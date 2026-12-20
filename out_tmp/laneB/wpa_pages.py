import re
d = open('wpa_all.txt', encoding='utf-8', errors='replace').read()
marks = [(m.start(), m.group(1)) for m in re.finditer(r'<<<PAGE (\d+)\.txt>>>', d)]
pnums = [(m.start(), m.group(1)) for m in re.finditer(r'-\s?(\d{1,3})\s?-', d)]

def near(off):
    pf = [x for x in marks if x[0] < off]
    pn = [x for x in pnums if abs(x[0] - off) < 3000]
    return (pf[-1][1] if pf else '?'), [x[1] for x in pn]

for pat, lab in [
    (r'50\. DEED BOOK', 'entry 50 DEED BOOK'),
    (r'95[,\.]\s*MARRIAGE CERTIFICATES', 'entry 95 MARRIAGE CERTIFICATES'),
    (r'\(VARRIAGE COISEHTS\)|\(MARRIAGE CONSENTS\)', 'entry 96 MARRIAGE CONSENTS'),
    (r'97[,\.]\s*MARRIAGE REGISTER', 'entry 97 MARRIAGE REGISTER'),
    (r'229\. ORDER BOOK COUNTY COURT', 'entry 229 ORDER BOOK COUNTY COURT'),
    (r'242\. ESTATES', 'entry 242 ESTATES'),
    (r'245\. INDEX TO ESTATES|243\. INDEX TO ESTATES', 'entry 243 INDEX TO ESTATES'),
    (r'252\. WILL BOOK', 'entry 252 WILL BOOK'),
    (r'25[35]\. GENERAL INDEX TO WILLS', 'entry 253 GENERAL INDEX TO WILLS'),
]:
    for m in re.finditer(pat, d):
        leaf, pn = near(m.start())
        print('%-36s off=%-8d leaf=%s printed-pp-nearby=%s' % (lab, m.start(), leaf, pn[:6]))
        break
    else:
        print('%-36s NOT FOUND' % lab)
