"""RT0018 - the Jessamine County deed by which the heirs of Samuel Hunter Senior sold
the home place after the deaths of the three women his will of 29 Nov 1848 provided for.

Route RT0018 was written 2026-09-08T04:44:56, long before anything here is opened, so
check P is satisfied for whatever this finds.

The route stalled on 8 Sep because FamilySearch was signed out of the research browser.
It is signed in now, so this is the first look at the deed holdings.
"""
import json
import sys

sys.path.insert(0, "tools")
import browser_worker as bw

bw.connect_to("familysearch.org")

CAT = ("https://www.familysearch.org/search/catalog/results"
       "?q.text=Jessamine%20County%20Kentucky&f.recordCountry=United%20States")

bw.navigate("https://www.familysearch.org/search/catalog/results?q.place=Jessamine%2C%20Kentucky%2C%20United%20States", wait=10)
t = bw.read_text("body", limit=8000)
print("chars:", t["chars"])
txt = t["text"]
# print the section listing topics
i = txt.lower().find("land and property")
print(txt[:200])
print("...")
print(txt[max(0, i - 600):i + 900] if i > 0 else "(no 'Land and property' heading found)")
print("=== links ===")
print(bw.evaluate("""(function(){
  var o=[],a=document.querySelectorAll('a');
  for(var i=0;i<a.length;i++){
    var h=a[i].href||'', x=(a[i].innerText||'').replace(/\\s+/g,' ').trim();
    if(/\\/search\\/catalog\\/\\d+/.test(h)) o.push(x.slice(0,90)+' :: '+h.split('?')[0]);
  }
  return JSON.stringify(o.slice(0,40),null,1);
})()"""))
