"""Verify BOTH paid-site logins BY CAPABILITY, never by the nav bar.

Derek's instruction, 18 Sep: "verify by capability - a real search returning
results - never by the nav bar, before relying on either."

That is exactly the failure this session already hit: a tab rendering
"DerekMHunter" in its header was a CACHED PICTURE of a session that had already
expired, and twelve searches went into a sign-in wall before anyone noticed. A
header is a claim; a result set is a capability.

So each check below issues a REAL query and requires REAL ROWS back:
  FamilySearch - a full-text search that must return a parsed result count;
  Ancestry     - a collection search that must return named result rows.
A page that loads, a header that says a name, or a redirect that lands somewhere
plausible all count as FAILURE here unless rows come back.
"""
import json
import os
import re
import sys
import time
import urllib.parse

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), "tools"))
import browser_worker as bw  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))


def settle(pred, max_wait=45.0, step=2.5):
    t0 = time.time()
    txt = ""
    while time.time() - t0 < max_wait:
        txt = bw.read_text("body", limit=60000)["text"]
        if pred(txt):
            return txt
        time.sleep(step)
    return txt


def check_familysearch():
    print("=" * 74)
    print("FAMILYSEARCH - capability check")
    bw.connect_to("familysearch.org")
    q = '"guardian to Thomas Hunter"'
    url = ("https://www.familysearch.org/en/search/full-text/results?q.text="
           + urllib.parse.quote(q))
    bw.navigate(url, wait=7.0)
    txt = settle(lambda t: re.search(r"Full-Text Search Results \(", t)
                 or "Forgot username or password" in t[:800])
    open(os.path.join(OUT, "cap_fs.txt"), "w", encoding="utf-8").write(txt)
    landed = bw.evaluate("location.href") or ""
    wall = "Forgot username or password" in txt[:900] or "ident.familysearch.org" in landed
    m = re.search(r"Full-Text Search Results \((\d[\d,]*)\)", txt)
    print("  query     :", q)
    print("  landed at :", landed[:150])
    print("  login wall:", wall)
    print("  RESULT COUNT PARSED:", m.group(1) if m else "NONE")
    ok = (not wall) and bool(m)
    print("  CAPABILITY:", "PASS - a real query returned real rows" if ok
          else "FAIL - no result set came back; do not rely on this site")
    if ok:
        i = txt.find("Full-Text Search Results")
        print("  first rows:")
        for ln in txt[i:i + 700].splitlines()[1:8]:
            if ln.strip():
                print("     ", ln.strip()[:110])
    return ok


def check_ancestry():
    print("=" * 74)
    print("ANCESTRY - capability check")
    bw.connect_to("ancestry.com")
    url = ("https://www.ancestry.com/search/collections/60716/"
           "?name=Eli_Hatton&deathyear=1919&deathyear_x=2")
    bw.navigate(url, wait=7.0)
    txt = settle(lambda t: "Search results" in t and "View Record" in t)
    open(os.path.join(OUT, "cap_anc.txt"), "w", encoding="utf-8").write(txt)
    landed = bw.evaluate("location.href") or ""
    rows = bw.evaluate(r"""
      (function(){var n=0;document.querySelectorAll('tr').forEach(function(tr){
        if(tr.querySelector('a[href*="/records/"]')) n++;});return n;})()""") or 0
    signin = "signin" in landed.lower() or "Sign In to continue" in txt[:600]
    print("  query     : collection 60716, a name with a known death year")
    print("  landed at :", landed[:150])
    print("  sign-in wall:", signin)
    print("  LINKED RESULT ROWS:", rows)
    # the known-answer element: this search must surface the exact record
    # already captured and registered this session.
    known = "Eli Hatton" in txt and "8 Mar 1919" in txt
    print("  KNOWN-ANSWER ROW PRESENT:", known,
          "(the row this session already captured must reappear)")
    ok = (not signin) and rows > 0 and known
    print("  CAPABILITY:", "PASS - a real query returned real rows, including a known one"
          if ok else "FAIL - do not rely on this site")
    return ok


if __name__ == "__main__":
    fs = check_familysearch()
    an = check_ancestry()
    print("=" * 74)
    print("SUMMARY  familysearch=%s  ancestry=%s"
          % ("USABLE" if fs else "NOT USABLE", "USABLE" if an else "NOT USABLE"))
    json.dump({"familysearch": fs, "ancestry": an},
              open(os.path.join(OUT, "cap_result.json"), "w"), indent=1)
