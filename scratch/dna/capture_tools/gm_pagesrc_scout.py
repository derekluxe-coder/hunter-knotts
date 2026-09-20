"""gm_pagesrc_scout — dump GEDmatch tool page HTML + every JS asset it loads.

The excavation method that found Include/OneToManyAPI.php (in
/public/js/oneToManyTier1Full.js) applied to the remaining tools:
  v_compare1/2.php  (one-to-one compare)
  segment_search.php (matching segment search)
  GEDmatch_all1.php / gen_search1.php / OneToManyGED.php (tree viewer)

Serial, human-paced (the browser is a single shared resource; never run two
copies). Writes scratch/dna/pagesrc/<slug>.html and .../js/<name>.js plus an
index json naming every script each page pulled.

Run:  tools/venv/Scripts/python.exe scratch/dna/capture_tools/gm_pagesrc_scout.py
"""
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "tools"))
import browser_worker as bw  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "pagesrc")
JSDIR = os.path.join(OUT, "js")
os.makedirs(JSDIR, exist_ok=True)

PAGES = [
    ("v_compare1", "https://app.gedmatch.com/v_compare1.php"),
    ("segment_search", "https://app.gedmatch.com/segment_search.php"),
    ("gedmatch_all1_6214816", "https://app.gedmatch.com/GEDmatch_all1.php?ged=6214816"),
    ("gen_search1", "https://app.gedmatch.com/GEDCOM/gen_search1.php"),
    ("onetomanyged", "https://app.gedmatch.com/OneToManyGED.php"),
]

PACE = 2.5  # seconds between page loads — human pacing, never faster


def dump_page(slug, url):
    bw.navigate(url, wait=4.0)
    html = bw.evaluate("document.documentElement.outerHTML") or ""
    title = bw.evaluate("document.title") or ""
    srcs = bw.evaluate(
        "JSON.stringify(Array.from(document.scripts).map(s=>s.src).filter(Boolean))") or "[]"
    inline = bw.evaluate(
        "JSON.stringify(Array.from(document.scripts).filter(s=>!s.src).map(s=>s.textContent).join('\\n/*---*/\\n'))") or '""'
    forms = bw.evaluate(
        "JSON.stringify(Array.from(document.forms).map(f=>({name:f.name,action:f.action,method:f.method,"
        "fields:Array.from(f.elements).map(e=>({name:e.name,type:e.type,value:(e.type==='password'?'':String(e.value).slice(0,80))}))})))") or "[]"
    open(os.path.join(OUT, slug + ".html"), "w", encoding="utf-8").write(html)
    open(os.path.join(OUT, slug + ".inline.js"), "w", encoding="utf-8").write(json.loads(inline))
    return {
        "slug": slug, "url": url, "title": title,
        "html_bytes": len(html),
        "scripts": json.loads(srcs),
        "forms": json.loads(forms),
        "login_wall": ("Login" in title or "login" in html[:4000].lower() and "password" in html.lower()),
    }


def fetch_asset(url):
    """Fetch through the PAGE so session cookies ride along."""
    js = ("(async()=>{try{const r=await fetch(%s,{credentials:'include'});"
          "const t=await r.text();return JSON.stringify({ok:r.ok,status:r.status,text:t});}"
          "catch(e){return JSON.stringify({ok:false,status:-1,text:String(e)});}})()" % json.dumps(url))
    raw = bw.evaluate_await(js, timeout=90) or '{"ok":false,"status":-2,"text":""}'
    return json.loads(raw)


def main():
    bw.connect_to("gedmatch") or bw.connect_to("")
    index = []
    seen_assets = {}
    for slug, url in PAGES:
        try:
            info = dump_page(slug, url)
        except Exception as e:
            info = {"slug": slug, "url": url, "error": f"{type(e).__name__}: {e}"}
            index.append(info)
            print("FAIL", slug, info["error"])
            time.sleep(PACE)
            continue
        print(f"{slug:26s} title={info['title'][:50]!r} html={info['html_bytes']}B "
              f"scripts={len(info['scripts'])} forms={len(info['forms'])}")
        for s in info["scripts"]:
            if s in seen_assets:
                continue
            name = re.sub(r"[^A-Za-z0-9._-]", "_", s.split("/")[-1].split("?")[0]) or "asset.js"
            r = fetch_asset(s)
            seen_assets[s] = {"status": r.get("status"), "file": name, "bytes": len(r.get("text", ""))}
            if r.get("ok"):
                open(os.path.join(JSDIR, name), "w", encoding="utf-8").write(r["text"])
            print(f"    asset {r.get('status')} {len(r.get('text','')):8d}B  {name}")
            time.sleep(0.6)
        index.append(info)
        time.sleep(PACE)
    open(os.path.join(OUT, "INDEX.json"), "w", encoding="utf-8").write(
        json.dumps({"pages": index, "assets": seen_assets}, indent=1))
    print("\nWROTE", os.path.join(OUT, "INDEX.json"))


if __name__ == "__main__":
    main()
