# -*- coding: utf-8 -*-
"""RT0018 step 1c: open the Jessamine County 'Land and property' catalog subject directly."""
import sys, time, json, urllib.parse
sys.path.insert(0, r"C:\Users\derek\hunter-knotts\tools")
import browser_worker as bw
LINKS = """(function(){
  var out=[], seen={};
  document.querySelectorAll('a').forEach(function(a){
    var h=a.getAttribute('href')||'';
    if(!/\\/search\\/catalog\\//.test(h)) return;
    var t=(a.innerText||'').replace(/\\s+/g,' ').trim();
    if(!t) return;
    var k=h+'|'+t; if(seen[k])return; seen[k]=1;
    out.push({href:h.slice(0,140), text:t.slice(0,180)});
  });
  return out;
})()"""
def go(url, wait=12):
    print("="*72); print("URL:", url)
    bw.navigate(url, wait=8.0); time.sleep(wait)
    txt = str(bw.evaluate("document.body.innerText") or "")
    lines=[x.strip() for x in txt.split("\n") if x.strip()]
    print("--- text (from 'Subject') ---")
    started=False
    for l in lines:
        if l.startswith("Subject"): started=True
        if started: print(l[:170])
    print("--- links ---")
    for r in (bw.evaluate(LINKS) or []):
        print(json.dumps(r, ensure_ascii=False))
base="https://www.familysearch.org/search/catalog/results?"
go(base+urllib.parse.urlencode({"q.place":"Jessamine County, Kentucky, United States",
                                "q.subjectsOpenedPath":"Kentucky, Jessamine - Land and property"}))
