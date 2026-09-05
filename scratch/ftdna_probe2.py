"""Probe pageSize cap and orderBy mapping for /my/familyfinder/matches/search."""
import sys, json
sys.path.insert(0, r'C:\Users\derek\hunter-knotts\tools')
import browser_worker as bw

bw.connect_to("familytreedna")

js = """(async function(){
  var base = %s;
  async function q(mut){
    var r = JSON.parse(JSON.stringify(base));
    mut(r.searchRequest);
    var resp = await fetch('/my/familyfinder/matches/search', {
      method:'POST', credentials:'include',
      headers:{'Content-Type':'application/json'},
      body: JSON.stringify(r)
    });
    var t = await resp.text();
    var d = null; try { d = JSON.parse(t); } catch(e) { return {err:true, status: resp.status, snip: t.slice(0,120)}; }
    var m = (d.matches||[]);
    return {len: m.length, total: d.totalCount, first: m.length ? {name:m[0].name, cm:m[0].sharedDna, lb:m[0].longestBlock} : null,
            last: m.length ? {name:m[m.length-1].name, cm:m[m.length-1].sharedDna, lb:m[m.length-1].longestBlock} : null};
  }
  var out = {};
  out.ps500   = await q(function(s){ s.pageSize=500; s.offset=0; });
  out.ps1000  = await q(function(s){ s.pageSize=1000; s.offset=0; });
  out.ps5000  = await q(function(s){ s.pageSize=5000; s.offset=0; });
  out.ob1desc = await q(function(s){ s.pageSize=5; s.orderBy=1; s.isAscending=false; s.sortDirection='desc'; });
  out.ob2desc = await q(function(s){ s.pageSize=5; s.orderBy=2; s.isAscending=false; s.sortDirection='desc'; });
  out.ob3desc = await q(function(s){ s.pageSize=5; s.orderBy=3; s.isAscending=false; s.sortDirection='desc'; });
  out.ob4desc = await q(function(s){ s.pageSize=5; s.orderBy=4; s.isAscending=false; s.sortDirection='desc'; });
  out.ob5desc = await q(function(s){ s.pageSize=5; s.orderBy=5; s.isAscending=false; s.sortDirection='desc'; });
  return JSON.stringify(out);
})()""" % json.dumps(json.loads(json.load(open(r"C:\Users\derek\hunter-knotts\scratch\ftdna_posts.json"))[0]["body"]))

out = bw.evaluate_await(js, timeout=180)
print(json.dumps(json.loads(out), indent=1))
