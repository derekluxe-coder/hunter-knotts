import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw

url = ("https://www.familysearch.org/search/record/results?"
       "q.givenName=William%20W&q.surname=Walker~&q.deathLikeDate.from=1908&q.deathLikeDate.to=1909"
       "&q.deathLikePlace=Jessamine%2C%20Kentucky%2C%20United%20States&count=20")
print(bw.navigate(url, wait=8))
time.sleep(8)
txt = bw.read_text("body", limit=12000)
print(str(txt)[:4000])
