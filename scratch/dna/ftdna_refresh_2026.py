"""FTDNA full match-list refresh — big-page probe first, then pull.
Faithful adaptation of scratch/ftdna_pull.py (September-proven). Changes:
  1. Date-derived output names (matches_YYYYMMDD.json/.csv) — never overwrites
     the 20260904 capture.
  2. PROBE PHASE: re-runs the September page-size test (500/1000/5000) and
     picks the largest size that returns a full, sane page; falls back to 100.
     Results of the probe are SAVED to scratch/dna/pagesize_probe_<date>.json
     (the September probes printed and lost theirs).
  3. Everything else identical: dedicated tab, in-page fetch with session
     cookies, checkpoint after every page, dedupe, CSV twin with BOM.
Run:  python scratch/dna/ftdna_refresh_2026.py     (env FTDNA_PS overrides)
"""
import sys, json, time, os, csv, datetime, urllib.request
sys.path.insert(0, r'C:\Users\derek\hunter-knotts\tools')
import browser_worker as bw

TODAY = time.strftime("%Y%m%d")
ROOT = r"C:\Users\derek\hunter-knotts"
OUT_DIR = os.path.join(ROOT, "dna", "ftdna")
OUT_JSON = os.path.join(OUT_DIR, f"matches_{TODAY}.json")
OUT_CSV = os.path.join(OUT_DIR, f"matches_{TODAY}.csv")
PROBE_LOG = os.path.join(ROOT, "scratch", "dna", f"pagesize_probe_{TODAY}.json")
os.makedirs(OUT_DIR, exist_ok=True)

# --- tab strategy: verbatim from ftdna_pull.py ---
def list_tabs():
    return [t for t in bw._devtools_json("/json") if t.get("type") == "page"]

def ensure_tab():
    for t in list_tabs():
        if "familytreedna" in t.get("url", ""):
            try:
                urllib.request.urlopen("http://127.0.0.1:9333/json/close/" + t["id"], timeout=15).read()
            except Exception:
                pass
    time.sleep(3)
    req = urllib.request.Request("http://127.0.0.1:9333/json/new", method="PUT")
    info = json.loads(urllib.request.urlopen(req, timeout=30).read())
    import websocket as _wsmod
    bw._ws = _wsmod.create_connection(info["webSocketDebuggerUrl"], timeout=30)
    bw.evaluate("1+1")
    try:
        bw.navigate("https://www.familytreedna.com/my/familyfinder/matches", wait=8.0)
    except Exception:
        pass
    for _ in range(10):
        got = bw.connect_to("familytreedna.com/my/familyfinder/matches")
        if got:
            time.sleep(2)
            try:
                if "familytreedna.com" in (bw.evaluate("location.href") or ""):
                    return got
            except Exception:
                pass
        time.sleep(3)
    return bw.connect_to("familytreedna")

def reconnect():
    for _ in range(6):
        got = bw.connect_to("familytreedna.com/my/familyfinder")
        if got:
            try:
                if "familytreedna.com" in (bw.evaluate("location.href") or ""):
                    return True
            except Exception:
                pass
        time.sleep(3)
    return False

FETCH_JS = """(async function(){
  var base = %s;
  var r = JSON.parse(JSON.stringify(base));
  r.searchRequest.pageSize = %d;
  r.searchRequest.offset = %d;
  var ctl = new AbortController();
  var to = setTimeout(function(){ ctl.abort(); }, 55000);
  try {
    var resp = await fetch('/my/familyfinder/matches/search', {
      method:'POST', credentials:'include',
      headers:{'Content-Type':'application/json'},
      body: JSON.stringify(r), signal: ctl.signal
    });
    var t = await resp.text();
    clearTimeout(to);
    if (resp.status !== 200) { return JSON.stringify({http: resp.status, snip: t.slice(0,150)}); }
    return t;
  } catch(e) { clearTimeout(to); return JSON.stringify({abort: String(e)}); }
})()"""

def fetch_page(offset, page_size):
    js = FETCH_JS % (json.dumps(base), page_size, offset)
    try:
        out = bw.evaluate_await(js, timeout=90)
    except Exception:
        if reconnect():
            try:
                out = bw.evaluate_await(js, timeout=90)
            except Exception as e2:
                return {"abort": str(e2)[:200]}
        else:
            return {"abort": "reconnect failed"}
    if out is None:
        return {"abort": "no result"}
    try:
        return json.loads(out)
    except Exception:
        return out

def looks_ok(d):
    return isinstance(d, dict) and "matches" in d

base = json.loads(json.load(open(os.path.join(ROOT, "scratch", "ftdna_posts.json")))[0]["body"])

