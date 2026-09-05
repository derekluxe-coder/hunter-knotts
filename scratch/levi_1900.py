import sys, time, re
sys.path.insert(0, 'tools')
import browser_worker as bw

url = ("https://www.familysearch.org/search/record/results?"
       "q.givenName=Levi&q.surname=Hunter~&q.birthLikeDate.from=1859&q.birthLikeDate.to=1861"
       "&q.anyPlace=Indiana&count=20")
print(bw.navigate(url, wait=10))
time.sleep(10)
txt = str(bw.read_text("body", limit=9000))
print(txt[:2600])
