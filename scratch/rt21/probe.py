"""RT0021 - break the Ancestry search-results row block.

Section 18 of NEXT_SESSION: the results table renders inside a web component with
no reachable row link; element.click() lands on the column header.  Suspicion:
the rows live in a SHADOW ROOT, so document.querySelectorAll never sees them.
This probe walks every shadow root recursively and reports every anchor whose
href looks like a record link, plus any embedded record ids.
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from tools import browser_worker as bw

bw.connect_to("search/collections/60716")

JS = r"""
(function(){
  var out = {anchors: [], shadowHosts: 0, ids: [], text: ""};
  function walk(root, depth){
    if(depth > 12) return;
    var all;
    try { all = root.querySelectorAll('*'); } catch(e){ return; }
    for(var i=0;i<all.length;i++){
      var el = all[i];
      if(el.tagName === 'A' && el.href && /(\/discoveryui-content\/view|\/imageviewer\/|recordId|\/search\/collections\/\d+\/records\/)/.test(el.href)){
        out.anchors.push({href: el.href, text: (el.innerText||'').trim().slice(0,120)});
      }
      if(el.shadowRoot){ out.shadowHosts++; walk(el.shadowRoot, depth+1); }
    }
  }
  walk(document, 0);
  var html = document.documentElement.outerHTML;
  var re = /(?:recordId|record-id|rid)["'=:\s]+(\d{5,})/g, m;
  while((m = re.exec(html)) !== null){ if(out.ids.indexOf(m[1])<0) out.ids.push(m[1]); }
  out.text = (document.body.innerText||'').slice(0,1500);
  return JSON.stringify(out);
})()
"""

res = bw.evaluate(JS)
d = json.loads(res) if res else {}
print("shadow hosts walked:", d.get("shadowHosts"))
print("anchors found:", len(d.get("anchors", [])))
for a in d.get("anchors", [])[:25]:
    print("   ", a["href"][:160], "|", a["text"][:80])
print("embedded ids:", d.get("ids", [])[:20])
print("--- page text ---")
print(d.get("text", "")[:1200])
