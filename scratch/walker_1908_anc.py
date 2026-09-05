import sys, time
sys.path.insert(0, 'tools')
import browser_worker as bw

url = ("https://www.ancestry.com/search/collections/1222/?"
       "givenname=William&surname=Walker&death._dt=1908&death._pl=Jessamine%2C+Kentucky%2C+USA")
print(bw.navigate(url, wait=10))
time.sleep(10)
txt = bw.read_text("body", limit=9000)
print(str(txt)[:3500])
