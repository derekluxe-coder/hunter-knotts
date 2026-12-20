"""FTDNA pull from the REAL logged-in matches tab (no tab closing, no nav).
Uses the exact recorded request body. Checkpoints every page. Adds only."""
import sys, json, time, os
sys.path.insert(0, r'C:\Users\derek\hunter-knotts\tools')
import browser_worker as bw

TODAY = time.strftime("%Y%m%d")
OUT = rf"C:\Users\derek\hunter-knotts\dna\ftdna\matches_{TODAY}.json"
CK  = rf"C:\Users\derek\hunter-knotts\dna\ftdna\matches_{TODAY}.ckpt.json"

got = bw.connect_to("familytreedna.com/my/familyfinder/matches") or bw.connect_to("familytreedna")
assert got, "no ftdna tab"
href = bw.evaluate("location.href") or ""
print("attached:", href[:80], flush=True)

BODY = json.load(open(r"C:\Users\derek\hunter-knotts\scratch\dna\ftdna_search_body_live.json"))[0]["body"]
base = json.loads(BODY)

FETCH = """(async function(){
  var r = JSON.parse(JSON.stringify(%s));
  r.searchRequest.pageSize = %d;
  r.searchRequest.offset = %d;
  var resp = await fetch('/my/familyfinder/matches/search', {
    method:'POST', credentials:'include',
    headers:{'Accept':'application/json, text/plain, */*','Content-Type':'application/json'},
    body: JSON.stringify(r)});
  var txt = await resp.text();
  return JSON.stringify({status: resp.status, len: txt.length, txt: txt});
})()"""

def one_page(ps, off):
    js = FETCH % (json.dumps(base), ps, off)
    raw = bw.evaluate_await(js, timeout=70.0)
    try:
        return json.loads(raw)
    except Exception:
        return {"status": "?", "len": 0, "txt": str(raw)[:200]}

# probe page sizes on the live tab
chosen = 0
for ps in (500, 100):
    r = one_page(ps, 0)
    ok = False
    try:
        j = json.loads(r["txt"]); n = len(j.get("matches") or [])
        tot = j.get("totalCount") or j.get("totalNumberOfRecords")
        print(f"probe ps={ps}: http={r['status']} rows={n} total={tot}", flush=True)
        ok = r["status"] == 200 and n > 0
    except Exception as e:
        print(f"probe ps={ps}: http={r['status']} len={r['len']} parse_err", flush=True)
    if ok:
        chosen = ps
print("chosen pageSize:", chosen, flush=True)
if not chosen:
    print("ALL PROBES FAILED - stopping honestly", flush=True)
    sys.exit(2)

rows, seen, off, total = [], set(), 0, None
while True:
    js = FETCH % (json.dumps(base), chosen, off)
    raw = bw.evaluate_await(js, timeout=70.0)
    r = json.loads(raw)
    if r["status"] != 200:
        print(f"page off={off}: http={r['status']} - stopping", flush=True)
        break
    j = json.loads(r["txt"])
    recs = j.get("matches") or []
    total = j.get("totalCount") or j.get("totalNumberOfRecords") or total
    new = 0
    for rec in recs:
        k = str(rec.get("ekit") or rec.get("id") or rec.get("name") or len(seen))
        if k not in seen:
            seen.add(k); rows.append(rec); new += 1
    print(f"page off={off}: got {len(recs)} new {new} cumulative {len(rows)}/{total}", flush=True)
    with open(CK, "w") as f: json.dump({"offset": off, "rows": len(rows), "total": total}, f)
    if not recs or (total and len(rows) >= total) or new == 0:
        break
    off += chosen
    time.sleep(2.0)

with open(OUT, "w") as f: json.dump({"captured_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "total_reported": total, "rows": len(rows), "records": rows}, f)
print(f"SAVED {OUT}: {len(rows)} rows vs site total {total}", flush=True)
