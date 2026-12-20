"""Read how FamilySearch's full-text search encodes its Place facet.

Guessing filter parameter names costs one page load per guess (f.recordState
and f.recordPlace both returned zero). Cheaper and honest: expand the facet
panel on a page that HAS results and read the control's own values out of the
DOM. One navigation, then DOM reads -- no crawling.
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import browser_worker as BW  # noqa: E402

URL = ("https://www.familysearch.org/en/search/full-text/results"
       "?q.text=%22my+son+Thomas+Hunter%22")
BW.navigate(URL, wait=10.0)
time.sleep(6)

# expand every collapsed filter accordion, then read the controls
BW.evaluate("""
(() => {
  const hits = [];
  document.querySelectorAll('button,[role=button]').forEach(b => {
    const t = (b.textContent||'').trim();
    if (/^(Collection|Year|Place|Record Type)$/i.test(t)) { b.click(); hits.push(t); }
  });
  return hits.join(',');
})()
""")
time.sleep(4)

print("FACET CONTROLS ---------------------------------------------")
print(BW.evaluate("""
(() => {
  const out = [];
  document.querySelectorAll('input[type=checkbox],input[type=radio]').forEach(i => {
    const lab = (i.closest('label')||{}).textContent
             || (document.querySelector('label[for="'+i.id+'"]')||{}).textContent || '';
    out.push({name: i.name||'', id: i.id||'', value: i.value||'', label: (lab||'').trim().slice(0,70)});
  });
  return JSON.stringify(out.slice(0, 60), null, 1);
})()
"""))

print("\nANY LINK CARRYING AN f.* PARAM ------------------------------")
print(BW.evaluate("""
(() => {
  const s = new Set();
  document.querySelectorAll('a[href]').forEach(a => {
    const h = a.getAttribute('href')||'';
    if (h.indexOf('f.') >= 0) s.add(h.slice(0, 220));
  });
  return JSON.stringify([...s].slice(0, 25), null, 1);
})()
"""))

print("\nSHOT:", BW.screenshot("s18_facets"))
