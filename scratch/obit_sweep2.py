import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw

FILL = """(function(){
  function setVal(id, val) {
    var el = document.getElementById(id);
    if (!el) return 'MISSING ' + id;
    var setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
    setter.call(el, val);
    el.dispatchEvent(new Event('input', {bubbles: true}));
    el.dispatchEvent(new Event('change', {bubbles: true}));
    return document.getElementById(id).value === val ? 'ok' : 'NOVERIFY';
  }
  var r = [];
  r.push(setVal('sfs_FirstNameExactModule', arguments[0]));
  r.push(setVal('sfsLastNameExactModule', arguments[1]));
  r.push(setVal('sfs_SelfDeathYear', arguments[2]));
  return r.join(',');
})"""

def search(first, last, dyear):
    bw.navigate('https://www.ancestry.com/search/collections/61843', wait=6)
    time.sleep(4)  # let React hydrate
    for attempt in range(3):
        res = bw.evaluate(FILL + "('%s','%s','%s')" % (first, last, dyear))
        if res == 'ok,ok,ok':
            break
        time.sleep(3)
    if res != 'ok,ok,ok':
        print('FILL FAILED:', res)
        return []
    bw.evaluate("document.getElementById('searchButton').click()")
    time.sleep(9)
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
            if len(out) > 26: break
    return out

TARGETS = [
    ('Evaline', 'Knotts', '1989'),
    ('Gilbert', 'Brunton', '1921'),
    ('Mary', 'Walker', '1928'),
]
if __name__ == '__main__':
    import sys as _s
    if len(_s.argv) > 1:
        i = int(_s.argv[1]); TARGETS = [TARGETS[i]]
    for f, l, y in TARGETS:
        print('===== %s %s d.%s =====' % (f, l, y))
        for line in search(f, l, y):
            print(' ', line)
