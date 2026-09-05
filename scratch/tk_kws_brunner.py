import sys, json
sys.path.insert(0, 'scratch'); sys.path.insert(0, 'tools')
import tk_pipeline as tk
import urllib.request, urllib.parse

UA = {"User-Agent": "Mozilla/5.0 (hunter-knotts tk)"}
hdrs = tk.auth_headers()
print("auth headers ok:", bool(hdrs))
for q in ["Brunner*", "Bruner*"]:
    url = (f"https://transkribus.eu/TrpServer/rest/search/fulltext?query="
           f"{urllib.parse.quote(q)}&collId={tk.COLID}&start=0&rows=100")
    req = urllib.request.Request(url, headers={**hdrs, **UA})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=90))
    except Exception as e:
        print(q, "FAILED", repr(e)[:130]); continue
    print(f"== '{q}': {r.get('numResults')} page-hits")
    for ph in (r.get("pageHits", {}) or {}).get("PageHit", []):
        if isinstance(ph, dict):
            print("  doc", ph.get("docId"), "|", str(ph.get("docTitle"))[:48], "| words:", sorted({w.split(':')[0] for w in (ph.get('wordCoords') or [])})[:8])
    print()
