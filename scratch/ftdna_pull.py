"""Pull the full Family Finder match list into dna/ftdna/matches_20260904.json.

Dedicated tab, in-page fetch (session cookies), human pacing, checkpoint after
every page so a dead session still leaves a usable file.
"""
import sys, json, time, os, csv
sys.path.insert(0, r'C:\Users\derek\hunter-knotts\tools')
import browser_worker as bw

OUT_DIR = r"C:\Users\derek\hunter-knotts\dna\ftdna"
OUT_JSON = os.path.join(OUT_DIR, "matches_20260904.json")
OUT_CSV = os.path.join(OUT_DIR, "matches_20260904.csv")
PAGE_SIZE = int(os.environ.get("FTDNA_PS", "100"))

os.makedirs(OUT_DIR, exist_ok=True)

# --- dedicated FTDNA tab: recycle, create blank, navigate, reconnect ---
import urllib.request

def list_tabs():
    return [t for t in bw._devtools_json("/json") if t.get("type") == "page"]

def ensure_tab():
    # recycle any existing FTDNA tabs (they may carry a wedged debugger)
    for t in list_tabs():
        if "familytreedna" in t.get("url", ""):
            try:
                urllib.request.urlopen("http://127.0.0.1:9333/json/close/" + t["id"], timeout=15).read()
                print("recycled old tab", t["id"])
            except Exception as e:
                print("close err:", e)
    time.sleep(3)
    # fresh blank tab (Chrome ignores ?url= on /json/new)
    req = urllib.request.Request("http://127.0.0.1:9333/json/new", method="PUT")
    info = json.loads(urllib.request.urlopen(req, timeout=30).read())
    print("blank tab:", info["id"])
    import websocket as _wsmod
    bw._ws = _wsmod.create_connection(info["webSocketDebuggerUrl"], timeout=30)
    bw.evaluate("1+1")  # sanity
    try:
        bw.navigate("https://www.familytreedna.com/my/familyfinder/matches", wait=8.0)
    except Exception as e:
        print("nav hiccup (expected on process swap):", e)
    # site isolation kills this ws on cross-origin nav -> reconnect by URL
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

url = ensure_tab()
print("tab:", url)
if not url:
    print("could not establish FTDNA tab")
    sys.exit(1)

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

base = json.loads(json.load(open(r"C:\Users\derek\hunter-knotts\scratch\ftdna_posts.json"))[0]["body"])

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

def fetch_page(offset):
    js = FETCH_JS % (json.dumps(base), PAGE_SIZE, offset)
    try:
        out = bw.evaluate_await(js, timeout=90)
    except Exception as e:
        # dead ws or navigated target: heal and retry once
        print("  (ws hiccup at offset %d: %s - reconnecting)" % (offset, str(e)[:80]))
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
        return json.loads(out)  # error dicts parse; big payloads come as raw text
    except Exception:
        return out  # raw response text (string) = success payload

def looks_ok(d):
    return isinstance(d, dict) and "matches" in d

def save_checkpoint(all_matches, meta, done_offsets):
    doc = {
        "kit": "B1292028",
        "captured_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "source": "POST /my/familyfinder/matches/search (in-page fetch, session cookies)",
        "totalCount": meta.get("totalCount"),
        "pageSize": PAGE_SIZE,
        "offsets_done": done_offsets,
        "match_count": len(all_matches),
        "matches": all_matches,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False)

# --- first page ---
first = fetch_page(0)
if not looks_ok(first):
    print("FIRST PAGE FAILED:", str(first)[:300])
    sys.exit(2)
total = first["totalCount"]
print("totalCount:", total)
all_matches = first["matches"]
meta = {"totalCount": total}
done = [0]
save_checkpoint(all_matches, meta, done)
print("page 0: %d rows (running %d/%d)" % (len(all_matches), len(all_matches), total))

# --- remaining pages, paced ---
offset = PAGE_SIZE
fail_streak = 0
while offset < total:
    time.sleep(2.0 + (offset % 3))  # light human-ish jitter
    d = fetch_page(offset)
    if looks_ok(d):
        rows = d["matches"]
        if not rows:
            print("empty page at offset", offset, "- stopping (server end)")
            break
        all_matches.extend(rows)
        done.append(offset)
        fail_streak = 0
        save_checkpoint(all_matches, meta, done)
        print("page %6d: %d rows (running %d/%d)" % (offset, len(rows), len(all_matches), total))
        offset += PAGE_SIZE
    else:
        fail_streak += 1
        print("FAIL at offset", offset, ":", str(d)[:200], "(streak %d)" % fail_streak)
        if fail_streak >= 3:
            print("SESSION LIKELY DEAD - checkpoint saved at", len(all_matches), "matches; stopped at offset", offset)
            break
        time.sleep(10)

# dedupe by matchResultId (or eKit+name) preserving order
seen = set()
uniq = []
for m in all_matches:
    k = m.get("matchResultId") or (m.get("eKit"), m.get("name"))
    if k in seen:
        continue
    seen.add(k)
    uniq.append(m)
all_matches = uniq
save_checkpoint(all_matches, meta, done)
print("FINAL: %d unique matches of %d total; offsets done: %s" % (len(all_matches), total, done[:5] + ["..."] if len(done) > 6 else done))

# --- CSV twin ---
FIELDS = ["name", "sharedDna", "longestBlock", "relationshipRange", "matchDate", "isXMatch",
          "xTotalCentimorgans", "surnames", "testsTaken", "mtDnaHaplogroup", "yDnaHaplogroup",
          "familyTreeType", "paternalAncestorName", "maternalAncestorName",
          "paternalCountry", "maternalCountry", "isFemale", "note", "eKit", "matchResultId"]
with open(OUT_CSV, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(FIELDS)
    for m in sorted(all_matches, key=lambda x: -(x.get("sharedDna") or 0)):
        w.writerow([
            m.get("name"), m.get("sharedDna"), m.get("longestBlock"), m.get("relationshipRange"),
            m.get("matchDate"), m.get("isXMatch"), m.get("xTotalCentimorgans"),
            "; ".join(m.get("surnames") or []),
            "; ".join(m.get("testsTaken") or []),
            m.get("mtDnaHaplogroup"), m.get("yDnaHaplogroup"), m.get("familyTreeType"),
            m.get("paternalAncestorName"), m.get("maternalAncestorName"),
            m.get("paternalCountry"), m.get("maternalCountry"), m.get("isFemale"),
            m.get("note") or "", m.get("eKit"), m.get("matchResultId"),
        ])
print("wrote", OUT_JSON, os.path.getsize(OUT_JSON), "bytes")
print("wrote", OUT_CSV, os.path.getsize(OUT_CSV), "bytes")
