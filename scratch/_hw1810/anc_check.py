"""Verify the Ancestry session by CAPABILITY - a real query that returns rows.

The project lost twelve queries of a standing dig into a sign-in wall because a
tab was still rendering a cached signed-in header. A session counts as live only
when a search performed now comes back with result rows.
"""
import sys
import time

sys.path.insert(0, "tools")
import browser_worker as bw

print("status:", bw.status())

URL = ("https://www.ancestry.com/search/collections/9066/"
       "?name=Henry_Hunter&residence=_jessamine-kentucky-usa_3243")
bw.navigate(URL, wait=9)
time.sleep(5)

title = bw.evaluate("document.title") or ""
url = bw.evaluate("location.href") or ""
print("title:", title[:110])
print("url  :", url[:140])

probe = bw.evaluate("""(function(){
  var t = document.body ? document.body.innerText : '';
  var rows = document.querySelectorAll('table tr, .searchResultRow, [class*=recordSearchResult]').length;
  return {
    len: t.length,
    rows: rows,
    signin: /sign in|sign-in|create account|log in/i.test(t.slice(0,4000)),
    hunter: (t.match(/Hunter/gi)||[]).length,
    jessamine: (t.match(/Jessamine/gi)||[]).length,
    head: t.slice(0,600)
  };
})()""") or {}

for k in ("len", "rows", "signin", "hunter", "jessamine"):
    print(f"  {k}: {probe.get(k)}")
print("---- page head ----")
print((probe.get("head") or "")[:600])
