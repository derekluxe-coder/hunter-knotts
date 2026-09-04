import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw

def fill(id_, val):
    return bw.evaluate(
        "(function(){var el=document.getElementById('%s');if(!el)return 'MISSING %s';"
        "Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set.call(el,'%s');"
        "el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));return 'ok';})()"
        % (id_, id_, val))

def search(first, last, dyear):
    bw.navigate('https://www.ancestry.com/search/collections/61843', wait=6)
    time.sleep(2)
    for a, b in [('sfs_FirstNameExactModule', first), ('sfsLastNameExactModule', last), ('sfs_SelfDeathYear', dyear)]:
        fill(a, b)
    bw.evaluate("document.getElementById('searchButton').click()")
    time.sleep(8)
    txt = bw.evaluate('document.body.innerText') or ''
    lines = [l.strip() for l in txt.split('\n') if l.strip()]
    printing = False
    out = []
    for l in lines:
        if 'results for' in l:
            printing = True
            out.append('HEADER: ' + l)
            continue
        if printing:
            out.append(l[:120])
            if len(out) > 30: break
    return out

TARGETS = [
    ('Martha', 'Hunter', '1917'),
    ('William', 'Walker', '1908'),
]
for f, l, y in TARGETS:
    print('===== %s %s d.%s =====' % (f, l, y))
    for line in search(f, l, y):
        print(' ', line)
