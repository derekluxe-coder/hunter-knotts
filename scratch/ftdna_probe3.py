"""Sequential probes, one evaluate_await per variant, each with in-page abort."""
import sys, json, time
sys.path.insert(0, r'C:\Users\derek\hunter-knotts\tools')
import browser_worker as bw

bw.connect_to("familytreedna")
base = json.loads(json.load(open(r"C:\Users\derek\hunter-knotts\scratch\ftdna_posts.json"))[0]["body"])

def probe(label, mut, timeout=90):
    js = """(async function(){
      var base = %s;
      var r = JSON.parse(JSON.stringify(base));
      %s
      var ctl = new AbortController();
      var to = setTimeout(function(){ ctl.abort(); }, 40000);
      try {
        var resp = await fetch('/my/familyfinder/matches/search', {
          method:'POST', credentials:'include',
          headers:{'Content-Type':'application/json'},
          body: JSON.stringify(r), signal: ctl.signal
        });
        var t = await resp.text();
        clearTimeout(to);
        var d = null; try { d = JSON.parse(t); } catch(e) { return JSON.stringify({err:true, status: resp.status, snip: t.slice(0,150)}); }
        var m = (d.matches||[]);
        return JSON.stringify({len:m.length, total:d.totalCount,
          first: m.length?{name:m[0].name, cm:m[0].sharedDna, lb:m[0].longestBlock}:null,
          last:  m.length?{name:m[m.length-1].name, cm:m[m.length-1].sharedDna, lb:m[m.length-1].longestBlock}:null});
      } catch(e) { clearTimeout(to); return JSON.stringify({abort:true, e:String(e)}); }
    })()""" % (json.dumps(base), mut)
    try:
        out = bw.evaluate_await(js, timeout=timeout)
        print(label, "->", out)
    except Exception as e:
        print(label, "!! TIMEOUT/ERR", e)
    time.sleep(1.5)

probe("ps500",  "r.searchRequest.pageSize=500; r.searchRequest.offset=0;")
probe("ps1000", "r.searchRequest.pageSize=1000; r.searchRequest.offset=0;")
probe("ob1d",   "r.searchRequest.pageSize=5; r.searchRequest.orderBy=1; r.searchRequest.isAscending=false; r.searchRequest.sortDirection='desc';")
probe("ob2d",   "r.searchRequest.pageSize=5; r.searchRequest.orderBy=2; r.searchRequest.isAscending=false; r.searchRequest.sortDirection='desc';")
probe("ob3d",   "r.searchRequest.pageSize=5; r.searchRequest.orderBy=3; r.searchRequest.isAscending=false; r.searchRequest.sortDirection='desc';")
probe("ob4d",   "r.searchRequest.pageSize=5; r.searchRequest.orderBy=4; r.searchRequest.isAscending=false; r.searchRequest.sortDirection='desc';")
probe("ob5d",   "r.searchRequest.pageSize=5; r.searchRequest.orderBy=5; r.searchRequest.isAscending=false; r.searchRequest.sortDirection='desc';")
