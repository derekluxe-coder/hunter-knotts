# -*- coding: utf-8 -*-
"""Pull the record ARKs out of a FamilySearch search results page, so a capture can go
straight to the image instead of clicking through. Read-only."""
import sys, time, json, urllib.parse
sys.path.insert(0, r"C:\Users\derek\hunter-knotts\tools")
import browser_worker as bw

params = {"q.givenName": "Sue", "q.surname": "Knotts", "q.surname.exact": "on",
          "q.spouseGivenName": "Joseph",
          "q.residencePlace": "Rush, Indiana, United States",
          "q.residenceDate.from": 1880, "q.residenceDate.to": 1880}
url = "https://www.familysearch.org/search/record/results?" + urllib.parse.urlencode(params)
print("URL:", url)
bw.navigate(url, wait=8.0); time.sleep(16)
js = """
(function(){
  var out=[];
  document.querySelectorAll('a[href]').forEach(function(a){
    var h=a.getAttribute('href')||'';
    if(h.indexOf('ark:')>=0){ out.push([ (a.innerText||'').trim().slice(0,90), h ]); }
  });
  return JSON.stringify(out.slice(0,40));
})()
"""
r = bw.evaluate(js)
try:
    for t, h in json.loads(r or "[]"):
        print("  %-46s %s" % (t.replace("\n", " | "), h))
except Exception as e:
    print("parse fail", e, str(r)[:300])
