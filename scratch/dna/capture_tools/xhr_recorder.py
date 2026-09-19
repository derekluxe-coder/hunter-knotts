"""Generic XHR/fetch discovery recorder — faithful generalization of the
September-proven scratch/ftdna_discover.py. Point it at ANY logged-in tab to
record the hidden data pipes the page calls, so capture code is written from
recorded evidence, never guessed.
Usage: python xhr_recorder.py --match gedmatch --nav "https://www.gedmatch.com/main" --out scratch/dna/gedmatch_reqs.json
"""
import sys, json, time, argparse
sys.path.insert(0, r'C:\Users\derek\hunter-knotts\tools')
import browser_worker as bw

ap = argparse.ArgumentParser()
ap.add_argument("--match", required=True, help="URL substring of the tab to attach to")
ap.add_argument("--nav", default=None, help="optional URL to navigate the tab to first")
ap.add_argument("--out", required=True, help="output JSON path for recorded requests")
ap.add_argument("--wait", type=float, default=8.0)
a = ap.parse_args()

HOOK = """(function(){
  window.__reqs = [];
  function rec(tag, u){ try { var s = tag + ' ' + String(u); if (window.__reqs.indexOf(s) < 0 && window.__reqs.length < 3000) window.__reqs.push(s); } catch(e){} }
  var of = window.fetch;
  if (of) { window.fetch = function(){ try { var a = arguments[0]; rec('FETCH', (a && a.url) ? a.url : a); } catch(e){} return of.apply(this, arguments); }; }
  var oo = XMLHttpRequest.prototype.open;
  XMLHttpRequest.prototype.open = function(m, u){ try { rec('XHR:' + m, u); } catch(e){} return oo.apply(this, arguments); };
})();"""

got = bw.connect_to(a.match)
assert got, f"no tab matches {a.match!r} (log in first)"
bw._call("Page.enable")
r = bw._call("Page.addScriptToEvaluateOnNewDocument", {"source": HOOK})
print("hook id:", r.get("identifier"))
if a.nav:
    print("nav:", bw.navigate(a.nav, wait=a.wait))
for _ in range(20):
    try:
        n = bw.evaluate("(window.__reqs||[]).length") or 0
    except Exception:
        n = 0
    if n > 6:
        break
    time.sleep(2.0)
reqs = []
try:
    reqs = json.loads(bw.evaluate("JSON.stringify(window.__reqs||[])") or "[]")
except Exception as e:
    print("read err (page may have navigated):", e)
print("captured", len(reqs))
for u in reqs:
    print(u)
with open(a.out, "w") as f:
    json.dump({"match": a.match, "nav": a.nav, "recorded_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "requests": reqs}, f, indent=1)
print("saved", a.out)
