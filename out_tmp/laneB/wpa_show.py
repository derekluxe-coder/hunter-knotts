import re
d = open('wpa_all.txt', encoding='utf-8', errors='replace').read()

def show(pat, lab, pre, post, mx):
    print('\n\n#################### ' + lab)
    n = 0
    for m in re.finditer(pat, d):
        n += 1
        if n > mx:
            break
        a = max(0, m.start() - pre)
        b = m.end() + post
        print('\n--- @%d\n%s' % (m.start(), re.sub(r'\n{2,}', '\n', d[a:b])))

show(r'MARRIAGE (?:BOND|REGISTER|CERTIFICAT|RECORD)', 'Marriage series', 200, 650, 8)
show(r'DEED BOOK', 'Deed Book series', 250, 650, 4)
show(r'242\.\s*ESTATES', 'Entry 242 ESTATES', 150, 1000, 2)
