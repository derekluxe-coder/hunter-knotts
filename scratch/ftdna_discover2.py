"""Capture POST bodies for /my/familyfinder/matches/search."""
import sys, json, time
sys.path.insert(0, r'C:\Users\derek\hunter-knotts\tools')
import browser_worker as bw

bw.connect_to("familytreedna")

HOOK = """(function(){
  window.__posts = [];
  var oo = XMLHttpRequest.prototype.open;
  var os = XMLHttpRequest.prototype.send;
  XMLHttpRequest.prototype.open = function(m, u){ this.__u = String(u); this.__m = m; return oo.apply(this, arguments); };
  XMLHttpRequest.prototype.send = function(b){
    try {
      if (this.__m && this.__m.toUpperCase() === 'POST' && /matches\\/search/.test(this.__u)) {
        window.__posts.push({url: this.__u, body: (typeof b === 'string') ? b : (b ? String(b) : null)});
      }
    } catch(e){}
    return os.apply(this, arguments);
  };
})();"""

bw._call("Page.enable")
bw._call("Page.addScriptToEvaluateOnNewDocument", {"source": HOOK})

nav = bw.navigate("https://www.familytreedna.com/my/familyfinder/matches", wait=8.0)
print("nav:", nav)
for _ in range(20):
    n = bw.evaluate("(window.__posts||[]).length") or 0
    if n >= 1:
        break
    time.sleep(2.0)

posts = json.loads(bw.evaluate("JSON.stringify(window.__posts||[])") or "[]")
print(json.dumps(posts, indent=1))
with open(r"C:\Users\derek\hunter-knotts\scratch\ftdna_posts.json", "w") as f:
    json.dump(posts, f, indent=1)
