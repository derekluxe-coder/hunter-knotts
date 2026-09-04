import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw

url = ('https://www.familysearch.org/search/record/results?'
       'q.surname=Hunter&q.givenName=Thomas'
       '&q.residencePlace=Jessamine%2C%20Kentucky%2C%20United%20States'
       '&q.residenceDate.from=1830&q.residenceDate.to=1840')
bw.navigate(url, wait=10)
time.sleep(3)
txt = bw.evaluate('document.body.innerText') or ''
if 'Something Went Wrong' in txt:
    bw.evaluate('location.reload()'); time.sleep(9)
    txt = bw.evaluate('document.body.innerText') or ''
lines = [l.strip() for l in txt.split('\n') if l.strip()]
printing = False
n = 0
for l in lines:
    if 'Historical Record Search Results' in l:
        printing = True
    if printing:
        print(l[:150]); n += 1
        if n > 70: break
