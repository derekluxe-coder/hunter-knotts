import sys, time
sys.path.insert(0, 'tools')
import browser_worker as bw

url = ("https://www.ancestry.com/search/collections/1222/?"
       "givenname=William&surname=Walker&death_year=1908&death_year_from=1908&death_year_to=1909"
       "&death_location=Jessamine%2C+Kentucky%2C+USA")
print(bw.navigate(url, wait=10))
time.sleep(12)
txt = bw.read_text("body", limit=20000)
t = str(txt)
# find the results section
i = t.find('View record')
print('results marker at', i, 'of', len(t))
print(t[max(0,t.find('1 record')):][:300])
# also dump any 'Walker' hits with context
import re
for m in re.finditer(r'Walker[^\n]{0,120}', t):
    print('HIT:', m.group(0)[:130])
