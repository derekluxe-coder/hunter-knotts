"""Public-page fetcher for the no-login items (P1-P10). Reads
scratch/dna/public_urls.txt (url + static|browser tag), fetches static ones
with a plain HTTP client, saves bytes + sidecar meta to dna/public/.
JS-heavy pages are tagged 'browser' and captured in-session via the research
browser. Static pages that come back tiny/truncated are auto-flagged
NEEDS-BROWSER in the sidecar — the tool never guesses success.
Usage: python fetch_public.py
"""
import os, sys, json, time, hashlib, urllib.request, ssl

ROOT = r"C:\Users\derek\hunter-knotts"
URLS = os.path.join(ROOT, "scratch", "dna", "public_urls.txt")
OUT = os.path.join(ROOT, "dna", "public")
os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"}
ctx = ssl.create_default_context()

def slug(u):
    s = u.split("//", 1)[-1].replace("/", "_").replace("?", "_").replace("=", "_")
    return (s[:120] or "page") + ".html"

rows = []
for line in open(URLS, encoding="utf-8"):
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    url, _, tag = line.rpartition("|")
    tag = tag.strip().lower()
    if tag == "browser":
        rows.append((url, "BROWSER-QUEUED", None))
        continue
    fn = os.path.join(OUT, slug(url))
    side = fn + ".meta.json"
    try:
        req = urllib.request.Request(url, headers=UA)
        raw = urllib.request.urlopen(req, timeout=30, context=ctx).read()
        open(fn, "wb").write(raw)
        verdict = "OK" if (len(raw) > 5000 and b"</html" in raw[-5000:].lower()) else "NEEDS-BROWSER"
        json.dump({"url": url, "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
                   "fetched_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                   "verdict": verdict}, open(side, "w"), indent=1)
        rows.append((url, verdict, len(raw)))
    except Exception as e:
        json.dump({"url": url, "error": str(e)[:200],
                   "fetched_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())},
                  open(side, "w"), indent=1)
        rows.append((url, f"ERROR: {str(e)[:80]}", None))
    time.sleep(1.5)

for url, verdict, n in rows:
    print(f"{verdict:16} {str(n) or '':>9}  {url}")
bad = sum(1 for _, v, _ in rows if v != "OK")
print(f"\n{len(rows)} urls: {len(rows)-bad} ok, {bad} need attention (browser/flagged/error)")
