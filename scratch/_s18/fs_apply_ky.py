"""Apply the Kentucky collection filter by CLICKING it, and capture the URL
the app then writes.

Three guesses at the facet's query-parameter name returned zero results
(f.recordState, f.recordPlace, and a bare place string). Rather than keep
guessing -- each guess costs a page load against Derek's paid login -- do what
a person at the keyboard does: open the filter, tick Kentucky, press APPLY, and
read the resulting address bar. That one round trip yields the encoding for
every later search.
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import browser_worker as BW  # noqa: E402

phrase = sys.argv[1] if len(sys.argv) > 1 else '"my son Thomas Hunter"'
URL = ("https://www.familysearch.org/en/search/full-text/results?q.text="
       + phrase.replace('"', "%22").replace(" ", "+"))

BW.navigate(URL, wait=10.0)
time.sleep(6)

print("expanding the Collection facet")
print(BW.evaluate("""
(() => {
  const hit = [];
  document.querySelectorAll('button,[role=button]').forEach(b => {
    const t=(b.textContent||'').trim();
    if (/^(Collection|Place)$/i.test(t)) { b.click(); hit.push(t); }
  });
  return hit.join(',');
})()
"""))
time.sleep(4)

print("\nevery Kentucky-bearing facet control on the page:")
print(BW.evaluate("""
(() => {
  const out=[];
  document.querySelectorAll('input[type=checkbox]').forEach(i=>{
    const n=i.name||'';
    if (/kentucky/i.test(n)) out.push(n);
  });
  return JSON.stringify(out, null, 1);
})()
"""))

print("\nticking every Kentucky collection, then APPLY")
print(BW.evaluate("""
(() => {
  let n=0;
  document.querySelectorAll('input[type=checkbox]').forEach(i=>{
    if (/kentucky/i.test(i.name||'')) { i.click(); n++; }
  });
  let applied=false;
  document.querySelectorAll('button').forEach(b=>{
    if (!applied && /^apply$/i.test((b.textContent||'').trim())) { b.click(); applied=true; }
  });
  return 'ticked='+n+' applied='+applied;
})()
"""))
time.sleep(9)

print("\n*** RESULTING URL (this is the encoding to reuse) ***")
print(BW.evaluate("location.href"))
got = BW.read_text("body", limit=14000)
txt = got.get("text", "") if isinstance(got, dict) else (got or "")
print("\nCHARS:", len(txt))
print("SHOT:", BW.screenshot("s18_ky_applied"))
print("=" * 70)
print(txt)
