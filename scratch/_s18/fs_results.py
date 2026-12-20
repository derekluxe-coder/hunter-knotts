"""Dump a FamilySearch full-text result page as STRUCTURED rows.

read_text("body") flattens the page and throws away the two things that decide
what to open next: each hit's link (the ark/image id) and its snippet. This
pulls title + href + surrounding snippet per result card, so the orchestrator
picks the target by evidence instead of by guessing from a collection title.

One navigation per invocation. Lane A, human pace, rule 6.

    tools\\venv\\Scripts\\python.exe scratch\\_s18\\fs_results.py <shot> "<url>" [needle]
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import browser_worker as BW  # noqa: E402

name = sys.argv[1]
url = sys.argv[2]
needle = sys.argv[3].lower() if len(sys.argv) > 3 else ""

BW.navigate(url, wait=10.0)
for _ in range(10):
    time.sleep(2.0)
    n = BW.evaluate("document.querySelectorAll('a[href*=\"ark:\"]').length")
    try:
        if int(n) > 0:
            break
    except Exception:
        pass

print("LOCATION:", BW.evaluate("location.href"))
if "ident.familysearch.org" in (BW.evaluate("location.host") or ""):
    print("!! REDIRECTED TO LOGIN - stop and report")
    sys.exit(2)

print("COUNT LINE:", BW.evaluate(
    "(document.body.innerText.match(/Full-Text[^\\n]*Results \\(([\\d,]+)\\)/)||[])[0]||'?'"))

rows = BW.evaluate("""
(() => {
  const out = [];
  document.querySelectorAll('a[href*="ark:"]').forEach(a => {
    const card = a.closest('li,article,div[class*=card],div[class*=result]') || a.parentElement;
    let snip = (card ? card.innerText : '').replace(/\\s+/g,' ').trim();
    out.push({
      title: (a.textContent||'').replace(/\\s+/g,' ').trim().slice(0,150),
      href: a.getAttribute('href'),
      snippet: snip.slice(0, 900)
    });
  });
  // de-duplicate by href, keeping the longest snippet
  const best = new Map();
  for (const r of out) {
    const p = best.get(r.href);
    if (!p || r.snippet.length > p.snippet.length) best.set(r.href, r);
  }
  return JSON.stringify([...best.values()], null, 1);
})()
""")

import json  # noqa: E402
try:
    rows = json.loads(rows)
except Exception:
    print("could not parse rows:", str(rows)[:400])
    rows = []

print(f"RESULT CARDS: {len(rows)}")
print("SHOT:", BW.screenshot(name))
for i, r in enumerate(rows):
    if needle and needle not in (r["title"] + r["snippet"]).lower():
        continue
    print("=" * 72)
    print(f"[{i}] {r['title']}")
    print(f"     href: {r['href']}")
    print(f"     snip: {r['snippet']}")