# --- PROBE PHASE: largest sane page size, saved this time ---
probe_results = {}
PAGE_SIZE = int(os.environ.get("FTDNA_PS", "0"))
if PAGE_SIZE == 0:
    url = ensure_tab()
    assert url, "could not establish FTDNA tab (login first)"
    for cand in (500, 1000, 5000):
        d = fetch_page(0, cand)
        ok = looks_ok(d) and len(d.get("matches", [])) == cand and d.get("totalCount", 0) > 1000
        probe_results[f"ps{cand}"] = {"ok": bool(ok), "rows": len(d.get("matches", [])) if looks_ok(d) else None,
                                      "total": d.get("totalCount") if looks_ok(d) else None}
        if ok:
            PAGE_SIZE = cand
            break
        time.sleep(2.0)
    if PAGE_SIZE == 0:
        PAGE_SIZE = 100
    json.dump({"chosen": PAGE_SIZE, "probes": probe_results,
               "probed_utc": datetime.datetime.utcnow().isoformat()},
              open(PROBE_LOG, "w"), indent=1)
    print("pagesize probe:", json.dumps(probe_results), "-> using", PAGE_SIZE)

# --- PULL (identical to September) ---
if "url" not in dir():
    url = ensure_tab()
    assert url, "could not establish FTDNA tab (login first)"

def save_checkpoint(all_matches, meta, done_offsets):
    doc = {"kit": "B1292028",
           "captured_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "source": "POST /my/familyfinder/matches/search (in-page fetch, session cookies); "
                     f"pageSize {PAGE_SIZE} chosen by saved probe {os.path.basename(PROBE_LOG)}",
           "totalCount": meta.get("totalCount"), "pageSize": PAGE_SIZE,
           "offsets_done": done_offsets, "match_count": len(all_matches), "matches": all_matches}
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False)

first = fetch_page(0, PAGE_SIZE)
if not looks_ok(first):
    print("FIRST PAGE FAILED:", str(first)[:300]); sys.exit(2)
total = first["totalCount"]
all_matches = first["matches"]
done = [0]
save_checkpoint(all_matches, {"totalCount": total}, done)
offset, fail_streak = PAGE_SIZE, 0
while offset < total:
    time.sleep(2.0 + (offset % 3))
    d = fetch_page(offset, PAGE_SIZE)
    if looks_ok(d) and d["matches"]:
        all_matches.extend(d["matches"]); done.append(offset); fail_streak = 0
        save_checkpoint(all_matches, {"totalCount": total}, done)
        print(f"page {offset}: running {len(all_matches)}/{total}")
        offset += PAGE_SIZE
    elif looks_ok(d):
        break
    else:
        fail_streak += 1
        print("FAIL at", offset, str(d)[:150])
        if fail_streak >= 3:
            print("SESSION LIKELY DEAD - checkpoint at", len(all_matches)); break
        time.sleep(10)

seen, uniq = set(), []
for m in all_matches:
    k = m.get("matchResultId") or (m.get("eKit"), m.get("name"))
    if k not in seen:
        seen.add(k); uniq.append(m)
all_matches = uniq
save_checkpoint(all_matches, {"totalCount": total}, done)

FIELDS = ["name", "sharedDna", "longestBlock", "relationshipRange", "matchDate", "isXMatch",
          "xTotalCentimorgans", "surnames", "testsTaken", "mtDnaHaplogroup", "yDnaHaplogroup",
          "familyTreeType", "paternalAncestorName", "maternalAncestorName",
          "paternalCountry", "maternalCountry", "isFemale", "note", "eKit", "matchResultId"]
with open(OUT_CSV, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(FIELDS)
    for m in sorted(all_matches, key=lambda x: -(x.get("sharedDna") or 0)):
        w.writerow([m.get("name"), m.get("sharedDna"), m.get("longestBlock"), m.get("relationshipRange"),
                    m.get("matchDate"), m.get("isXMatch"), m.get("xTotalCentimorgans"),
                    "; ".join(m.get("surnames") or []), "; ".join(m.get("testsTaken") or []),
                    m.get("mtDnaHaplogroup"), m.get("yDnaHaplogroup"), m.get("familyTreeType"),
                    m.get("paternalAncestorName"), m.get("maternalAncestorName"),
                    m.get("paternalCountry"), m.get("maternalCountry"), m.get("isFemale"),
                    m.get("note") or "", m.get("eKit"), m.get("matchResultId")])
print("FINAL:", len(all_matches), "of", total, "| wrote", OUT_JSON, "and CSV twin")
