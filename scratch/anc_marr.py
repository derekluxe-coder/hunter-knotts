import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw

def fill(id_, val):
    return bw.evaluate(
        "(function(){var el=document.getElementById('%s');if(!el)return 'MISSING %s';"
        "Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set.call(el,'%s');"
        "el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));return 'ok';})()"
        % (id_, id_, val))

bw.navigate('https://www.ancestry.com/search/collections/61372', wait=6)
time.sleep(2)
print(fill('sfs_FirstNameExactModule', 'william'))
print(fill('sfsLastNameExactModule', 'walker'))
print(fill('sfs_mssns', 'murphy'))   # spouse surname (classic name may differ; check below)
bw.evaluate("document.getElementById('searchButton').click()")
time.sleep(8)
print('URL:', bw.evaluate('location.href'))
txt = bw.evaluate('document.body.innerText') or ''
lines = [l.strip() for l in txt.split('\n') if l.strip()]
printing = False
n = 0
for l in lines:
    if 'results for' in l:
        printing = True
        print('HEADER:', l)
        continue
    if printing:
        print(l[:130])
        n += 1
        if n > 50: break
