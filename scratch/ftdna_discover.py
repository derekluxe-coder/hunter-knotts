"""Discover the FF match-list API: hook fetch/XHR, navigate, dump URLs."""
import sys, json, time
sys.path.insert(0, r'C:\Users\derek\hunter-knotts\tools')
import browser_worker as bw

print("status:", bw.status()["pages"][0])
bw.connect_to("familytreedna")

HOOK = """(function(){
  window.__reqs = [];
  function rec(tag, u){ try { var s = tag + ' ' + String(u); if (window.__reqs.indexOf(s) < 0 && window.__reqs.length < 3000) window.__reqs.push(s); } catch(e){} }
  var of = window.fetch;
  if (of) { window.fetch = function(){ try { var a = arguments[0]; rec('FETCH', (a && a.url) ? a.url : a); } catch(e){} return of.apply(this, arguments); }; }
  var oo = XMLHttpRequest.prototype.open;
  XMLHttpRequest.prototype.open = function(m, u){ try { rec('XHR:' + m, u); } catch(e){} return oo.apply(this, arguments); };
})();"""

bw._call("Page.enable")
r = bw._call("Page.addScriptToEvaluateOnNewDocument", {"source": HOOK})
print("hook id:", r.get("identifier"))

nav = bw.navigate("https://www.familytreedna.com/my/familyfinder/matches", wait=8.0)
print("nav:", nav)
for _ in range(20):
    n = bw.evaluate("(window.__reqs||[]).length") or 0
    if n > 6:
        break
    time.sleep(2.0)

reqs = json.loads(bw.evaluate("JSON.stringify(window.__reqs||[])") or "[]")
print("captured", len(reqs))
for u in reqs:
    print(u)

with open(r"C:\Users\derek\hunter-knotts\scratch\ftdna_reqs.json", "w") as f:
    json.dump(reqs, f, indent=1)
print("saved scratch/ftdna_reqs.json")
