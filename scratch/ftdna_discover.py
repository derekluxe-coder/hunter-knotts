"""Discover the Family Finder match-list API the dashboard itself calls.
Injects a fetch/XHR recorder via Page.addScriptToEvaluateOnNewDocument,
navigates to the matches page, then dumps captured request URLs.
Read-only; human-paced via browser_worker."""
import sys, json, time
sys.path.insert(0, r'C:\Users\derek\hunter-knotts\tools')
import browser_worker as bw

print("status:", bw.status()["pages"][0])

# connect specifically to the FTDNA tab
conn = bw.connect_to("familytreedna")
print("connected:", conn)

HOOK = """(function(){
  window.__reqs = [];
  function rec(tag, u){ try { if (window.__reqs.length < 2000) window.__reqs.push(tag + ' ' + String(u)); } catch(e){} }
  var of = window.fetch;
  if (of) { window.fetch = function(){ try { var a = arguments[0]; rec('FETCH', (a && a.url) ? a.url : a); } catch(e){} return of.apply(this, arguments); }; }
  var oo = XMLHttpRequest.prototype.open;
  XMLHttpRequest.prototype.open = function(m, u){ try { rec('XHR:' + m, u); } catch(e){} return oo.apply(this, arguments); };
})();"""

bw._call("Page.enable")
r = bw._call("Page.addScriptToEvaluateOnNewDocument", {"source": HOOK})
print("hook id:", r.get("identifier"))

nav = bw.navigate("https://www.familytreedna.com/my/family-finder/matches", wait=6.0)
print("nav:", nav)

# give the SPA time to issue its API calls
for _ in range(12):
    n = bw.evaluate("(window.__reqs||[]).length") or 0
    if n > 3:
        break
    time.sleep(2.0)

reqs = bw.evaluate("JSON.stringify(window.__reqs||[])") or "[]"
reqs = json.loads(reqs)
print("captured", len(reqs), "requests")
for u in reqs:
    if any(k in u.lower() for k in ("api", "match", "ff", "kit", "search")):
        print("  *", u)

with open(r"C:\Users\derek\hunter-knotts\scratch\ftdna_reqs.json", "w") as f:
    json.dump(reqs, f, indent=1)
print("saved scratch/ftdna_reqs.json")
