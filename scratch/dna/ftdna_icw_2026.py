"""FTDNA In-Common-With sweep — background, resumable, checkpointed.

Design (speed plan 18 Sep 2026): runs LAST, detached, while paperwork happens.
Selects anchors at >= MIN_CM (default 20) from the newest matches_<date>.json,
asks the same proven endpoint for each anchor's shared-match list, one request
per anchor, 2.0s+jitter politeness, checkpoint after EVERY anchor so a dead
session resumes without redoing anything.

*** ONE VERIFY-LIVE GATE, BY DESIGN ***
The base September payload carries the knobs (matchEKit, commonFilterType)
but their exact live values were never recorded. Before the sweep runs, this
script REFUSES unless one of the candidate filters below is confirmed. To
confirm: open the match list in the browser, use the UI's "In Common With"
filter on one match ONCE while the XHR hook records the request
(scratch/ftdna_discover2.py pattern), read the values from scratch/ftdna_posts.json,
and set ICW_CONFIRMED_JSON accordingly (or paste the recorded searchRequest
into scratch/dna/icw_filter_confirmed.json). No guessing: the sweep starts
only from a recorded request.
"""
import sys, json, time, os, datetime, urllib.request
sys.path.insert(0, r'C:\Users\derek\hunter-knotts\tools')
import browser_worker as bw

ROOT = r"C:\Users\derek\hunter-knotts"
TODAY = time.strftime("%Y%m%d")
MIN_CM = float(os.environ.get("ICW_MIN_CM", "20"))
OUT_DIR = os.path.join(ROOT, "dna", "ftdna", "icw")
OUT_JSON = os.path.join(OUT_DIR, f"icw_{TODAY}.json")
CONFIRMED = os.path.join(ROOT, "scratch", "dna", "icw_filter_confirmed.json")
os.makedirs(OUT_DIR, exist_ok=True)

# --- locate newest matches capture ---
caps = sorted(f for f in os.listdir(os.path.join(ROOT, "dna", "ftdna"))
              if f.startswith("matches_") and f.endswith(".json"))
assert caps, "no matches_<date>.json found - run ftdna_refresh_2026.py first"
src = json.load(open(os.path.join(ROOT, "dna", "ftdna", caps[-1])))
anchors = [m for m in src.get("matches", []) if (m.get("sharedDna") or 0) >= MIN_CM
           and m.get("eKit")]
print(f"anchors: {len(anchors)} at >= {MIN_CM} cM (from {caps[-1]})")

# --- VERIFY-LIVE gate ---
if not os.path.exists(CONFIRMED):
    print("REFUSED: no confirmed ICW filter payload. Record one real 'In Common With' "
          "request via the XHR hook (ftdna_discover2.py pattern) and save its "
          "searchRequest to scratch/dna/icw_filter_confirmed.json. No guessing.")
    sys.exit(3)
conf = json.load(open(CONFIRMED))
assert conf.get("commonFilterType") and conf.get("matchEKit"), "confirmed payload incomplete"

base = json.loads(json.load(open(os.path.join(ROOT, "scratch", "ftdna_posts.json")))[0]["body"])

def connect():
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
  r.searchRequest.matchEKit = %s;
  r.searchRequest.commonFilterType = %s;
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
    if (resp.status !== 200) { return JSON.stringify({http: resp.status}); }
    return t;
  } catch(e) { clearTimeout(to); return JSON.stringify({abort: String(e)}); }
})()"""

def icw_page(ekit, offset, ps):
    js = FETCH_JS % (json.dumps(base), json.dumps(ekit),
                     json.dumps(conf["commonFilterType"]), ps, offset)
    try:
        out = bw.evaluate_await(js, timeout=90)
    except Exception:
        if connect():
            out = bw.evaluate_await(js, timeout=90)
        else:
            return {"abort": "reconnect failed"}
    if out is None:
        return {"abort": "no result"}
    try:
        return json.loads(out)
    except Exception:
        return out

doc = {"captured_utc": None, "source": "POST /my/familyfinder/matches/search with "
       "commonFilterType+matchEKit (recorded payload; see icw_filter_confirmed.json)",
       "anchor_source": caps[-1], "min_cm": MIN_CM,
       "anchors_done": [], "results": {}}
if os.path.exists(OUT_JSON):
    doc = json.load(open(OUT_JSON))
done = set(a.get("eKit") for a in doc.get("anchors_done", []))

def checkpoint():
    doc["captured_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False)

assert connect(), "cannot reach FTDNA tab (login first)"
fail_streak = 0
for i, a in enumerate(anchors):
    ek = a["eKit"]
    if ek in done:
        continue
    time.sleep(2.0 + (i % 3))
    d = icw_page(ek, 0, 500)
    if isinstance(d, dict) and "matches" in d:
        rows = d["matches"]; off = 500
        while off < (d.get("totalCount") or len(rows)):
            time.sleep(2.0)
            more = icw_page(ek, off, 500)
            if isinstance(more, dict) and more.get("matches"):
                rows.extend(more["matches"]); off += 500
            else:
                break
        doc["results"][ek] = {"cm": a.get("sharedDna"), "total": d.get("totalCount"),
                              "shared": [m.get("matchResultId") for m in rows]}
        doc["anchors_done"].append({"eKit": ek, "cm": a.get("sharedDna")})
        done.add(ek); fail_streak = 0; checkpoint()
        if (len(done)) % 25 == 0:
            print(f"{len(done)}/{len(anchors)} anchors done")
    else:
        fail_streak += 1
        print("FAIL", ek, str(d)[:120], "streak", fail_streak)
        if fail_streak >= 5:
            print("SESSION LIKELY DEAD - resumable checkpoint saved at", len(done)); sys.exit(4)
        time.sleep(10)
print("ICW COMPLETE:", len(done), "anchors ->", OUT_JSON)
