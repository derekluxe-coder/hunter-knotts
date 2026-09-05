import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw

url = ('https://www.familysearch.org/search/record/results?'
       'q.surname=Walker&givenName=William'
       '&deathLikeDate.from=1908&deathLikeDate.to=1909')
bw.navigate(url, wait=10)
time.sleep(4)
txt = bw.evaluate('document.body.innerText') or ''
if 'Something Went Wrong' in txt:
    bw.evaluate('location.reload()')
    time.sleep(8)
    txt = bw.evaluate('document.body.innerText') or ''
print('TITLE:', bw.evaluate('document.title'))
lines = [l.strip() for l in txt.split('\n') if l.strip()]
for l in lines[:150]:
    print(l[:150])
