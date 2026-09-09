# -*- coding: utf-8 -*-
"""RT0018: dump a FamilySearch catalog item's film/DGS table and image links.
  python fs_item.py koha:274019"""
import sys, time, json
sys.path.insert(0, r"C:\Users\derek\hunter-knotts\tools")
import browser_worker as bw
item = sys.argv[1]
bw.navigate("https://www.familysearch.org/search/catalog/" + item, wait=8.0)
time.sleep(12)
# expand any collapsed film-note sections
print("expanders:", bw.evaluate(
    "(function(){var b=document.querySelectorAll('button[aria-label=\\\"Expand this section\\\"]');"
    "for(var i=0;i<b.length;i++){b[i].click();} return b.length;})()"))
time.sleep(6)
txt = str(bw.evaluate("document.body.innerText") or "")
i = txt.find("Film/Digital Notes")
if i < 0:
    i = txt.find("Notes")
print("--- item text ---")
print(txt[max(0, i - 1500): i + 6000] if i >= 0 else txt[:6000])
JS = """(function(){
  var out=[];
  document.querySelectorAll('a').forEach(function(a){
    var h=a.getAttribute('href')||'';
    if(!/ark:|\\/records\\/images\\/|dgs|film/i.test(h)) return;
    var row=a.closest('tr'); var t=row?(row.innerText||''):(a.innerText||'');
    out.push({h:h.slice(0,160), row:t.replace(/\\s+/g,' ').trim().slice(0,180)});
  });
  return out;
})()"""
print("--- image/film links ---")
seen=set()
for r in (bw.evaluate(JS) or []):
    k=r["h"]
    if k in seen: continue
    seen.add(k); print(json.dumps(r, ensure_ascii=False))
