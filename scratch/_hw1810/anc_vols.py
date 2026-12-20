"""Enumerate every Jessamine County volume the collection serves.

Coverage is enumerated, never narrated (rule 19): the full option list is
printed so the choice of volume can be checked against what was actually on
offer, rather than asserted.
"""
import sys

sys.path.insert(0, "tools")
import browser_worker as bw

out = bw.evaluate("""(function(){
  var res = [];
  document.querySelectorAll('select').forEach(function(s, i){
    var opts = [];
    s.querySelectorAll('option').forEach(function(o){
      opts.push({v: o.value, t: (o.textContent||'').trim(), sel: o.selected});
    });
    res.push({idx: i, name: s.name || s.id || '?', n: opts.length, opts: opts});
  });
  return res;
})()""") or []

for s in out:
    if s["n"] > 100:
        sel = [o["t"] for o in s["opts"] if o["sel"]]
        print(f"SELECT {s['idx']} ({s['n']} opts) COUNTY — selected: {sel}")
        continue
    print(f"\nSELECT {s['idx']} ({s['n']} options):")
    for o in s["opts"]:
        mark = "  <== SELECTED" if o["sel"] else ""
        print(f"    value={o['v'][:45]!r:50s} {o['t'][:80]}{mark}")
